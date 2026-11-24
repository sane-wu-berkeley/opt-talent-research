"""Separate filed wage offers from prevailing-wage determinations in historical files."""

import sys

import fastexcel
import numpy as np
import pandas as pd
from dol_files import FILES, OUT, RAW, ROOT

sys.path.insert(0, str(ROOT / "scripts/v2"))
from wages import CPI

ANNUAL = {"year": 1, "month": 12, "bi-weekly": 26, "week": 52, "hour": 2080}
SOC = {
    "15-1031": "software",
    "15-1032": "software",
    "15-1132": "software",
    "15-1133": "software",
    "15-1051": "systems",
    "15-1121": "systems",
    "17-2071": "electrical",
    "19-3021": "market_research",
    "13-1161": "market_research",
    "13-2051": "financial_analysts",
    "13-1111": "management_analysts",
    "13-2011": "accountants",
}


# Read just the first row to check headers, including when no wage level exists.
def headers(p):
    from openpyxl import load_workbook

    w = load_workbook(p, read_only=True, data_only=True)
    try:
        return [str(c).strip() for c in next(w.worksheets[0].values) if c is not None]
    finally:
        w.close()


def wage_rows(data, fy, series, version, rows):
    good = data[
        data.level.isin(["I", "II"]) & data.weight.gt(0) & data.monthly.gt(0)
    ].copy()
    good["occ"] = good.soc.str.extract(r"^(\d{2}-\d{4})", expand=False).map(SOC)
    for occ, sub in [
        ("all_occupations", good),
        ("stem_core", good[good.occ.isin(["software", "systems", "electrical"])]),
        (
            "comparison_core",
            good[
                good.occ.isin(
                    [
                        "market_research",
                        "financial_analysts",
                        "management_analysts",
                        "accountants",
                    ]
                )
            ],
        ),
        *good.dropna(subset=["occ"]).groupby("occ"),
    ]:
        if sub.empty:
            continue
        for level, g in [("I+II", sub), *sub.groupby("level")]:
            g = g.sort_values("monthly")
            wt = g.weight.cumsum().to_numpy()
            q = g.monthly.to_numpy()[
                np.searchsorted(wt, wt[-1] * np.array([0.25, 0.5, 0.75]))
            ]
            for value, fraction in zip(q, (0.25, 0.5, 0.75)):
                assert (
                    g.loc[g.monthly.lt(value), "weight"].sum()
                    < fraction * wt[-1]
                    <= g.loc[g.monthly.le(value), "weight"].sum()
                )
            rows.append(
                [
                    series,
                    fy,
                    version,
                    occ,
                    level,
                    len(g),
                    int(wt[-1]),
                    *q,
                    q[1] * CPI[fy] / CPI[2024],
                ]
            )


def main():
    rows = []
    inventory = []
    coverage = []
    for year, files in FILES.items():
        for filename in files:
            if not filename.endswith(".xlsx"):
                continue
            p = RAW / filename
            cols = headers(p)
            pwd = filename.startswith("PW_")
            series = "H1B_PWD" if pwd else "H1B_LCA"
            key = "PWD_WAGE_LEVEL" if pwd else "PW_WAGE_LEVEL"
            inventory.append(
                [year, filename, series, key, key in cols, " | ".join(cols)]
            )
            if key not in cols:
                continue
            if pwd:
                names = {
                    "case": "CASE_NUMBER",
                    "status": "STATUS" if "STATUS" in cols else "CASE_STATUS",
                    "visa": "VISA_CLASS"
                    if "VISA_CLASS" in cols
                    else "APPLICATION_TYPE",
                    "soc": "PWD_SOC_CODE",
                    "rate": "PWD_WAGE_RATE",
                    "unit": "PWD_UNIT_OF_PAY"
                    if "PWD_UNIT_OF_PAY" in cols
                    else "PW_UNIT_OF_PAY",
                    "level": key,
                }
            else:
                names = {
                    "case": "CASE_NUMBER",
                    "status": "CASE_STATUS",
                    "visa": "VISA_CLASS",
                    "soc": "SOC_CODE",
                    "rate": "WAGE_RATE_OF_PAY_FROM",
                    "unit": "WAGE_UNIT_OF_PAY",
                    "level": key,
                    "weight": "TOTAL_WORKERS",
                    "full": "FULL_TIME_POSITION",
                    "new": "NEW_EMPLOYMENT",
                }
            d = (
                fastexcel.read_excel(str(p))
                .load_sheet(0, use_columns=list(names.values()))
                .to_pandas()
                .rename(columns={v: k for k, v in names.items()})
            )
            d = d[d.visa.str.upper().eq("H-1B")].copy()
            if pwd:
                d = d[d.status.str.upper().eq("DETERMINATION ISSUED")].copy()
                d["weight"] = 1.0
            else:
                status = d.status.str.upper().str.replace(r"\s*-\s*", "-", regex=True)
                d = d[
                    status.isin(["CERTIFIED", "CERTIFIED-WITHDRAWN"]) & d.full.eq("Y")
                ].copy()
            assert d["case"].notna().all() and d["case"].is_unique, (
                filename,
                d["case"].duplicated().sum(),
            )
            d["level"] = (
                d.level.str.upper().str.replace("LEVEL ", "", regex=False).str.strip()
            )
            d["weight"] = pd.to_numeric(d.weight, errors="coerce")
            d["monthly"] = (
                pd.to_numeric(d.rate, errors="coerce")
                * d.unit.str.lower().map(ANNUAL)
                * CPI[2024]
                / CPI[year]
                / 12
            )
            active = d.level.isin(["I", "II"])
            valid = active & d.weight.gt(0) & d.monthly.gt(0)
            invalid_new = None
            wage_rows(d, year, series, "all", rows)
            if not pwd:
                new = pd.to_numeric(d.new, errors="coerce")
                wage_rows(d[new.ge(1)], year, series, "any_new_employment", rows)
                # Use only explicitly requested new positions for the entry-hiring series.
                consistent = new.between(0, d.weight)
                invalid_new = int((valid & ~consistent).sum())
                wage_rows(
                    d.assign(weight=new.where(consistent)),
                    year,
                    series,
                    "new_positions",
                    rows,
                )
            coverage.append(
                [
                    year,
                    series,
                    len(d),
                    int(active.sum()),
                    int(valid.sum()),
                    int(d.level.isin(["I", "II", "III", "IV"]).sum()),
                    int(d.loc[valid, "weight"].sum()),
                    invalid_new,
                ]
            )
    pd.DataFrame(
        rows,
        columns=[
            "series",
            "fy",
            "filings",
            "occupation",
            "level",
            "cases",
            "weight_sum",
            "p25_monthly_2024",
            "p50_monthly_2024",
            "p75_monthly_2024",
            "p50_monthly_nominal",
        ],
    ).to_csv(OUT / "wage_distributions.tsv", sep="\t", index=False, float_format="%.6f")
    pd.DataFrame(
        coverage,
        columns=[
            "fy",
            "series",
            "eligible_before_level",
            "level_I_II",
            "usable_I_II",
            "reported_any_level",
            "weight_sum_I_II",
            "unusable_new_count_among_usable_I_II",
        ],
    ).to_csv(OUT / "wage_coverage.tsv", sep="\t", index=False, na_rep="NA")
    pd.DataFrame(
        inventory,
        columns=[
            "fy",
            "filename",
            "series",
            "level_field",
            "field_present",
            "workbook_columns",
        ],
    ).to_csv(OUT / "wage_schema.tsv", sep="\t", index=False)


if __name__ == "__main__":
    main()
