"""Run all five stages in order from any working directory. Use Python 3.12."""
import os
from pathlib import Path
import subprocess
import sys
home=Path(__file__).resolve().parent
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',
         NUMBA_NUM_THREADS='3',RAYON_NUM_THREADS='3',MPLBACKEND='Agg',
         PYTHONHASHSEED='0',SOURCE_DATE_EPOCH='0')
for name in ('01_eligibility','02_panels','03_identification','04_institutions','05_synthesis'):
    print(name,flush=True)
    subprocess.run([sys.executable,str(home/(name+'.py'))],env=env,check=True)
