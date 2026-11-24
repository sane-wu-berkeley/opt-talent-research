"""Update only registry entries supported by the aggregate extracts."""

import json
import re

import numpy as np
import pandas as pd

from institutions import main as institution_shares
from sources import OUT, ROOT
from wages import SOC, quantiles


def read(name):
    return pd.read_csv(OUT / (name + ".csv"))


def update():
    values = {}
    timing = (
        read("sevis_offer_timing").query("cohort == 'ALL' and field == 'ALL'").iloc[0]
    )
    for key, col, factor, digits in [
        ("spells", "n_spells", 1, 0),
        ("offer-low", "share_J1_le_A0", 100, 4),
        ("offer-high", "share_J1_le_A0_30", 100, 4),
        ("no-employer", "share_no_J1", 100, 4),
        ("gap-auth", "p50_auth", 1, 0),
        ("gap-emp", "p50_emp", 1, 0),
        ("equal-dates", "n_equal_dates", 1, 0),
    ]:
        values["sevis/" + key] = (timing[col] * factor, digits)
    surv = (
        read("sevis_offer_survival")
        .query("cohort == 'ALL' and field == 'ALL' and origin == 'end_date'")
        .set_index("months")
        .survival
    )
    for month, name in [(1, "one"), (2, "two"), (5, "five")]:
        values["sevis/piw-" + name] = (100 * (1 - surv[month] / surv[0]), 2)
    buffer = (
        read("sevis_liquidity_buffer")
        .query("cohort == 'ALL' and field == 'ALL' and capacity == 'ALL'")
        .iloc[0]
    )
    for col in ["p25", "p50", "p75"]:
        values["sevis/buffer-" + col] = (buffer[col] / 1000, 2)
    values["sevis/buffer-ge-fee"] = (buffer.share_buffer_ge_65 * 100, 2)
    # Task 11 inputs: I-20 detail, STEM extension use, winsorized mean STEM wage
    values["sevis/pf-zero"] = (100 * buffer.share_PF_zero, 0)
    values["sevis/other-p50"] = (buffer.median_otherfund / 1000, 1)
    values["sevis/tuition-p50"] = (buffer.median_tuition / 1000, 1)
    stem_t = read("sevis_offer_timing").query(
        "cohort == 'ALL' and field in ['cs', 'data', 'ee', 'other_stem']"
    )
    values["sevis/rx-stem"] = (
        100 * np.average(stem_t.share_stem_next, weights=stem_t.n_spells),
        1,
    )
    cpt = read("sevis_cpt_trend").sort_values("fy").iloc[-1]
    values["sevis/cpt-schools"] = (cpt.flag_identified, 0)
    values["sevis/cpt-students"] = (100 * cpt.students_at_flag / cpt.n, 2)
    values["sevis/cpt-any"] = (100 * cpt.any_cpt / cpt.n, 2)
    cos = read("sevis_h1b_cos").query("cohort == 'ALL'").set_index("stem_next")
    for label, key in [("False", "twelve"), ("True", "stem")]:
        values["sevis/cos-" + key] = (100 * cos.at[label, "share_request"], 2)
    draws = pd.read_parquet(OUT / "lca_wage_draws.parquet").query("new >= 1")
    for group, codes in [("stem", SOC[:4]), ("nonstem", SOC[4:])]:
        qs = quantiles(draws[draws.soc.isin(codes)]) / 1000
        for i, col in [(1, "p25"), (2, "p50"), (3, "p75")]:
            if group == "stem" or col == "p50":
                values[f"lca/{group}-{col}"] = (qs[i], 2)
    stem = draws[draws.soc.isin(SOC[:4])].sort_values("monthly_wage_2024")
    cum = stem.weight.cumsum().to_numpy() / stem.weight.sum()
    cap = stem.monthly_wage_2024.to_numpy()[np.searchsorted(cum, 0.995)]
    # A few filings report wages in the wrong unit (up to $32M a month); winsorize at p99.5.
    values["lca/stem-mean"] = (
        np.average(stem.monthly_wage_2024.clip(upper=cap), weights=stem.weight) / 1000,
        2,
    )
    fe = read("ipeds_tuition_elasticity").set_index("spec")
    for key, spec in [
        ("fe", "enrollment_FE"),
        ("es", "event_zero_per_1k"),
        ("iv", "public_IV"),
    ]:
        values["ipeds/eta-" + key] = (100 * fe.at[spec, "eta_per_1k"], 2)
    values["ipeds/first-F"] = (fe.at["public_IV", "first_stage_F"], 5)
    usc = read("uscis_processing")
    values["uscis/historical-p50"] = (
        usc.query("fy_or_date == 'FY2024 through August'").p50_months.item(),
        1,
    )
    values["uscis/p80"] = (usc.query("office == 'SCOPS'").p80_months.item(), 1)
    for cat, key in [("C03B", "opt"), ("C03C", "stem")]:
        row = usc[(usc.fy_or_date == "FY2025") & (usc.category == cat)].iloc[0]
        values["uscis/approve-" + key] = (100 * row.approval_rate, 2)
    values["tax/avg"] = (
        json.loads((OUT / "tax_summary.json").read_text())["percent"],
        2,
    )
    for key, val in institution_shares().items():
        values[key] = (val, 2)
    breakdown = read("ipeds_breakdown").query("universe == 'national'")
    for row in breakdown.itertuples():
        group = "undefined" if row.group == "undefined_zero_awards" else row.group
        values[f"inst/{group}-{row.year % 100}"] = (row.share_pct, 1)
    target = ROOT / "paper/v2_numbers.tex"
    lines = target.read_text()
    for key, (value, digits) in values.items():
        if not np.isfinite(value):
            raise ValueError(key)
        entry = rf"\setv{{{key}}}{{{value:.12f}}}{{{digits}}}"
        pattern = rf"^\\setvp?\{{{re.escape(key)}\}}\{{[^}}]*\}}\{{\d+\}}"
        lines, count = re.subn(pattern, lambda _: entry, lines, flags=re.M)
        if count > 1:
            raise ValueError(f"duplicate key {key}")
        if not count:
            lines += "\n" + entry + "\n"
    date = pd.Timestamp(usc.query("office=='SCOPS'").retrieved.item()).strftime(
        "%b %d, %Y"
    )
    lines = re.sub(
        r"^\\setvtp?\{uscis/retrieved\}\{[^}]*\}",
        lambda _: rf"\setvt{{uscis/retrieved}}{{{date}}}",
        lines,
        flags=re.M,
    )
    target.write_text(lines)


if __name__ == "__main__":
    update()
