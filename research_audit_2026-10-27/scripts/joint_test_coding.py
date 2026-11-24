"""Joint inference on the deposited vs corrected first-eligibility coding (openICPSR 248186).

Both pooled not-yet-treated ATTs (as in reestimate_pooled.py) are computed on the same
balanced total-degree fields; a paired nonparametric bootstrap over fields (same draw for both
codings) gives the standard error of their difference, so the covariance between the two
estimates is accounted for. Writes tables/joint_test_coding.tsv.
"""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]
pan = pd.read_stata(R / "data/icpsr/248186/V1/ipeds_cip_panel_ready.dta", convert_categoricals=False,
                    columns=["CIPCODE", "AWLEVEL", "year", "cstreat", "asin_nra_t", "asin_domestic_t", "asin_total_t"])
pan = pan[pan.AWLEVEL == 12]
pan = pan[pan.groupby("CIPCODE").year.transform("size") == 20]
V = pd.read_csv(R / "tables/merge_bug_recheck.csv", dtype=str).set_index("cipcode").astype(float)
Y = ["asin_nra_t", "asin_domestic_t", "asin_total_t"]
years = np.arange(2004, 2024)
W = {y: pan.pivot(index="CIPCODE", columns="year", values=y).reindex(columns=years) for y in Y}
cips = W[Y[0]].index
G = {"coded": pan.groupby("CIPCODE").cstreat.first().reindex(cips).astype(int).to_numpy(),
     "fix_update_merge": V.fix_update_merge.reindex(cips).astype(int).to_numpy(),
     "fix_both": V.fix_both.reindex(cips).astype(int).to_numpy()}
A = {y: W[y].to_numpy(float) for y in Y}

def att(g, w):
    """g: cohort per field; w: field weights (bootstrap counts). Do-file window trim applied."""
    num = np.zeros(3); den = 0.0
    yi = {y: i for i, y in enumerate(years)}
    for c in np.unique(g[g > 0]):
        tr = g == c
        for t in range(c, min(c + 6, 2023) + 1):
            base = c - 1
            ctrl = (g == 0) | (g > t)
            # treated fields are observed in their window; not-yet-treated controls must be
            # inside their own window at both dates (do-file trim) or never treated
            ok_c = ctrl & ((g == 0) | ((t - g >= -5) & (base - g >= -5)))
            wt, wc = w * tr, w * ok_c
            if wt.sum() == 0 or wc.sum() == 0:
                continue
            est = []
            for y in Y:
                dlt = A[y][:, yi[t]] - A[y][:, yi[base]]
                est.append((wt @ dlt) / wt.sum() - (wc @ dlt) / wc.sum())
            num += wt.sum() * np.array(est); den += wt.sum()
    return num / den

one = np.ones(len(cips))
pt = {k: att(g, one) for k, g in G.items()}
rng = np.random.default_rng(20261124)
B = 999
draws = {k: [] for k in G}
for _ in range(B):
    w = np.bincount(rng.integers(0, len(cips), len(cips)), minlength=len(cips)).astype(float)
    for k, g in G.items():
        draws[k].append(att(g, w))
D = {k: np.array(v) for k, v in draws.items()}
rows = []
for k in G:
    for j, y in enumerate(Y):
        rows.append(dict(coding=k, outcome=y, att=pt[k][j], se=D[k][:, j].std(ddof=1)))
for k in ("fix_update_merge", "fix_both"):
    for j, y in enumerate(Y):
        dd = D[k][:, j] - D["coded"][:, j]
        diff = pt[k][j] - pt["coded"][j]
        se = dd.std(ddof=1)
        corr = np.corrcoef(D[k][:, j], D["coded"][:, j])[0, 1]
        p = float(np.mean(np.abs(dd - dd.mean()) >= abs(diff)))  # bootstrap p (centered)
        rows.append(dict(coding=f"{k} minus coded", outcome=y, att=diff, se=se, corr=corr,
                         lo=diff - 1.96 * se, hi=diff + 1.96 * se, p_boot=p, z=diff / se))
r = pd.DataFrame(rows)
r.to_csv(R / "tables/joint_test_coding.tsv", sep="\t", index=False, float_format="%.6g", na_rep="NA")
pd.set_option("display.width", 220); print(r.round(4).to_string(index=False))
