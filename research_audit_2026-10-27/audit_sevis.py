from pathlib import Path
import zipfile, hashlib, json, csv, io, datetime
ROOT=Path(__file__).resolve().parent
out=ROOT/'audit';out.mkdir(exist_ok=True)
archive=ROOT/'data/sevis/clean_OPT_Observatory_data_and_docs_Jan26_update.zip'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
members=[]
with zipfile.ZipFile(archive) as z:
    for info in z.infolist():
        if info.filename.startswith('__MACOSX/'):continue
        h=hashlib.sha256()
        with z.open(info) as f:
            for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
        r=dict(member=info.filename,expanded_bytes=info.file_size,compressed_bytes=info.compress_size,crc32=hex(info.CRC),sha256=h.hexdigest(),crc_read='passed')
        if info.filename.endswith('.csv'):
            with z.open(info) as f:r['columns']=next(csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig')))
            r['file_fiscal_year']=int(info.filename.split('_')[1])
        members.append(r)
        print(info.filename,'validated',flush=True)
        (out/'sevis_archive_inventory.json').write_text(json.dumps(members,indent=2))
manifest=[]
sources={
 'data/sevis/clean_OPT_Observatory_data_and_docs_Jan26_update.zip':'https://drive.google.com/file/d/1HTGVCRpnr8vUu2X31-efCcFdhgsEFU7y/view',
 'data/sevis/annual_opt_stem_cpt_2007_2024.pdf':'https://www.ice.gov/doclib/sevis/btn/2024/TotalNumberAnnualOPT_STEM_OPT_CPT_AuthorizationsWithEmpStartDatesDuringIndicatedCY2007_2024.pdf',
 'data/sevis/sevis_by_numbers_2024.pdf':'https://www.ice.gov/doclib/sevis/btn/25_0605_2024-sevis-btn.pdf',
 'documentation/sevis/README.md':'https://raw.githubusercontent.com/Institute-for-Progress/OPT-observatory/main/README.md',
 'documentation/sevis/data_dictionary.md':'https://raw.githubusercontent.com/Institute-for-Progress/OPT-observatory/main/data/data_dictionary.md',
 'documentation/sevis/data_processing.md':'https://raw.githubusercontent.com/Institute-for-Progress/OPT-observatory/main/data/data_processing.md',
 'documentation/sevis/repository_tree.json':'https://api.github.com/repos/Institute-for-Progress/OPT-observatory/git/trees/main?recursive=1',
}
for rel,url in sources.items():
    p=ROOT/rel
    if p.exists():manifest.append(dict(file=rel,url=url,bytes=p.stat().st_size,sha256=sha(p),status='downloaded',audited_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
(ROOT/'sevis_manifest.json').write_text(json.dumps(manifest,indent=2))
dups=[]
for i,r in enumerate(members):
    for s in members[:i]:
        if r['sha256']==s['sha256']:dups.append([r['member'],s['member']])
(out/'sevis_validation_summary.json').write_text(json.dumps(dict(members_validated=len(members),csv_years=[r['file_fiscal_year'] for r in members if 'file_fiscal_year' in r],expanded_bytes=sum(r['expanded_bytes'] for r in members),duplicate_content=dups,archive_sha256=sha(archive)),indent=2))
print('SEVIS audit complete',flush=True)
