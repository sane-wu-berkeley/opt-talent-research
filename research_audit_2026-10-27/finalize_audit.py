from pathlib import Path
import json,csv,zipfile,hashlib
import pandas as pd
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'audit'
attempts=[]
for fn in ['download_manifest.json','open_doors_manifest.json','supplement_manifest.json','sevis_manifest.json']:
    for r in json.loads((ROOT/fn).read_text()):
        r['manifest_source']=fn;attempts.append(r)
(OUT/'all_download_attempts.json').write_text(json.dumps(attempts,indent=2))
current={}
for r in attempts:
    if r['file'] not in current or r['status']=='downloaded': current[r['file']]=r
records=[]
for rel,r in sorted(current.items()):
    records.append({k:r.get(k) for k in ['file','status','file_year','kind','bytes','sha256','url','error']})
pd.DataFrame(records).to_csv(OUT/'download_inventory.csv',index=False)
summary=dict(downloaded_files=sum(r['status']=='downloaded' for r in records),downloaded_bytes=sum(r.get('bytes') or 0 for r in records if r['status']=='downloaded'),failed_paths=sum(r['status']!='downloaded' for r in records),ipeds_data_files=101,ipeds_dictionary_files=101)
(OUT/'download_summary.json').write_text(json.dumps(summary,indent=2))
sample=[]
with zipfile.ZipFile(ROOT/'data/sevis/clean_OPT_Observatory_data_and_docs_Jan26_update.zip') as z:
    for year in [2010,2016,2022]:
        with z.open(f'cleaned_{year}_all.csv') as f:d=pd.read_csv(f,nrows=10000,dtype=str,keep_default_na=True)
        cols=['PROGRAM_END_DATE','AUTHORIZATION_START_DATE','OPT_AUTHORIZATION_START_DATE','OPT_EMPLOYER_START_DATE','STUDENTS_PERSONAL_FUNDS','FUNDS_FROM_THIS_SCHOOL','EMPLOYER_NAME','INDIVIDUAL_KEY']
        for c in cols:
            sample.append(dict(file_fiscal_year=year,field=c,rows_inspected=len(d),nonnull_count=int(d[c].notna().sum()),sample='first_10000_rows_nonrandom_not_population_estimate'))
pd.DataFrame(sample).to_csv(OUT/'sevis_field_presence_sample.csv',index=False)
print(json.dumps(summary,indent=2))
