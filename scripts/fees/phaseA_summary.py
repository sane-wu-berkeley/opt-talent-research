"""Phase A4: rate each fee-shock design and convert point estimates into implied elasticities.
Reads au_results.csv; writes phaseA_summary.csv and au_national.csv (descriptive monthly series)."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "calibration_v2/fees"
r = pd.read_csv(OUT / "au_results.csv")
fx = pd.read_csv(ROOT / "calibration_v2/frictions/raw/imf_exchangerates_eom.csv")
aud = fx[(fx.Currency == "AUD") & (fx.Date.isin(["2026-02-28", "2026-03-31"]))].drop_duplicates("Date").Rate.mean()  # AUD per USD
dF_aud = 2300.0; dF_usd = dF_aud / aud
wage_m = 80500 / 12          # QILT GOS-L 2025: international graduates' median full-time salary three years out (AUD)
def g(design, spec, term):
    x = r[(r.design == design) & (r.spec == spec) & (r.term == term)]
    return x.iloc[0] if len(x) else None
rows = []
def add(name, rating, est_row, why, dF=dF_aud, base=2300.0):
    if est_row is not None:
        b, se = est_row.est, est_row.se
        lo, hi = b - 1.96 * se, b + 1.96 * se
        rows.append(dict(design=name, rating=rating, estimate=b, se=se, n=est_row.n, units=est_row.get("cits", np.nan),
                         elasticity_wrt_fee=b / np.log((base + dF) / base), semi_per_USD1000=b / (dF / aud / 1000),
                         semi_per_month_wage=b / (dF / wage_m), ci95=f"[{lo:.3f}, {hi:.3f}]", why=why))
    else:
        rows.append(dict(design=name, rating=rating, why=why))
add("AU 485 doubling: non-exempt vs Pacific/Timor-Leste (PPML, 2024-09..2026-09)", "fails",
    g("485 exempt DiD", "main 2024-09..2026-09 | non-exempt vs Pacific/TL", "post_x"),
    "excl. Fiji -0.40 (0.08); same-size effects at placebo breaks Mar-2025 (-0.26, 0.26) and Mar-2024 (-0.29, 0.15); quarterly pre-period coefficients -1.08 (0.20) and -0.75 (0.20); comparison group ~30-60 lodgements a month")
add("AU 485 doubling: dose = log GDP per capita (non-exempt)", "fails",
    g("485 GDPpc dose", "main 2024-09..2026-09 | dose: log GDPpc (non-exempt)", "post_lgdp"),
    "liquidity predicts > 0; estimate ~0 and pre-period dose x month coefficients jointly non-zero (chi2 168, df 11); placebo break Mar-2025 -0.17 (0.03)")
add("AU 485 doubling: dose = fee increase / GDP per capita", "fails",
    g("485 burden dose", "main 2024-09..2026-09 | dose: burden (non-exempt)", "post_burden"),
    "liquidity predicts < 0; estimate > 0 and placebo break Mar-2025 +0.42 (0.11)")
add("AU onshore 500 substitution after 485 doubling", "fails (no substitution detected)",
    g("500 onshore substitution", "main | onshore 500: non-exempt vs Pacific/TL", "post_x"),
    "sign opposite to substitution; placebo Mar-2025 -0.49 (0.26); national onshore 500 lodgements fell Apr-Sep 2026 YoY")
add("AU 500 July-2026 tier: non-ASEAN (2,500) vs ASEAN (2,050), offshore award sector", "fails (suggestive at most)",
    g("500 ASEAN tier", "main Jul-2026 tiering | offshore award-sector 500: non-ASEAN vs ASEAN", "post_nonasean"),
    "differential decline starts Mar-2026, four months before the tier (event-study Mar -0.30, 0.13); placebo Jul-2025 +0.58 (0.29)", dF=450.0, base=2050.0)
add("AU 500 July-2026 tier: triple difference award vs ELICOS/non-award", "fails (sector relabelling)",
    g("500 ASEAN tier", "main Jul-2026 tiering | triple diff (award vs ELICOS/non-award)", "ddd"),
    "passes Jul-2025/Jul-2024 placebos (-0.06, +0.16) but -63% for a 22% fee gap; non-ASEAN ELICOS lodgements rose 10-32% YoY as award fell -> cheaper-tier relabelling", dF=450.0, base=2050.0)
add("AU 485 national interrupted series", "fails (descriptive only)", None,
    "Mar-2026 record 20,591 (+38% YoY) right after the doubling (student visas expiring mid-March force lodgement); Apr-Sep 2026 YoY 0.79-1.00 vs 0.80-1.87 in Oct-25..Feb-26; base distorted by Jul-2024 reforms and student-visa caps")
add("UK Graduate route IHS (Feb-2024)", "fails", None, "quarterly in-country data only; anticipated since Jul-2023; bundled with Jan-2024 dependants ban, MAC review (Mar-May 2024), Apr-2024 salary threshold")
add("US $100k H-1B payment (Sep-2025..Jun-2026)", "fails", None, "one post-period registration count (211,600 vs 343,981); bundled with wage-weighted selection (effective 27-Feb-2026); no public split by beneficiary location")
add("US OPT I-765 fee $410->$470/$520 (Apr-2024)", "fails", None, "category-level receipts annual until FY2025; no quarterly series around the change")
s = pd.DataFrame(rows); s["aud_per_usd_mar2026"] = aud; s["wage_month_aud"] = wage_m
s.to_csv(OUT / "phaseA_summary.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
print(s[["design", "rating", "estimate", "se", "ci95", "elasticity_wrt_fee", "semi_per_USD1000", "semi_per_month_wage"]].round(3).to_string(index=False))
d = pd.read_parquet(OUT / "au_panel.parquet")
n = d.groupby("ym")[["l485", "l485_2nd", "g485", "l500_on", "l500_off"]].sum()
n["l485_yoy"] = n.l485 / n.l485.shift(12)
n.loc[202301:].to_csv(OUT / "au_national.csv")
print("AUD per USD (Feb/Mar 2026 avg):", round(aud, 4), "| fee increase USD", round(dF_usd), "| months of wages", round(dF_aud / wage_m, 2))
