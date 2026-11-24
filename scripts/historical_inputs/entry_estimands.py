"""Alternative estimands for the historical entry response used by Proposition 7.

Same field-level master's panel, cohorts and comparison fields as the headline estimate
(entry_and_takeup.run_did: deposited ICPSR 248186 counts, AWLEVEL 7, 2004-14, historical
first-eligibility cohorts 2008/2011/2012, comparison = never or first eligible after 2014).
Outcomes: asinh counts (headline), log counts on fields with positive nonresident awards in
every year, and Poisson (PPML) on counts including zeros. Each is reported for the 2008 cohort
alone and pooled over 2008-12. Writes calibration_v2/historical_inputs/entry_estimands.tsv.
"""
import numpy as np, pandas as pd, pyfixest as pf, warnings
from dol_files import OUT, ROOT
warnings.filterwarnings("ignore")
DATA = ROOT / "research_audit_2026-10-27/data"
YEARS = list(range(2004, 2015))

cls = pd.read_parquet(DATA / "icpsr_checks/classification.parquet")[["cip", "cohort"]]
v = pd.read_stata(DATA / "icpsr/248186/V1/ipeds_cip_panel_ready.dta",
                  columns=["year", "CIPCODE", "AWLEVEL", "nra_t"], convert_categoricals=False)
v = v[v.year.isin(YEARS) & v.AWLEVEL.eq(7)].rename(columns={"CIPCODE": "cip"}).merge(cls, on="cip", validate="m:1")
v["year"] = v.year.astype(int)
cnt = v.pivot(index=["cip", "cohort"], columns="year", values="nra_t").reindex(columns=YEARS).dropna()
assert len(cnt) == 764


def did(panel, cohorts):
    """Pooled equal-weight field contrast (as entry_and_takeup.estimator), field-clustered SE."""
    g = panel.index.get_level_values("cohort").to_numpy()
    ctrl = (g == 0) | (g > 2014)
    keep = ctrl | np.isin(g, cohorts)
    panel, g, ctrl = panel[keep], g[keep], ctrl[keep]
    terms = []
    for c in cohorts:
        tr = g == c
        for y in range(c, min(c + 6, 2014) + 1):
            d = (panel[y] - panel[c - 1]).to_numpy(float)
            mt, mc = d[tr].mean(), d[ctrl].mean()
            inf = np.zeros(len(d)); inf[tr] = (d[tr] - mt) / tr.sum(); inf[ctrl] = -(d[ctrl] - mc) / ctrl.sum()
            terms.append((tr, mt - mc, inf))
    n = sum(t.sum() for t, _, _ in terms)
    b = sum(t.sum() * x for t, x, _ in terms) / n
    acc = sum((t.sum() * inf + t * (x - b)) / n for t, x, inf in terms)
    return b, float(np.linalg.norm(acc)), int(sum(np.isin(g, cohorts))), int(ctrl.sum())


def ppml(panel, cohorts):
    """Stacked Poisson DiD: one stack per cohort (cohort + comparison fields, years to
    min(g+6, 2014)), field-by-stack and year-by-stack effects, one post coefficient,
    standard errors clustered by field."""
    rows = []
    for c in cohorts:
        sub = panel[[(x == c) or (x == 0) or (x > 2014) for x in panel.index.get_level_values("cohort")]]
        long = sub.stack().rename("y").reset_index().rename(columns={"level_2": "year"})
        long = long[long.year <= min(c + 6, 2014)]
        long["post"] = ((long.cohort == c) & (long.year >= c)).astype(float)
        long["fs"] = long.cip + f"_{c}"; long["ys"] = long.year.astype(str) + f"_{c}"
        rows.append(long)
    d = pd.concat(rows, ignore_index=True)
    m = pf.fepois("y ~ post | fs + ys", data=d, vcov={"CRV1": "cip"})
    t = m.tidy().loc["post"]
    tr = d[d.post > 0].cip.nunique()
    return float(t.Estimate), float(t["Std. Error"]), int(tr), int(d.cip.nunique() - tr), int(m._N)


out = []
pos = cnt[(cnt > 0).all(axis=1)]
for label, cohorts in [("2008 cohort", (2008,)), ("pooled 2008-12", (2008, 2011, 2012))]:
    for est, panel in [("asinh, all fields", np.arcsinh(cnt)), ("asinh, positive fields", np.arcsinh(pos)),
                       ("log, positive fields", np.log(pos))]:
        b, se, nt, nc = did(panel, cohorts)
        out.append(dict(estimand=est, cohorts=label, att=b, se=se, lo=b - 1.96 * se, hi=b + 1.96 * se,
                        treated=nt, controls=nc, obs=np.nan))
    b, se, nt, nc, N = ppml(cnt, cohorts)
    out.append(dict(estimand="PPML, all fields", cohorts=label, att=b, se=se, lo=b - 1.96 * se,
                    hi=b + 1.96 * se, treated=nt, controls=nc, obs=N))
r = pd.DataFrame(out)
assert abs(r.query("estimand=='asinh, all fields' and cohorts=='pooled 2008-12'").att.iloc[0] - 0.1269) < 5e-5
r.to_csv(OUT / "entry_estimands.tsv", sep="\t", index=False, float_format="%.10g", na_rep="NA")
pd.set_option("display.width", 200); print(r.round(4).to_string(index=False))
print("positive-count fields:", len(pos), "of", len(cnt))
