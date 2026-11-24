"""Quarterly H-1B certified LCA positions at wage levels I and II; weights are positions."""

import re
import fastexcel
import pandas as pd
import numpy as np
import pymupdf
from sources import RAW, OUT

CPI = {
    2010: 218.056,
    2011: 224.939,
    2012: 229.594,
    2013: 232.957,
    2014: 236.736,
    2015: 237.017,
    2016: 240.007,
    2017: 245.120,
    2018: 251.107,
    2019: 255.657,
    2020: 258.811,
    2021: 270.970,
    2022: 292.655,
    2023: 304.702,
    2024: 313.689,
    2025: 321.943,
}
SOC = [
    "15-1252",
    "15-1211",
    "15-2051",
    "17-2071",
    "13-1161",
    "13-2051",
    "13-1111",
    "13-2011",
]


def quantiles(g):
    y = g.sort_values("monthly_wage_2024")
    cum = y.weight.cumsum().to_numpy()
    return y.monthly_wage_2024.to_numpy()[
        np.searchsorted(cum, cum[-1] * np.array([0.1, 0.25, 0.5, 0.75, 0.9]))
    ]


def main():
    parts = []
    files = [
        RAW / f"LCA_Disclosure_Data_FY{y}_Q{q}.xlsx"
        for y in range(2023, 2026)
        for q in range(1, 5)
    ]
    for f in files:
        yr = int(re.search(r"FY(\d{4})", f.name)[1])
        layout = " ".join(
            p.get_text() for p in pymupdf.open(RAW / f"LCA_Record_Layout_FY{yr}_Q4.pdf")
        )
        assert "WAGE_RATE_OF_PAY_FROM" in layout
        cols = "CASE_NUMBER CASE_STATUS VISA_CLASS FULL_TIME_POSITION PW_WAGE_LEVEL SOC_CODE WAGE_RATE_OF_PAY_FROM WAGE_UNIT_OF_PAY TOTAL_WORKER_POSITIONS NEW_EMPLOYMENT WORKSITE_STATE".split()
        d = fastexcel.read_excel(str(f)).load_sheet(0, use_columns=cols).to_pandas()
        d["SOC_CODE"] = d.SOC_CODE.str.extract(
            r"^(\d{2}-\d{4})(?:\.\d{2})?$", expand=False
        )
        d = d[
            d.CASE_STATUS.str.lower().isin(
                ["certified", "certified - withdrawn", "certified-withdrawn"]
            )
            & d.VISA_CLASS.eq("H-1B")
            & d.FULL_TIME_POSITION.eq("Y")
            & d.PW_WAGE_LEVEL.isin(["I", "II"])
            & d.SOC_CODE.isin(SOC)
        ].copy()
        unit = d.WAGE_UNIT_OF_PAY.str.lower().map(
            {"year": 1, "month": 12, "bi-weekly": 26, "week": 52, "hour": 2080}
        )
        d["monthly_wage_2024"] = (
            pd.to_numeric(d.WAGE_RATE_OF_PAY_FROM) * unit / 12 * CPI[2024] / CPI[yr]
        )
        d["fy"] = yr
        parts.append(d)
        print(f.name, len(d), flush=True)
    d = pd.concat(parts).rename(
        columns={
            "SOC_CODE": "soc",
            "PW_WAGE_LEVEL": "level",
            "TOTAL_WORKER_POSITIONS": "weight",
            "WORKSITE_STATE": "state",
            "NEW_EMPLOYMENT": "new",
        }
    )
    d = d.drop_duplicates("CASE_NUMBER", keep="last").dropna(
        subset=["monthly_wage_2024", "weight"]
    )
    d = d[d.weight.gt(0) & d.monthly_wage_2024.gt(0)][
        ["soc", "level", "fy", "state", "new", "weight", "monthly_wage_2024"]
    ]
    d.to_parquet(OUT / "lca_wage_draws.parquet", index=False)
    rows = []
    for version, z in [("all", d), ("new", d[d.new.ge(1)])]:
        for k, g in z.groupby(["soc", "level", "fy"]):
            rows.append([*k, version, len(g), g.weight.sum(), *quantiles(g)])
    pd.DataFrame(
        rows,
        columns="soc level fy version n_cases n_positions p10 p25 p50 p75 p90".split(),
    ).to_csv(OUT / "lca_entry_wages.csv", index=False)


if __name__ == "__main__":
    main()
