"""Run all five stages in order from any working directory. Use Python 3.12."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
home=Path(__file__).resolve().parent
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',
         NUMBA_NUM_THREADS='3',RAYON_NUM_THREADS='3',MPLBACKEND='Agg',
         PYTHONHASHSEED='0',SOURCE_DATE_EPOCH='0')
args=argparse.ArgumentParser(description=__doc__)
args.add_argument("--with-theory",action="store_true",help="Also run Stage 6 with the restored ICPSR V1 files")
with_theory=args.parse_args().with_theory
for name in ('01_eligibility','02_panels','03_identification','04_institutions','05_synthesis'):
    print(name,flush=True)
    subprocess.run([sys.executable,str(home/(name+'.py'))],env=env,check=True)

if with_theory:
    classification=home.parent/'research_audit_2026-10-27/data/icpsr_checks/classification.parquet'
    if not classification.exists():
        subprocess.run([sys.executable,str(home/'icpsr_inputs.py')],env=env,check=True)
    subprocess.run([sys.executable,str(home/'06_production_counterfactuals.py'),'--refresh-inputs'],env=env,check=True)
