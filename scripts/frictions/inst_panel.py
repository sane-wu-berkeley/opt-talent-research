"""Priority 1 data: institution-year nonresident and domestic master's awards, 2004-19,
with pre-2008 exposure to STEM-OPT-eligible fields. First majors only. Sources: ICPSR V1
IPEDS completions (C2004_A ... C2019_A), the dated STEM-list classification, IPEDS HD2015 state."""
import zipfile, io
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "research_audit_2026-10-27/data"
V1 = DATA / "icpsr/248186/V1"
OUT = ROOT / "calibration_v2/frictions"

pieces = []
for y in range(2004, 2020):
    nr = "CRACE17" if y < 2008 else "CNRALT"
    tot = "CRACE24" if y < 2008 else "CTOTALT"
    d = pd.read_stata(V1 / f"C{y}_A.dta", columns=["UNITID", "CIPCODE", "MAJORNUM", "AWLEVEL", nr, tot],
                      convert_categoricals=False)
    d = d[(d.AWLEVEL == 7) & (d.MAJORNUM == 1) & d.CIPCODE.astype(str).str.fullmatch(r"\d{2}\.\d{4}")]
    pieces.append(pd.DataFrame({"unitid": d.UNITID.astype(int), "cip": d.CIPCODE.astype(str), "year": y,
                                "nr": d[nr].astype(float), "total": d[tot].astype(float)}))
a = pd.concat(pieces, ignore_index=True)
a["dom"] = a.total - a.nr
cls = pd.read_parquet(DATA / "icpsr_checks/classification.parquet")[["cip", "cohort"]].drop_duplicates("cip")
a = a.merge(cls, on="cip", how="left")
pre = a[a.year.between(2004, 2007)]
unc = 100 * pre.loc[pre.cohort.isna(), "nr"].sum() / pre.nr.sum()
print("pre-period NR awards with unclassified CIP: %.2f%%" % unc)
import json; (OUT / "inst_panel_meta.json").write_text(json.dumps({"pre_nr_unclassified_pct": unc}, indent=2))
g = pre.assign(e08=pre.nr * (pre.cohort == 2008), e1112=pre.nr * pre.cohort.isin([2011, 2012]),
               e16=pre.nr * (pre.cohort == 2016)).groupby("unitid")[["nr", "e08", "e1112", "e16"]].sum()
g = g[g.nr > 0]
exp = pd.DataFrame({"pre_nr": g.nr, "E08": g.e08 / g.nr, "E1112": g.e1112 / g.nr, "E16": g.e16 / g.nr})
panel = a.groupby(["unitid", "year"])[["nr", "dom"]].sum().reset_index()
full = pd.MultiIndex.from_product([exp.index, range(2004, 2020)], names=["unitid", "year"])
panel = panel.set_index(["unitid", "year"]).reindex(full).reset_index()
# reported-in-year indicator (institution filed any master's completions that year)
rep = a.groupby(["unitid", "year"]).size().rename("reported")
panel = panel.merge(rep.reset_index(), on=["unitid", "year"], how="left")
panel["reported"] = panel.reported.notna()
panel[["nr", "dom"]] = panel[["nr", "dom"]].fillna(0.0)
panel = panel.merge(exp.reset_index(), on="unitid")
with zipfile.ZipFile(DATA / "ipeds/2015/hd2015.zip") as z:
    name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
    hd = pd.read_csv(z.open(name), encoding="latin-1", usecols=lambda c: c.upper() in ("UNITID", "STABBR"))
hd.columns = [c.upper() for c in hd.columns]
panel = panel.merge(hd.rename(columns={"UNITID": "unitid", "STABBR": "state"}), on="unitid", how="left")
panel.to_parquet(OUT / "inst_panel.parquet", index=False)
print(panel.shape, panel.unitid.nunique(), "institutions;", panel.state.isna().groupby(panel.unitid).first().mean().round(3), "without HD2015 state")
print(exp.describe().round(3).to_string())
