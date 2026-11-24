"""Task 9. Hold institution types and each program's initial nonresident share fixed."""

import sys
import pandas as pd, numpy as np
from sources import OUT, AUD

sys.path.insert(0, str(AUD.parent / "scripts"))
from calibration_inputs import finance_inputs


def main():
    q = finance_inputs().quartile
    g = pd.read_parquet(AUD / "data/benchmark/ma_cells.parquet")
    g = g[g.year.between(2014, 2019) & g.cohort.eq(2008)].copy()
    g["UNITID"] = g.school.astype(str)
    initial = (
        g.sort_values("year")
        .drop_duplicates(["UNITID", "field"])[
            ["UNITID", "field", "year", "nr", "other"]
        ]
        .copy()
    )
    initial["high"] = np.where(
        initial.nr + initial.other > 0,
        (initial.nr >= 0.75 * (initial.nr + initial.other)).astype(float),
        np.nan,
    )
    g = g.merge(
        initial[["UNITID", "field", "year", "high"]].rename(columns={"year": "first"}),
        on=["UNITID", "field"],
        validate="m:1",
    )
    h = pd.read_parquet(OUT / "ipeds_tuition_panel.parquet")
    h = (
        h[h.year.between(2014, 2019)]
        .sort_values("year")
        .drop_duplicates("UNITID")
        .copy()
    )
    h["code"] = pd.to_numeric(
        h[["C18BASIC", "C15BASIC", "CCBASIC"]].bfill(axis=1).iloc[:, 0], errors="coerce"
    )
    h["carnegie"] = np.select(
        [h.code.between(15, 17), h.code.between(18, 20)],
        ["doc", "masters"],
        default="other",
    )
    h["control"] = h.CONTROL.map({"1": "public", "2": "nonprofit", "3": "forprofit"})
    g = g[g.year.isin([2014, 2019])].merge(
        h[["UNITID", "control", "carnegie"]], on="UNITID", how="left", validate="m:1"
    )
    g["composition"] = g.high.map({1: "hinr", 0: "lonr"}).fillna(
        "undefined_zero_awards"
    )
    g["unclassified"] = ~g.UNITID.isin(q.index)
    assert g.groupby("year").nr.sum().tolist() == [38271, 59531]
    rows = []
    for label, z in [("national", g), ("unclassified", g[g.unclassified])]:
        for dim in ["control", "carnegie", "composition"]:
            t = (
                z.groupby(["year", dim], dropna=False)
                .nr.sum()
                .rename("nr_awards")
                .reset_index()
                .rename(columns={dim: "group"})
            )
            t["share_pct"] = (
                100 * t.nr_awards / t.groupby("year").nr_awards.transform("sum")
            )
            assert np.allclose(t.groupby("year").share_pct.sum(), 100)
            t["dimension"] = dim
            t["universe"] = label
            rows.append(t)
    pd.concat(rows).to_csv(OUT / "ipeds_breakdown.csv", index=False)
    u = g[g.unclassified & g.year.eq(2019)]
    return {
        "inst/unc-newcell": 100 * u.loc[u["first"] > 2014, "nr"].sum() / u.nr.sum(),
        "inst/unc-forprofit": 100
        * u.loc[u.control.eq("forprofit"), "nr"].sum()
        / u.nr.sum(),
    }


if __name__ == "__main__":
    print(main())
