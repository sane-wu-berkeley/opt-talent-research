"""Priority 1 robustness: event studies on the NR share and the NR-minus-DOM triple difference,
and an exposure-specific linear pre-trend extrapolation (Rambachan-Roth style check, linear).

    python scripts/frictions/inst_did_es.py           # share, DDD and asinh NR (both samples)
    python scripts/frictions/inst_did_es.py --extra   # asinh DOM and Poisson NR; merged into the
                                                      # same output files (run after the first)
"""
from pathlib import Path
import sys
import numpy as np, pandas as pd, pyfixest as pf, warnings
warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parents[2] / "calibration_v2/frictions"
p = pd.read_parquet(OUT / "inst_panel.parquet"); p["state"] = p.state.fillna("XX")
p["y_nr"] = np.arcsinh(p.nr); p["y_dom"] = np.arcsinh(p.dom)
p["lsh"] = np.log((p.nr + 0.5) / (p.nr + p.dom + 1.0))
yrs = [y for y in range(2004, 2020) if y != 2007]
for y in yrs: p[f"ev{y}"] = p.E08 * (p.year == y)
evs = " + ".join(f"ev{y}" for y in yrs)
out = []; pre = []
def es(tag, d, dep, fe, pois=False):
    est = pf.fepois if pois else pf.feols
    m = est(f"{dep} ~ {evs} | {fe}", data=d, vcov={"CRV1": "unitid"})
    t = m.tidy(); b = t.Estimate.values; V = m._vcov
    idx = [list(t.index).index(f"ev{y}") for y in (2004, 2005, 2006)]
    bp = b[idx]; Vp = V[np.ix_(idx, idx)]
    F = float(bp @ np.linalg.solve(Vp, bp)) / 3
    from scipy import stats
    pF = 1 - stats.f.cdf(F, 3, d.unitid.nunique() - 1)
    # linear pre-trend: slope through (2004..2007) with 2007=0, extrapolate to post years
    xs = np.array([2004, 2005, 2006, 2007]) - 2007; ys = np.r_[bp, 0.0]
    slope = np.polyfit(xs, ys, 1)[0]
    for v in t.index:
        y = int(v[2:]); out.append(dict(tag=tag, year=y, est=t.loc[v, "Estimate"], se=t.loc[v, "Std. Error"],
                                        detrended=t.loc[v, "Estimate"] - slope * (y - 2007)))
    print(f"{tag:34s} pre-trend F={F:5.2f} p={pF:.3f}  pre-slope/yr={slope:+.3f}")
    pre.append(dict(tag=tag, F=F, p=pF, df1=3, df2=d.unitid.nunique() - 1, slope=slope))
    return m
EXTRA = "--extra" in sys.argv
for sname, s in [("all", p), ("pre_nr>=10", p[p.pre_nr >= 10])]:
    if EXTRA:
        es(f"{sname}|asinh DOM", s, "y_dom", "unitid + state^year")
        es(f"{sname}|PPML NR", s, "nr", "unitid + state^year", pois=True)
        continue
    es(f"{sname}|NR share", s, "lsh", "unitid + state^year")
    st = pd.concat([s.assign(g=1, y=s.y_nr), s.assign(g=0, y=s.y_dom)])
    for y in yrs: st[f"ev{y}"] = st[f"ev{y}"] * st.g
    st["ug"] = st.unitid.astype(str) + "_" + st.g.astype(str)
    st["yg"] = st.year.astype(str) + "_" + st.g.astype(str)
    st["uy"] = st.unitid.astype(str) + "_" + st.year.astype(str)
    es(f"{sname}|DDD NR-DOM", st, "y", "ug + yg + uy")
    es(f"{sname}|asinh NR", s, "y_nr", "unitid + state^year")
e = pd.DataFrame(out); pr = pd.DataFrame(pre)
if EXTRA:   # merge with the first run's results, replacing any earlier rows for these tags
    e0 = pd.read_csv(OUT / "p1_event_study_robust.csv"); p0 = pd.read_csv(OUT / "p1_pretrend_tests.csv")
    e = pd.concat([e0[~e0.tag.isin(e.tag.unique())], e], ignore_index=True)
    pr = pd.concat([p0[~p0.tag.isin(pr.tag.unique())], pr], ignore_index=True)
e.to_csv(OUT / "p1_event_study_robust.csv", index=False)
pr.to_csv(OUT / "p1_pretrend_tests.csv", index=False)
pd.set_option("display.width", 250)
print(e.pivot_table(index="year", columns="tag", values="est").round(3).to_string())
print(e.pivot_table(index="year", columns="tag", values="se").round(3).to_string())
print("detrended:"); print(e.pivot_table(index="year", columns="tag", values="detrended").round(3).to_string())
# averages
for tag, g in e.groupby("tag"):
    a = g[g.year.between(2008, 2014)]; b = g[g.year.between(2015, 2019)]
    print(f"{tag:26s} mean 2008-14 {a.est.mean():+.3f} (detr {a.detrended.mean():+.3f}) | 2015-19 {b.est.mean():+.3f} (detr {b.detrended.mean():+.3f})")
