"""Priority 1: institution-level, recoding-robust DiD of nonresident master's awards on pre-2008
exposure to STEM-OPT-eligible fields. Within-school CIP relabelling cancels in institution totals."""
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf, warnings
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "calibration_v2/frictions"
p = pd.read_parquet(OUT / "inst_panel.parquet")
p["state"] = p.state.fillna("XX")
p["y_nr"] = np.arcsinh(p.nr); p["y_dom"] = np.arcsinh(p.dom)
p["lsh"] = np.log((p.nr + 0.5) / (p.nr + p.dom + 1.0))   # nonresident share (logit-ish)
p["post08"] = (p.year >= 2008).astype(int); p["post11"] = (p.year >= 2011).astype(int)
p["E08post"] = p.E08 * p.post08; p["E1112post"] = p.E1112 * p.post11
for y in range(2004, 2020):
    if y != 2007: p[f"ev{y}"] = p.E08 * (p.year == y)
evs = " + ".join(f"ev{y}" for y in range(2004, 2020) if y != 2007)
rows = []
def fit(name, df, fml, kind="ols"):
    m = (pf.feols if kind == "ols" else pf.fepois)(fml, data=df, vcov={"CRV1": "unitid"})
    t = m.tidy()
    for v in t.index:
        if v.startswith("ev"): continue
        rows.append(dict(spec=name, term=v, est=t.loc[v, "Estimate"], se=t.loc[v, "Std. Error"],
                         p=t.loc[v, "Pr(>|t|)"], n=m._N, insts=df.unitid.nunique()))
    return m
samples = {"all": p, "pre_nr>=10": p[p.pre_nr >= 10], "balanced_reporters":
           p[p.groupby("unitid").reported.transform("all")]}
for win, ymax in [("2004-14", 2014), ("2004-19", 2019)]:
    for sname, s in samples.items():
        d = s[s.year <= ymax]
        for fe, tag in [("unitid + year", "inst+yr"), ("unitid + state^year", "inst+st-yr")]:
            fit(f"{win}|{sname}|{tag}|asinh NR", d, f"y_nr ~ E08post + E1112post | {fe}")
            fit(f"{win}|{sname}|{tag}|asinh DOM (placebo)", d, f"y_dom ~ E08post + E1112post | {fe}")
            fit(f"{win}|{sname}|{tag}|log NR share", d, f"lsh ~ E08post + E1112post | {fe}")
        fit(f"{win}|{sname}|inst+st-yr|PPML NR", d, "nr ~ E08post + E1112post | unitid + state^year", "pois")
        fit(f"{win}|{sname}|inst+st-yr|PPML DOM", d, "dom ~ E08post + E1112post | unitid + state^year", "pois")
    # triple difference: stack NR and DOM, inst×group and year×group FE
    d = samples["pre_nr>=10"]; d = d[d.year <= ymax]
    st = pd.concat([d.assign(g=1, y=d.y_nr), d.assign(g=0, y=d.y_dom)])
    st["E08postNR"] = st.E08post * st.g; st["E1112postNR"] = st.E1112post * st.g
    st["ug"] = st.unitid.astype(str) + "_" + st.g.astype(str); st["yg"] = st.year.astype(str) + "_" + st.g.astype(str)
    st["uy"] = st.unitid.astype(str) + "_" + st.year.astype(str)
    fit(f"{win}|pre_nr>=10|DDD inst-yr FE|asinh NR-DOM", st, "y ~ E08postNR + E1112postNR | ug + yg + uy")
res = pd.DataFrame(rows); res.to_csv(OUT / "p1_inst_did.csv", index=False)
pd.set_option("display.width", 220)
print(res[res.term.isin(["E08post", "E08postNR"])].round(4).to_string(index=False))
# event studies
ev = []
for sname in ["all", "pre_nr>=10"]:
    for dep in ["y_nr", "y_dom"]:
        d = samples[sname]
        m = pf.feols(f"{dep} ~ {evs} | unitid + state^year", data=d, vcov={"CRV1": "unitid"})
        t = m.tidy()
        pre = [f"ev{y}" for y in (2004, 2005, 2006)]
        w = m.wald_test(R=np.eye(len(t))[[list(t.index).index(v) for v in pre]]) if hasattr(m, "wald_test") else None
        for v in t.index:
            ev.append(dict(sample=sname, dep=dep, year=int(v[2:]), est=t.loc[v, "Estimate"], se=t.loc[v, "Std. Error"]))
        try:
            print(sname, dep, "pre-trend joint F p =", round(float(w["pvalue"]), 3))
        except Exception as e:
            print(sname, dep, "wald:", w)
ev = pd.DataFrame(ev); ev.to_csv(OUT / "p1_event_study.csv", index=False)
print(ev.pivot_table(index="year", columns=["sample", "dep"], values=["est"]).round(3).to_string())
print(ev.pivot_table(index="year", columns=["sample", "dep"], values=["se"]).round(3).to_string())
