"""Task 11 input 3: post-completion OPT take-up among scheduled F-1 master's programs, by era.

Counts each program (release-local person ID, school, program dates) in the SEVIS release for
its scheduled-end federal fiscal year, as in scripts/historical_inputs/entry_and_takeup.py,
and extends the series to FY2022. Reproduces that script's FY2007-14 counts as a check.
"""
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "calibration_v2/work/sevis"
OUT = ROOT / "calibration_v2/task11_takeup.csv"
rows = []
for fy in range(2007, 2023):
    t = pq.read_table(SRC / f"y{fy}.parquet",
                      columns=["pid", "school", "begin_date", "end_date", "kind", "opt", "a0"]).to_pandas()
    end = pd.to_datetime(t.end_date, errors="coerce")
    t = t[t.pid.notna() & ((end + pd.DateOffset(months=3)).dt.year == fy)].copy()
    t["auth"] = (t.kind == "opt") & (t.opt == "post-completion") & t.a0.notna()
    g = t.groupby(["pid", "school", "begin_date", "end_date"], dropna=False).auth.any()
    rows.append(dict(fy=fy, scheduled_programs=len(g), with_authorization=int(g.sum())))
df = pd.DataFrame(rows)
df["per_100_scheduled"] = 100 * df.with_authorization / df.scheduled_programs
ref = pd.read_csv(ROOT / "calibration_v2/historical_inputs/sevis_within_release.tsv", sep="\t")
ref = ref[(ref.calendar == "federal_fy") & (ref.yr != "pooled")].astype({"yr": int}).set_index("yr")
chk = df.set_index("fy").loc[2007:2014]
match = (chk.with_authorization == ref.with_authorization).all() and (chk.scheduled_programs == ref.scheduled_programs).all()
print("reproduces FY2007-14 counts:", match)
years = df.copy()
for a, b in [(2007, 2014), (2015, 2019), (2015, 2022)]:
    s = years[years.fy.between(a, b)]
    df.loc[len(df)] = dict(fy=f"{a}-{b}", scheduled_programs=s.scheduled_programs.sum(),
                           with_authorization=s.with_authorization.sum(),
                           per_100_scheduled=100 * s.with_authorization.sum() / s.scheduled_programs.sum())
df.to_csv(OUT, index=False)
print(df.to_string())
