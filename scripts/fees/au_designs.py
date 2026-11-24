"""Phase A2: Australian fee-shock designs. Usage: au_designs.py BLOCK (d485 | es485 | sub500 | asean).
Appends coefficient rows to calibration_v2/fees/au_results.csv; event studies to au_event_<block>.csv."""
from pathlib import Path
import sys, numpy as np, pandas as pd, pyfixest as pf, warnings
from scipy import stats
warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parents[2] / "calibration_v2/fees"
block = sys.argv[1]
d = pd.read_parquet(OUT / "au_panel.parquet")
d["lpool"] = np.log1p(d.pool.fillna(0))
d["lgdp"] = np.log(d.gdppc)
mu = np.log(d.drop_duplicates("cit").gdppc).mean()
d["lgdp_c"] = d.lgdp - mu                    # centred log GDP per capita
d["burden"] = 1500 / d.gdppc                 # AUD 2,300 increase ~ USD 1,500, as a share of GDP per capita
d["cit_cm"] = d.cit + "_" + d.cm.astype(str)
rows = []
def fit(tag, df, dep, rhs, fe="cit_cm + ym", design="", note=""):
    df = df.dropna(subset=[c for c in rhs.replace("+", " ").split() if c in df.columns])
    m = pf.fepois(f"{dep} ~ {rhs} | {fe}", data=df, vcov={"CRV1": "cit"})
    t = m.tidy()
    for v in t.index:
        rows.append(dict(design=design, spec=tag, dep=dep, term=v, est=t.loc[v, "Estimate"], se=t.loc[v, "Std. Error"],
                         p=t.loc[v, "Pr(>|t|)"], n=m._N, cits=df.cit.nunique(), dep_sum=df[dep].sum(), note=note))
    print(tag, dep, {v: (round(t.loc[v, 'Estimate'], 4), round(t.loc[v, 'Std. Error'], 4)) for v in t.index}, "N", m._N, flush=True)
    return m
def win(a, b): return d[(d.ym >= a) & (d.ym <= b)]

if block == "d485":
    act = d.groupby("cit").l485.transform(lambda x: x[(d.ym >= 202307)].sum()) >= 20
    for (a, b, sh, tag) in [(202409, 202609, 202603, "main 2024-09..2026-09"), (202307, 202609, 202603, "long 2023-07..2026-09"),
                            (202309, 202509, 202503, "placebo break 2025-03"), (202209, 202406, 202403, "placebo break 2024-03 (post Mar-Jun)")]:
        x = win(a, b)[act].copy(); x["post"] = (x.ym >= sh).astype(float)
        x["post_x"] = x.post * (~x.exempt); x["post_lgdp"] = x.post * x.lgdp_c; x["post_burden"] = x.post * x.burden
        x["postA_x"] = x["post_x"] * (x.ym % 100 != sh % 100)    # post excluding the break month itself
        fit(tag + " | non-exempt vs Pacific/TL", x, "l485", "post_x + lpool", design="485 exempt DiD")
        ne = x[~x.exempt]
        fit(tag + " | dose: log GDPpc (non-exempt)", ne, "l485", "post_lgdp + lpool", design="485 GDPpc dose")
        fit(tag + " | dose: burden (non-exempt)", ne, "l485", "post_burden + lpool", design="485 burden dose")
        if tag.startswith("main"):
            fit(tag + " | dose: log GDPpc, no pool control", ne, "l485", "post_lgdp", design="485 GDPpc dose")
            fit(tag + " | dose: log GDPpc, excl. March 2026", ne[ne.ym != 202603], "l485", "post_lgdp + lpool", design="485 GDPpc dose")
            fit(tag + " | dose: log GDPpc, top-30 nationalities", ne[ne.cit.isin(ne.groupby('cit').l485.sum().nlargest(30).index)],
                "l485", "post_lgdp + lpool", design="485 GDPpc dose")
            fit(tag + " | dose: log GDPpc, secondary applicants", ne, "l485_sec", "post_lgdp + lpool", design="485 GDPpc dose")
            fit(tag + " | dose: log GDPpc, grants (outcome)", ne, "g485", "post_lgdp + lpool", design="485 GDPpc dose")
            fit(tag + " | exempt DiD excl. Fiji", x[x.cit != "Fiji"], "l485", "post_x + lpool", design="485 exempt DiD")

