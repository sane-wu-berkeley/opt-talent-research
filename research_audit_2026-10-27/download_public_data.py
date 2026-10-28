"""Download an auditable, bounded set of public IPEDS and Open Doors sources."""
from pathlib import Path
import urllib.request, urllib.error, hashlib, json, zipfile, io, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parent
BASE='https://nces.ed.gov/ipeds/datacenter/data/'
def fetch(job):
    rel,url,kind,year=job
    dest=ROOT/rel
    rec=dict(file=rel,url=url,kind=kind,file_year=year,retrieved_utc=datetime.now(timezone.utc).isoformat())
    try:
        if dest.exists():
            data=dest.read_bytes(); rec['reused_local']=True
        else:
            req=urllib.request.Request(url,headers={'User-Agent':'Academic research data audit (Python urllib)'})
            with urllib.request.urlopen(req,timeout=65) as resp:
                data=resp.read(); rec['content_type']=resp.headers.get('Content-Type'); rec['resolved_url']=resp.url
        if rel.endswith('.zip'):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                rec['archive_members']=z.namelist()
                bad=z.testzip()
                if bad: raise ValueError('Bad ZIP member '+bad)
        elif rel.endswith('.xlsx'):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if 'xl/workbook.xml' not in z.namelist(): raise ValueError('Not an Excel workbook')
        elif rel.endswith('.pdf') and not data.startswith(b'%PDF'): raise ValueError('Not a PDF')
        dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
        rec.update(status='downloaded',bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    except Exception as exc:
        rec.update(status='not_downloaded',error=str(exc))
    return rec

def main():
    jobs=[]
    for year in range(2010,2027):
        yy=str(year)[2:]; prev=str(year-1)[2:]
        names=[f'hd{year}',f'ef{year}a',f'c{year}_a',f'ic{year}_ay',f'f{prev}{yy}_f1a',f'f{prev}{yy}_f2',f'flags{year}']
        for name in names:
            for suffix in ('','_dict'):
                fn=name+suffix+'.zip'
                jobs.append((f'data/ipeds/{year}/{fn}',BASE+fn,'dictionary' if suffix else 'data',year))
    urls={
      'academic_level_2025.xlsx':'https://opendoorsdata.org/wp-content/uploads/2025/11/Census_Academic-Level_OD25_Website.xlsx',
      'fast_facts_2010_2024.pdf':'https://opendoorsdata.org/wp-content/uploads/2025/11/Fast-Facts_2010-2024.pdf',
      'fast_facts_2025.pdf':'https://opendoorsdata.org/wp-content/uploads/2025/11/OD25_Fast-Facts.pdf',
    }
    for fn,url in urls.items(): jobs.append(('data/open_doors/'+fn,url,'aggregate_data',None))
    docs={
      'ipeds_release_schedule.html':'https://nces.ed.gov/ipeds/survey-components/data-release-schedule',
      'open_doors_2026_release.html':'https://opendoorsdata.org/open-doors-2026-annual-data-release/',
      'open_doors_academic_level.html':'https://opendoorsdata.org/data/international-students/academic-level/',
      'opt_proposal_2026.html':'https://www.govinfo.gov/content/pkg/FR-2026-10-08/html/2026-20660.htm',
    }
    for fn,url in docs.items(): jobs.append(('documentation/'+fn,url,'documentation',None))
    results=[]
    with ThreadPoolExecutor(max_workers=6) as ex:
        futures=[ex.submit(fetch,j) for j in jobs]
        for f in as_completed(futures):
            rec=f.result(); results.append(rec)
            if len(results)%20==0: print(f'{len(results)}/{len(jobs)}; downloaded {sum(r["status"]=="downloaded" for r in results)}',flush=True)
            (ROOT/'download_manifest.json').write_text(json.dumps(sorted(results,key=lambda r:r['file']),indent=2))
    print(json.dumps({'attempts':len(results),'downloaded':sum(r['status']=='downloaded' for r in results),'bytes':sum(r.get('bytes',0) for r in results)},indent=2))
if __name__=='__main__': main()
