"""Run the deposited do-file with licensed local Stata, keeping outputs outside V1."""
from pathlib import Path
import shutil
import re
import subprocess
import sys
from icpsr_inputs import V1,CHECK

def run():
    names=['stata-mp','stata-se','stata','stata-be']
    candidates=[shutil.which(name) for name in names]
    for root in [Path('/Applications'),Path.home()/'Applications']:
        for name in names:
            candidates.extend(root.glob('**/Stata*.app/Contents/MacOS/'+name))
    executable=next((str(p) for p in candidates if p and Path(p).is_file()),None)
    if not executable:
        print('Native run unavailable: no licensed Stata command-line executable found.');return 2
    work=CHECK/'stata_run';work.mkdir(exist_ok=True)
    for src in [*sorted(V1.glob('C*_A.dta')),*sorted(V1.glob('*.xlsx'))]:
        target=work/src.name
        if not target.exists():target.symlink_to(src.resolve())
    body=(V1/'1_program.do').read_text()
    body,n=re.subn(r'^cd ".*?"\s*$', 'cd "."',body,count=1,flags=re.M)
    assert n==1
    (work/'v1.do').write_text(body+'\n'+'display "NATIVE_V1_FINISHED"'+'\n')
    log=work/'v1.log'
    log.unlink(missing_ok=True)
    result=subprocess.run([executable,'-b','do','v1.do'],cwd=work)
    ok=log.exists() and re.search(r'^NATIVE_V1_FINISHED\s*$',log.read_text(errors='replace'),re.M)
    print('Native Stata log:',log)
    return 0 if ok and result.returncode==0 else 1
if __name__=='__main__':sys.exit(run())