if block == "es485":
    act = d.groupby("cit").l485.transform(lambda x: x[(d.ym >= 202307)].sum()) >= 20
    x = win(202307, 202609)[act & ~d.exempt].copy()
    months = sorted(x.ym.unique()); ev = [m for m in months if m >= 202503 and m != 202602]
    for m in ev: x[f"e{m}"] = x.lgdp_c * (x.ym == m)
    mod = pf.fepois("l485 ~ " + " + ".join(f"e{m}" for m in ev) + " + lpool | cit_cm + ym", data=x, vcov={"CRV1": "cit"})
    t = mod.tidy(); pre = [f"e{m}" for m in ev if m < 202602]
    b = t.loc[pre, "Estimate"].values
    idx = [list(t.index).index(v) for v in pre]; V = mod._vcov[np.ix_(idx, idx)]
    W = float(b @ np.linalg.solve(V, b)); pW = 1 - stats.chi2.cdf(W, len(pre))
    print("pre-period joint Wald (dose x month, 2025-03..2026-01): chi2=%.2f df=%d p=%.3f" % (W, len(pre), pW))
    e = t.loc[[f"e{m}" for m in ev], ["Estimate", "Std. Error"]].reset_index(); e["ym"] = ev
    e.to_csv(OUT / "au_event_485_gdpdose.csv", index=False); print(e.round(3).to_string(index=False))
    rows.append(dict(design="485 GDPpc dose", spec="event study pre-test", term="joint pre (11 months)", est=W, se=np.nan, p=pW,
                     n=mod._N, cits=x.cit.nunique()))
    # exempt DiD event study, quarterly bins
    y = win(202307, 202609)[act].copy()
    y["q"] = ((y.ym // 100) * 10 + ((y.ym % 100 - 1) // 3 + 1))
    qs = sorted(y.q.unique())
    evq = [q for q in qs if q != 20261 and q >= 20251]
    for q in evq: y[f"q{q}"] = (~y.exempt) * (y.q == q)
    mod2 = pf.fepois("l485 ~ " + " + ".join(f"q{q}" for q in evq) + " + lpool | cit_cm + ym", data=y, vcov={"CRV1": "cit"})
    t2 = mod2.tidy(); print("exempt DiD by quarter (base 2026Q1):"); print(t2.round(3).to_string())
    t2.reset_index().to_csv(OUT / "au_event_485_exempt.csv", index=False)

if block == "sub500":
    act = d.groupby("cit").l500_on.transform(lambda x: x[(d.ym >= 202307)].sum()) >= 20
    for (a, b, sh, tag) in [(202409, 202609, 202603, "main"), (202309, 202509, 202503, "placebo break 2025-03")]:
        x = win(a, b)[act].copy(); x["post"] = (x.ym >= sh).astype(float)
        x["post_x"] = x.post * (~x.exempt); x["post_lgdp"] = x.post * x.lgdp_c
        fit(tag + " | onshore 500: non-exempt vs Pacific/TL", x, "l500_on", "post_x + lpool", design="500 onshore substitution")
        fit(tag + " | onshore 500: dose log GDPpc", x[~x.exempt], "l500_on", "post_lgdp + lpool", design="500 onshore substitution")
    # relative: 485 vs onshore 500 for the same nationality-month (stacked)
    x = win(202307, 202609)[act & ~d.exempt].copy(); x["post"] = (x.ym >= 202603).astype(float)
    s = pd.concat([x.assign(y=x.l485, g="485"), x.assign(y=x.l500_on, g="500on")])
    s["post485"] = s.post * (s.g == "485"); s["post485_lgdp"] = s.post485 * s.lgdp_c
    s["cg_cm"] = s.cit_cm + s.g; s["cy"] = s.cit + s.ym.astype(str); s["gy"] = s.g + s.ym.astype(str)
    fit("485 vs onshore 500 (stacked): post x 485 x log GDPpc", s, "y", "post485_lgdp", fe="cg_cm + cy + gy", design="500 onshore substitution",
        note="cit x month FE absorb nationality-specific cohort shocks")

if block == "asean":
    x0 = d[~d.pacific500].copy()
    act = x0.groupby("cit").l500_off.transform(lambda x: x[(x0.ym >= 202307)].sum()) >= 50
    for (a, b, sh, tag) in [(202407, 202609, 202607, "main Jul-2026 tiering"), (202307, 202509, 202507, "placebo Jul-2025"),
                            (202207, 202409, 202407, "placebo Jul-2024")]:
        x = x0[act & (x0.ym >= a) & (x0.ym <= b)].copy(); x["post"] = (x.ym >= sh).astype(float)
        x["post_nonasean"] = x.post * (~x.asean)
        fit(tag + " | offshore award-sector 500: non-ASEAN vs ASEAN", x, "l500_off_award", "post_nonasean", design="500 ASEAN tier")
        s = pd.concat([x.assign(y=x.l500_off_award, g="award"), x.assign(y=x.l500_off_elicos, g="elicos")])
        s["ddd"] = s.post_nonasean * (s.g == "award")
        s["cg_cm"] = s.cit_cm + s.g; s["cy"] = s.cit + s.ym.astype(str); s["gy"] = s.g + s.ym.astype(str)
        fit(tag + " | triple diff (award vs ELICOS/non-award)", s, "y", "ddd", fe="cg_cm + cy + gy", design="500 ASEAN tier")
    x = x0[act & (x0.ym >= 202407)].copy()
    ev = [m for m in sorted(x.ym.unique()) if m >= 202507 and m != 202606]
    for m in ev: x[f"e{m}"] = (~x.asean) * (x.ym == m)
    mod = pf.fepois("l500_off_award ~ " + " + ".join(f"e{m}" for m in ev) + " | cit_cm + ym", data=x, vcov={"CRV1": "cit"})
    t = mod.tidy(); pre = [f"e{m}" for m in ev if m < 202606]; idx = [list(t.index).index(v) for v in pre]
    b = t.loc[pre, "Estimate"].values; V = mod._vcov[np.ix_(idx, idx)]
    W = float(b @ np.linalg.solve(V, b)); pW = 1 - stats.chi2.cdf(W, len(pre))
    print("ASEAN pre-test chi2=%.2f df=%d p=%.3f" % (W, len(pre), pW)); print(t.round(3).to_string())
    t.reset_index().assign(ym=ev).to_csv(OUT / "au_event_asean.csv", index=False)
    rows.append(dict(design="500 ASEAN tier", spec="event study pre-test", term=f"joint pre ({len(pre)} months)", est=W, p=pW, n=mod._N))

f = OUT / "au_results.csv"
pd.DataFrame(rows).to_csv(f, mode="a", header=not f.exists(), index=False)
