"""Priority 2 data: one row per F-1 master's program whose scheduled end (+3 months) falls in the
release's federal FY, FY2010-22, with I-20 funding, post-completion OPT authorization and its start."""
from pathlib import Path
import sys, numpy as np, pandas as pd, pyarrow.parquet as pq
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "calibration_v2/work/sevis"; OUT = ROOT / "calibration_v2/frictions"
cols = ["pid", "school", "state", "citizen", "cip", "begin_date", "end_date", "kind", "opt", "a0",
        "tuition", "personal", "otherfund", "schoolfund", "campusfund"]
key = ["pid", "school", "begin_date", "end_date"]
parts = []
for fy in range(2010, 2023):
    t = pq.read_table(SRC / f"y{fy}.parquet", columns=cols).to_pandas()
    t["end_date"] = pd.to_datetime(t.end_date, errors="coerce"); t["a0"] = pd.to_datetime(t.a0, errors="coerce")
    t = t[t.pid.notna() & ((t.end_date + pd.DateOffset(months=3)).dt.year == fy)]
    t["pc"] = (t.kind == "opt") & (t.opt == "post-completion") & t.a0.notna()
    t["a0pc"] = t.a0.where(t.pc)
    g = t.groupby(key, dropna=False, sort=False).agg(
        state=("state", "first"), citizen=("citizen", "first"), cip=("cip", "first"),
        tuition=("tuition", "max"), personal=("personal", "max"), otherfund=("otherfund", "max"),
        schoolfund=("schoolfund", "max"), campusfund=("campusfund", "max"),
        auth=("pc", "any"), a0=("a0pc", "min")).reset_index()
    g["fy"] = fy; parts.append(g); print(fy, len(g), round(g.auth.mean(), 3), flush=True)
d = pd.concat(parts, ignore_index=True)
d.to_parquet(OUT / "sevis_programs.parquet", index=False)
print(d.shape)
