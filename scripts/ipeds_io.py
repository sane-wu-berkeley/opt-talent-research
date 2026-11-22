"""Use NCES local archives first, with bounded network access for missing inputs."""
import subprocess
import zipfile
from common import *
manifest={}
def load(year, stem, wanted):
    p=IPEDS/str(year)/(stem+'.zip')
    p.parent.mkdir(parents=True,exist_ok=True)
    gap=p.with_suffix('.unavailable')
    if not p.exists() and gap.exists():
        manifest[stem]=['unavailable',gap.read_text().strip(),'']
        return None
    if not p.exists():
        tmp=p.with_suffix('.partial')
        for attempt in range(2):
            result=subprocess.run(['curl','-fLsS','--max-time','15','https://nces.ed.gov/ipeds/datacenter/data/'+p.name,'-o',str(tmp)],capture_output=True)
            if result.returncode==0 and zipfile.is_zipfile(tmp):
                tmp.replace(p);break
            if b'404' in result.stderr: break
        tmp.unlink(missing_ok=True)
        if not p.exists():
            reason=result.stderr.decode().strip() or 'invalid archive'
            gap.write_text(reason)
            manifest[stem]=['unavailable',reason,''];return None
    with zipfile.ZipFile(p) as z:
        files=[n for n in z.namelist() if n.lower().endswith('.csv')]
        rv=[n for n in files if '_rv.' in n.lower()]
        member=(rv or files)[0]
        release='revised/final' if rv else ('provisional' if stem=='c2024_a' else 'single available')
        manifest[stem]=[member,release,digest(p)]
        with z.open(member) as f:
            d=pd.read_csv(f,usecols=lambda s:s.lstrip('ï»¿\ufeff').strip().upper() in wanted,dtype=str,encoding='latin1',low_memory=False,skipinitialspace=False)
    d.columns=d.columns.str.lstrip('ï»¿\ufeff').str.strip().str.upper()
    return d
