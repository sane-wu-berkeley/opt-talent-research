"""Fresh re-estimate of the pooled csdid-style ATT (notyet, no covariates, 'simple' aggregation)
on the authors' saved panel, total degrees (AWLEVEL 12): their coded cohorts vs the minimal fix
(a listing at either the family or the six-digit level counts). Point estimates only."""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]
pan = pd.read_stata(R / "data/icpsr/248186/V1/ipeds_cip_panel_ready.dta", convert_categoricals=False,
                    columns=["CIPCODE", "AWLEVEL", "year", "cstreat", "asin_nra_t", "asin_domestic_t", "asin_total_t"])
pan = pan[pan.AWLEVEL == 12].copy()
pan["N"] = pan.groupby("CIPCODE").year.transform("size")
pan = pan[pan.N == 20]
V = pd.read_csv(R / "tables/merge_bug_recheck.csv", dtype=str).set_index("cipcode").astype(float)
Y = ["asin_nra_t", "asin_domestic_t", "asin_total_t"]

def att(df, gcol):
    d = df.copy(); d["g"] = d[gcol].astype(int)
    d = d[(d.g == 0) | (d.year - d.g).between(-5, 6)]          # do-file window trim
    w = d.pivot_table(index="CIPCODE", columns="year", values=Y)
    g = d.groupby("CIPCODE").g.first()
    num = np.zeros(3); den = 0.0
    for c in sorted(set(g) - {0}):
        tr = g.index[g == c]
        for t in range(c, min(c + 6, 2023) + 1):
            base = c - 1
            ctrl = g.index[(g == 0) | (g > t)]
            out = []
            for y in Y:
                dt = (w[(y, t)] - w[(y, base)]) if (y, t) in w and (y, base) in w else None
                a = dt.reindex(tr).dropna(); b = dt.reindex(ctrl).dropna()
                out.append(a.mean() - b.mean())
            num += len(tr) * np.array(out); den += len(tr)
    return num / den, g[g > 0].value_counts().sort_index().to_dict()

for lab, col in [("as coded (saved cstreat)", "cstreat"), ("fix update merge only", "fix_update_merge"),
                 ("fix xx.0000 read only", "fix_0000_read"), ("fix both", "fix_both")]:
    df = pan.assign(**{k: pan.CIPCODE.map(V[k]) for k in V.columns})
    est, coh = att(df, col)
    print(f"{lab:22s} nonresident {est[0]:.4f}  domestic {est[1]:.4f}  total {est[2]:.4f}  cohorts {coh}")
