"""Priority 2 estimates. Usage: p2_est.py THIN  (appends rows to p2_liquidity_delay.csv)."""
from pathlib import Path
import sys, numpy as np, pandas as pd, pyfixest as pf, warnings, gc
warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parents[2] / "calibration_v2/frictions"
thin = sys.argv[1]
d = pd.read_parquet(OUT / "p2_sample.parquet")
d["T"] = d[thin]
rows = []
def run(tag, df, dep, dvar="Dz"):
    df = df.dropna(subset=[dvar, dep]).assign(TD=lambda x: x["T"] * x[dvar])
    m = pf.feols(f"{dep} ~ TD + T | sc + em + citizen + T^cal + T^fy", data=df, vcov={"CRV1": "school+em"},
                 lean=True, copy_data=False, store_data=False)
    t = m.tidy().loc["TD"]
    r = dict(spec=tag, dep=dep, thin=thin, dvar=dvar, est=t.Estimate, se=t["Std. Error"], p=t["Pr(>|t|)"],
             n=m._N, schools=df.school.nunique(), months=df.em.nunique(), thin_share=df["T"].mean(),
             mean_dep_thin=df.loc[df["T"] == 1, dep].mean(), mean_dep_other=df.loc[df["T"] == 0, dep].mean())
    print(r, flush=True); rows.append(r); del m; gc.collect()
main = d[d.fy.between(2014, 2022)]
run("FY14-22 main", main, "authf")
run("FY14-22 lead placebo (D at m+12)", main, "authf", "D_leadz")
run("FY14-22 lag placebo (D at m-12)", main, "authf", "D_lagz")
run("FY10-13", d[d.fy.between(2010, 2013)], "authf")
run("FY14-22 authorized: own late start", main[main.auth], "late")
run("FY14-22 authorized: start gap days", main[main.auth], "gap")
f = OUT / "p2_liquidity_delay.csv"
pd.DataFrame(rows).to_csv(f, mode="a", header=not f.exists(), index=False)
