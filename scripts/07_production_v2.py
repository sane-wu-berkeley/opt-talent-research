"""Evaluate the specified identification conditions before any production fit."""

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "calibration_v2"


def main():
    reg = pd.read_csv(OUT / "ipeds_tuition_elasticity.csv").set_index("spec")
    timing = (
        pd.read_csv(OUT / "sevis_offer_timing.csv")
        .query("cohort=='ALL' and field=='ALL'")
        .iloc[0]
    )
    cash = (
        pd.read_csv(OUT / "sevis_liquidity_buffer.csv")
        .query("cohort=='ALL' and field=='ALL' and capacity=='ALL'")
        .iloc[0]
    )
    times = pd.read_csv(OUT / "uscis_processing.csv").query("office=='SCOPS'").iloc[0]
    fe = reg.at["enrollment_FE", "eta_per_1k"]
    iv = reg.at["public_IV", "eta_per_1k"]
    markup = -1 / fe if fe < 0 else None
    if markup is not None:
        # Negative demand slope implies s=-(1-Lambda)/eta. Compare an annual
        # price coefficient with two-year accounts as an explicitly descriptive check.
        rows = []
        for share in [0.1, 0.3, 0.5]:
            for q, net, sticker in [
                (1, 9.53, 13.84),
                (2, 5.14, 13.84),
                (3, 6.58, 13.45),
                (4, -1.94, 10.72),
            ]:
                rows.append(
                    dict(
                        source="descriptive enrollment FE",
                        share_assumption=share,
                        capacity=q,
                        implied_scale_k=(1 - share) * markup,
                        implied_markup_k=markup,
                        two_year_net_k=net,
                        two_year_sticker_k=sticker,
                        ratio_net=markup / net,
                        ratio_sticker=markup / sticker,
                    )
                )
        pd.DataFrame(rows).to_csv(OUT / "ipeds_scale_diagnostics.csv", index=False)
    ol, oh = timing.share_J1_le_A0, timing.share_J1_le_A0_30
    anchors = dict(
        zip(
            "ABC",
            [
                [o, frac * cash.p50 / 1000]
                for o, frac in [(oh, 0.75), ((oh + ol) / 2, 0.5), (ol, 0.25)]
            ],
        )
    )
    reasons = []
    if not (fe < 0 and iv < 0):
        reasons.append(
            "Validation 6 requires negative coefficients in both the enrollment FE and public IV regressions."
        )
    if not all(0.05 <= p <= 0.95 and 2 <= m <= 100 for p, m in anchors.values()):
        reasons.append(
            "Administrative proxy coordinates lie outside the prespecified simulation grid."
        )
    if pd.isna(times.p50_months):
        reasons.append(
            "The current F-1 service-center p80 has no matched p50 in the public display."
        )
    reasons.append(
        "Employer work-start dates do not establish when an offer existed at the earlier recommendation date."
    )
    status = dict(
        status="unidentified",
        reasons=reasons,
        eta_fe=fe,
        eta_iv=iv,
        first_stage_F=reg.at["public_IV", "first_stage_F"],
        proxy_anchors=anchors,
        simulation_executed=False,
    )
    (OUT / "production_status.json").write_text(json.dumps(status, indent=2) + "\n")
    print("\n".join(reasons))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
