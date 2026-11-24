"""Task 2 benchmark: Open Doors primary source of funding, graduate-level percentages by year."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
d = pd.read_excel(ROOT / "research_audit_2026-10-27/data/open_doors/Census_Primary-Source-of-Funding_OD25_Website.xlsx", header=None)
labels = d.iloc[:, 1]
rows = []
for j in range(d.shape[1]):
    if str(d.iat[2, j]).strip() == "Graduate":
        k = j
        while pd.isna(d.iat[1, k]): k -= 1
        yr = d.iat[1, k]
        for i in range(4, d.shape[0]):
            if pd.notna(labels.iat[i]) and pd.notna(d.iat[i, j]):
                rows.append(dict(year=yr, source=str(labels.iat[i]).strip(), graduate_pct=float(d.iat[i, j])))
r = pd.DataFrame(rows)
w = r.pivot_table(index="year", columns="source", values="graduate_pct", aggfunc="first")
w.to_csv(ROOT / "calibration_v2/frictions/bench_opendoors_graduate_funding.csv")
pd.set_option("display.width", 250); print(w.round(1).to_string())
