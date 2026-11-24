"""Task 1: home-currency depreciation over the six months before graduation, its interaction with the
leave-school-out processing-delay index, and placebo/sub-period checks.
Usage: fx_delay.py BLOCK  where BLOCK in {main, robust_tr, robust_fy, placebo, sub}; appends rows to fx_delay.csv."""
from pathlib import Path
import sys, gc, numpy as np, pandas as pd, pyfixest as pf, warnings
warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parents[2] / "calibration_v2/frictions"
block = sys.argv[1]
d = pd.read_parquet(OUT / "p2_sample.parquet", columns=["school", "sc", "citizen", "em", "fy", "auth", "authf", "late", "Dz"])
d = d[d.fy.between(2014, 2022)].copy(); d["citizen"] = d.citizen.astype(str)
fx = pd.read_parquet(OUT / "fx_country_month.parquet")
keep = fx.loc[~fx.excluded_regime & fx.lne.notna(), "citizen"].unique()
L = fx.dropna(subset=["lne"]).drop_duplicates(["citizen", "em"]).set_index(["citizen", "em"]).lne
def shift(em, k):
    p = pd.PeriodIndex(year=em // 100, month=em % 100, freq="M") + k
    return p.year * 100 + p.month
def lne_at(k):
    idx = pd.MultiIndex.from_arrays([d.citizen.values, shift(d.em.values, k)])
    return L.reindex(idx).to_numpy()
d["dep"] = lne_at(0) - lne_at(-6)
d["dep_lead"] = lne_at(12) - lne_at(6)
d["dep_lag"] = lne_at(-12) - lne_at(-18)
d = d[d.citizen.isin(keep) & d.dep.notna()].copy()
for c in ["dep", "dep_lead", "dep_lag"]:
    d[c] = d[c].clip(-0.3, 1.0)
    d[c + "15"] = (np.expm1(d[c]) >= 0.15).astype("float32").where(d[c].notna())
    d[c + "20"] = (np.expm1(d[c]) >= 0.20).astype("float32").where(d[c].notna())
    d[c + "10pct"] = (10 * d[c]).astype("float32")       # per 0.10 log-point depreciation
d["t"] = ((d.em // 100 - 2014) * 12 + d.em % 100).astype("float32")
big = d.citizen.value_counts(); big = big[big >= 5000].index   # country trends for countries with >= 5,000 programs (others share the common month FE)
if block == "robust_tr":
    for c in big: d[f"tr_{c[:12].replace(' ', '_').replace('(', '').replace(')', '')}"] = (d.t * (d.citizen == c)).astype("float32")
trends = " + ".join(c for c in d.columns if c.startswith("tr_"))
rows = []
def run(tag, df, dep, shock, fe="sc + em + citizen", extra=""):
    df = df.dropna(subset=[shock, dep]).assign(S=lambda x: x[shock], SD=lambda x: x[shock] * x["Dz"])
    m = pf.feols(f"{dep} ~ S + SD{extra} | {fe}", data=df, vcov={"CRV1": "citizen+em"}, lean=True, copy_data=False, store_data=False)
    t = m.tidy()
    r = dict(block=block, spec=tag, dep=dep, shock=shock, b_shock=t.loc["S", "Estimate"], se_shock=t.loc["S", "Std. Error"],
             p_shock=t.loc["S", "Pr(>|t|)"], b_x_delay=t.loc["SD", "Estimate"], se_x_delay=t.loc["SD", "Std. Error"],
             p_x_delay=t.loc["SD", "Pr(>|t|)"], n=m._N, countries=df.citizen.nunique(), months=df.em.nunique(),
             shock_mean=df[shock].mean(), shock_sd=df[shock].std(), dep_mean=df[dep].mean(),
             treated_countries=int(df.loc[df[shock] > 0, "citizen"].nunique()) if shock.endswith(("15", "20")) else None)
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True); rows.append(r); del m; gc.collect()
au = d[d.auth]
S = ["dep10pct", "dep15", "dep20"]
if block == "main":
    print("programs", len(d), "countries", d.citizen.nunique(), "months", d.em.nunique())
    for s in S:
        run("main", d, "authf", s); run("main, authorized", au, "late", s)
    run("main, excl. China+India", d[~d.citizen.isin(["china", "india"])], "authf", "dep10pct")
if block == "robust_tr":
    del au; gc.collect()
    for s in S:
        run("country-specific linear trends", d, "authf", s, extra=" + " + trends)
    run("country-specific linear trends, authorized", d[d.auth], "late", "dep10pct", extra=" + " + trends)
if block == "robust_fy":
    for s in S:
        run("country x FY FE", d, "authf", s, fe="sc + em + citizen^fy")
        run("country x FY FE, authorized", au, "late", s, fe="sc + em + citizen^fy")
if block == "placebo":
    for s in S:
        for side in ["lead", "lag"]:
            sp = s.replace("dep", f"dep_{side}")
            run(f"{side} placebo (12 months)", d, "authf", sp); run(f"{side} placebo (12 months), authorized", au, "late", sp)
    run("main + lead + lag jointly", d.dropna(subset=["dep_lead10pct", "dep_lag10pct"]), "authf", "dep10pct",
        extra=" + dep_lead10pct + dep_lag10pct")
if block == "sub":
    for a, b, tag in [(2014, 2016, "FY2014-16"), (2017, 2022, "FY2017-22")]:
        x = d[d.fy.between(a, b)]
        for s in S:
            run(tag, x, "authf", s); run(tag + ", authorized", x[x.auth], "late", s)
f = OUT / "fx_delay.csv"
pd.DataFrame(rows).to_csv(f, mode="a", header=not f.exists(), index=False)
