"""Rambachan-Roth (2023) sensitivity for the institution-level share and the field-level counts.

Event studies (reference year 2007) with the full joint covariance of the coefficients:
  (1) institution: log nonresident share, all institutions, institution and state-by-year effects,
      CRV1 by institution (as scripts/frictions/inst_did_es.py);
  (2) field (demand calibration): 2008 cohort vs comparison fields, asinh counts (all fields) and
      log counts (fields with positive awards every year), long differences to 2007, covariance
      from field-level influence functions.
Target: theta = average effect over 2008-14 (P = 7 post years).
Restrictions on the bias delta (delta_2007 = 0, delta_pre = beta_pre):
  RM(Mbar): |delta_{t+1}-delta_t| <= Mbar * max pre-period |delta_{s+1}-delta_s|, post transitions;
  SD(M):    delta_t = s (t - 2007) + r_t for post years, where the linear pre-trend s is the
            GLS fit (through delta_2007 = 0) of the three pre-period coefficients and the post
            deviation r has |second differences| <= M starting from r_2007 = r'_2007 = 0.
            M = 0 is linear extrapolation of the pre-trend. Both sets are intervals in closed form:
  RM: theta in mean(b_post) -/+ c (P+1)/2,           c = Mbar * max|pre diff|
  SD: theta in mean(b_post) - s mean(j) -/+ M mean(j(j+1)/2),  j = 1..P.
Confidence sets: 20,000 draws b* ~ N(b, V); robust CI = [2.5% quantile of the lower bound,
97.5% quantile of the upper bound]. This parametric approximation is not the conditional /
FLCI procedure of the HonestDiD package; breakdown values are the smallest Mbar (M) at which
the robust CI contains zero. Writes calibration_v2/frictions/rr_sensitivity.csv.
"""
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf, warnings
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "calibration_v2/frictions"
PRE, POST = [2004, 2005, 2006], list(range(2008, 2015))

def inst():
    p = pd.read_parquet(OUT / "inst_panel.parquet"); p["state"] = p.state.fillna("XX")
    p["lsh"] = np.log((p.nr + 0.5) / (p.nr + p.dom + 1.0))
    yrs = [y for y in range(2004, 2020) if y != 2007]
    for y in yrs: p[f"ev{y}"] = p.E08 * (p.year == y)
    m = pf.feols("lsh ~ " + " + ".join(f"ev{y}" for y in yrs) + " | unitid + state^year", data=p, vcov={"CRV1": "unitid"})
    names = [f"ev{y}" for y in PRE + POST]
    idx = [list(m.tidy().index).index(n) for n in names]
    return m.tidy().Estimate.values[idx], m._vcov[np.ix_(idx, idx)]

def field(transform):
    D = ROOT / "research_audit_2026-10-27/data"
    cls = pd.read_parquet(D / "icpsr_checks/classification.parquet")[["cip", "cohort"]]
    v = pd.read_stata(D / "icpsr/248186/V1/ipeds_cip_panel_ready.dta", columns=["year", "CIPCODE", "AWLEVEL", "nra_t"], convert_categoricals=False)
    v = v[v.year.between(2004, 2014) & v.AWLEVEL.eq(7)].rename(columns={"CIPCODE": "cip"}).merge(cls, on="cip")
    c = v.pivot(index=["cip", "cohort"], columns="year", values="nra_t").dropna()
    if transform == "log":
        c = np.log(c[(c > 0).all(axis=1)])
    else:
        c = np.arcsinh(c)
    g = c.index.get_level_values("cohort").to_numpy()
    tr, ct = g == 2008, (g == 0) | (g > 2014)
    c, tr, ct = c[tr | ct], tr[tr | ct], ct[tr | ct]
    b, IF = [], []
    for y in PRE + POST:
        d = (c[y] - c[2007]).to_numpy(float)
        mt, mc = d[tr].mean(), d[ct].mean()
        inf = np.zeros(len(d)); inf[tr] = (d[tr] - mt) / tr.sum(); inf[ct] = -(d[ct] - mc) / ct.sum()
        b.append(mt - mc); IF.append(inf)
    IF = np.array(IF)
    return np.array(b), IF @ IF.T

