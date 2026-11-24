"""Priority 2 sample: leave-school-out monthly processing-delay index and I-20 buffer groups."""
from pathlib import Path
import numpy as np, pandas as pd
OUT = Path(__file__).resolve().parents[2] / "calibration_v2/frictions"
d = pd.read_parquet(OUT / "sevis_programs.parquet", columns=["school", "citizen", "cip", "end_date", "a0", "auth", "fy",
                    "tuition", "personal", "otherfund", "schoolfund", "campusfund"])
d = d[d.tuition.notna() & (d.tuition > 0) & d.personal.notna() & d.cip.notna()].copy()
d["end_date"] = pd.to_datetime(d.end_date)
d["em"] = (d.end_date.dt.year * 100 + d.end_date.dt.month).astype("int32")
d["cal"] = d.end_date.dt.month.astype("int8")
d["gap"] = (d.a0 - d.end_date).dt.days.astype("float32")
d["late"] = (d.gap > 60).astype("float32").where(d.auth)
d = d.drop(columns=["a0", "end_date"])
d["school"] = d.school.astype("category"); d["citizen"] = d.citizen.fillna("NA").astype("category")
a = d[d.auth]
nm = a.groupby("em").late.agg(["sum", "count"])
ns = a.groupby(["em", "school"], observed=True).late.agg(["sum", "count"]).add_suffix("_s")
d = d.join(nm, on="em").join(ns, on=["em", "school"])
d[["sum_s", "count_s"]] = d[["sum_s", "count_s"]].fillna(0)
d["D"] = ((d["sum"] - d.sum_s) / (d["count"] - d.count_s)).astype("float32")
d = d[d["count"] >= 300].drop(columns=["sum", "count", "sum_s", "count_s"])
mD = d.groupby("em").D.mean()
d["D_lead"] = (d.em + 100).map(mD).astype("float32"); d["D_lag"] = (d.em - 100).map(mD).astype("float32")
for c in ["otherfund", "schoolfund", "campusfund"]: d[c] = d[c].fillna(0)
d["ext"] = d.personal + d.otherfund - d.tuition
d["tot"] = d.ext + d.schoolfund + d.campusfund
g = [d.school.cat.codes, d.fy]
for c in ["ext", "tot"]:
    r = d.groupby(g)[c].rank(pct=True); n = d.groupby(g)[c].transform("size")
    d[f"thin_{c}"] = ((r <= 0.25) & (n >= 8)).astype("float32")
d["nopersonal"] = ((d.personal == 0) & (d.otherfund == 0)).astype("float32")
d["sc"] = (d.school.astype(str) + "|" + d.cip.str[:4]).astype("category")
mu, sd = d.D.mean(), d.D.std()
for c in ["D", "D_lead", "D_lag"]: d[c + "z"] = ((d[c] - mu) / sd).astype("float32")
d["authf"] = d.auth.astype("float32")
d = d.drop(columns=["cip", "personal", "otherfund", "schoolfund", "campusfund", "tuition"])
d.to_parquet(OUT / "p2_sample.parquet", index=False)
print(len(d), "rows; D mean %.3f sd %.3f" % (mu, sd))
