"""Validate and summarize the administrative tables without reading person-level records."""

import json
import numpy as np
import pandas as pd
from sources import OUT


def main():
    t = pd.read_csv(OUT / "sevis_offer_timing.csv")
    for col in [
        "share_J1_le_A0_7",
        "share_J1_le_A0_14",
        "share_J1_le_A0_30",
        "share_J1_le_A0_60",
        "share_J1_le_A0_90",
    ]:
        assert np.all(t.share_J1_le_A0 <= t[col] + 1e-12)
        assert np.all(t[col] <= 1 - t.share_no_J1 + 1e-12)
    cohorts = t[t.field.eq("ALL") & t.cohort.ne("ALL")]
    assert len(cohorts) == 8 and cohorts.n_spells.sum() == t.iloc[0].n_spells
    cross = pd.read_csv(OUT / "sevis_unitid_crosswalk.csv")
    assert cross.n.sum() == t.iloc[0].n_spells
    b = pd.read_csv(OUT / "sevis_liquidity_buffer.csv")
    b = b.query("cohort=='ALL' and field=='ALL' and capacity=='ALL'").iloc[0]
    assert b.p50 >= 0 and b.p10 <= b.p25 <= b.p50 <= b.p75 <= b.p90
    inst = pd.read_csv(OUT / "ipeds_breakdown.csv")
    assert np.allclose(
        inst.groupby(["universe", "dimension", "year"]).share_pct.sum(), 100
    )
    from wages import quantiles

    wage = pd.read_parquet(OUT / "lca_wage_draws.parquet")
    ms = {
        level: quantiles(g)[2]
        for level, g in wage.query("soc=='15-1252' and new>=1").groupby("level")
    }
    data = dict(
        spell_weighted_school_link_pct=100
        * cross.loc[cross.UNITID.notna(), "n"].sum()
        / cross.n.sum(),
        matched_spells=int(cross.loc[cross.UNITID.notna(), "n"].sum()),
        cohort_authorization_medians_outside_0_60=cohorts.loc[
            ~cohorts.p50_auth.between(0, 60), "cohort"
        ].tolist(),
        conditional_start_cells_checked=len(t),
        software_developer_new_median_monthly=ms,
        software_developer_difference_from_perm_pooled_median={
            k: v - 10500 for k, v in ms.items()
        },
        distinct_certified_lcas=len(wage),
        program_buffer_complete=int(b.n),
    )
    (OUT / "validation.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