XPRE = np.array([-3.0, -2.0, -1.0])
GLS = {}

def bounds(b, Mbar=None, M=None, Vpre=None):
    """b: (..., 10) = pre 2004-06, post 2008-14. Returns (lb, ub) of theta."""
    pre, post = b[..., :3], b[..., 3:]
    P = post.shape[-1]; j = np.arange(1, P + 1)
    mean_post = post.mean(-1)
    if Mbar is not None:
        full = np.concatenate([pre, np.zeros(pre.shape[:-1] + (1,))], -1)
        c = Mbar * np.abs(np.diff(full, axis=-1)).max(-1)
        h = c * (P + 1) / 2
        return mean_post - h, mean_post + h
    Wi = np.linalg.inv(Vpre)
    s0 = (pre @ (Wi @ XPRE)) / (XPRE @ Wi @ XPRE)      # GLS slope of the pre-trend
    mid = mean_post - s0 * j.mean()
    h = M * (j * (j + 1) / 2).mean()
    return mid - h, mid + h

rng = np.random.default_rng(7)
rows = []
for name, (b, V) in {"institution: log nonresident share": inst(),
                     "field 2008 cohort: asinh nonresident awards": field("asinh"),
                     "field 2008 cohort: log nonresident awards (positive fields)": field("log")}.items():
    draws = rng.multivariate_normal(b, V, size=20000)
    se_avg = float(np.sqrt(np.full(7, 1 / 7) @ V[3:, 3:] @ np.full(7, 1 / 7)))
    pre_idx = slice(0, 3)
    wald = float(b[pre_idx] @ np.linalg.solve(V[pre_idx, pre_idx], b[pre_idx]))
    rows.append(dict(series=name, restriction="none", param=np.nan, lb=b[3:].mean(), ub=b[3:].mean(),
                     ci_lo=b[3:].mean() - 1.96 * se_avg, ci_hi=b[3:].mean() + 1.96 * se_avg, pre_wald_chi2_3=wald))
    for kind, grid in (("RM", np.round(np.arange(0, 3.001, 0.05), 2)), ("SD", np.round(np.arange(0, 0.1001, 0.0025), 4))):
        for x in grid:
            kw = {"Mbar": x} if kind == "RM" else {"M": x, "Vpre": V[:3, :3]}
            lb, ub = bounds(b, **kw); dl, du = bounds(draws, **kw)
            rows.append(dict(series=name, restriction=kind, param=x, lb=float(lb), ub=float(ub),
                             ci_lo=float(np.quantile(dl, 0.025)), ci_hi=float(np.quantile(du, 0.975)), pre_wald_chi2_3=wald))
r = pd.DataFrame(rows)
r.to_csv(OUT / "rr_sensitivity.csv", index=False)
summ = []
for name, g in r.groupby("series", sort=False):
    base = g[g.restriction == "none"].iloc[0]
    line = dict(series=name, avg_post=base.lb, ci=f"[{base.ci_lo:.3f}, {base.ci_hi:.3f}]")
    for kind in ("RM", "SD"):
        k = g[g.restriction == kind]
        brk = k[k.ci_lo <= 0].param.min()
        line[f"{kind}_breakdown"] = brk
        at0 = k[k.param == 0].iloc[0]; line[f"{kind}0_ci"] = f"[{at0.ci_lo:.3f}, {at0.ci_hi:.3f}]"
    rm1 = g[(g.restriction == "RM") & (g.param == 1.0)].iloc[0]; line["RM1_ci"] = f"[{rm1.ci_lo:.3f}, {rm1.ci_hi:.3f}]"
    summ.append(line)
s = pd.DataFrame(summ); s.to_csv(OUT / "rr_summary.csv", index=False)
pd.set_option("display.width", 250); print(s.to_string(index=False))
