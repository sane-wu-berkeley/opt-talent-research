"""Check cross-table identities and record the exact local research inputs."""

import hashlib


def _file_digest(f, algo):
    """hashlib.file_digest (Python 3.11+) with a fallback for older interpreters."""
    if hasattr(hashlib, "file_digest"):
        return hashlib.file_digest(f, algo)
    h = hashlib.new(algo)
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
    return h


import numpy as np
import pandas as pd
from dol_files import OUT, ROOT


def read(name):
    return pd.read_csv(OUT / (name + ".tsv"), sep="\t")


def record_sources():
    audit = ROOT / "research_audit_2026-10-27/data"
    v1 = audit / "icpsr/248186/V1"
    files = [audit / f"ipeds/{y}/c{y}_a.zip" for y in range(2007, 2015)]
    files += [v1 / f"C{y}_A.dta" for y in range(2004, 2015)]
    files += [
        v1 / "ipeds_cip_panel_ready.dta",
        audit / "icpsr_checks/classification.parquet",
        audit / "benchmark/eligibility.parquet",
        *sorted((audit / "sevis").glob("*.zip")),
    ]
    assert len(files) == 23
    entries = []
    for path in files:
        with path.open("rb") as source:
            entries.append(
                [
                    path.relative_to(ROOT),
                    path.stat().st_size,
                    _file_digest(source, "sha256").hexdigest(),
                ]
            )
    pd.DataFrame(entries, columns=["input", "bytes", "sha256"]).to_csv(
        OUT / "local_sources.tsv", sep="\t", index=False
    )


def main():
    t = read("sevis_within_release")
    linked = read("opt_authorization_ratios")
    for period, g in t.groupby("calendar"):
        pooled = g[g.yr.eq("pooled")].iloc[0]
        annual = g[g.yr.ne("pooled")].set_index("yr")
        comparison = linked[linked.program_end_calendar.eq(period)].set_index(
            "ending_year"
        )
        assert (
            len(annual) == 8
            and annual.awards.eq(
                comparison.loc[annual.index, "nonresident_masters_awards_ay"]
            ).all()
        )
        for c in (
            "with_authorization",
            "scheduled_programs",
            "authorized_person_ids",
            "awards",
            "authorized_with_link_fields",
        ):
            assert annual[c].sum() == pooled[c]
        assert annual.with_authorization.le(annual.scheduled_programs).all()
        assert annual.authorized_with_link_fields.le(annual.with_authorization).all()
        assert annual.authorized_person_ids.le(annual.with_authorization).all()
        assert np.allclose(100 * g.with_authorization / g.awards, g.per_100_awards)
        assert np.allclose(
            100 * g.with_authorization / g.scheduled_programs, g.per_100_scheduled
        )

    est = read("balanced_entry_did").set_index("sample")
    s = read("balanced_entry_support").query("sample=='continuous'")
    b = est.loc["continuous_fields_vs_benchmark"]
    a = est.loc["deposited_benchmark"]
    assert s.cell_years.sum() == 11 * s.cells.sum() == 11 * b.n_cells
    assert s.fields.sum() == b.n_fields == b.treat_units + b.control_units
    intermediate = est.loc["unrestricted_common_fields"]
    d = est.loc["continuous_fields_vs_common_fields"]
    assert np.isclose(b.att - a.att, b.change_vs_comparator)
    assert np.isclose(
        b.change_vs_comparator,
        d.change_vs_comparator + intermediate.change_vs_comparator,
    )
    assert np.isclose(est.loc["unchanged_unambiguous_taxonomy"].att, b.att)
    assert np.isclose(b.ci_high - b.ci_low, 3.92 * b.se_cip)

    w = read("wage_distributions")
    schema = read("wage_schema")
    actual = schema.query("series=='H1B_LCA' and field_present")
    assert (
        set(actual.fy) == {2017, 2018}
        and len(schema.query("series=='H1B_LCA' and fy==2009")) == 2
    )
    assert set(w.fy[w.series.eq("H1B_PWD")]) == {2010, 2011, 2012, 2016}
    assert (w.p25_monthly_2024 <= w.p50_monthly_2024).all() and (
        w.p50_monthly_2024 <= w.p75_monthly_2024
    ).all()
    assert not w.duplicated(["fy", "series", "filings", "occupation", "level"]).any()
    stats = ["cases", "weight_sum"]
    for _, g in w.groupby(["fy", "series", "filings", "occupation"]):
        assert (
            g[g.level.ne("I+II")][stats]
            .sum()
            .eq(g[g.level.eq("I+II")][stats].iloc[0])
            .all()
        )
    wc = read("wage_coverage").set_index(["fy", "series"]).sort_index()
    allw = (
        w.query("level=='I+II' and occupation=='all_occupations' and filings=='all'")
        .set_index(["fy", "series"])
        .sort_index()
    )
    assert (
        wc.usable_I_II.eq(allw.cases).all()
        and wc.weight_sum_I_II.eq(allw.weight_sum).all()
    )
    assert (
        len(
            w.query(
                "filings=='new_positions' and level=='I+II' and occupation=='stem_core'"
            )
        )
        == 2
    )
    dates = read("h1b_cap_calendar").set_index("cap_fy")
    assert list(dates.index) == list(range(2007, 2019))
    assert dates.loc[2009, "last_regular_filing_explicit"] == "2008-04-07"
    assert dates.loc[2014, "regular_notice_date"] == "2013-04-05"
    record_sources()
    print(
        "Verified annual and pooled authorization counts, continuous-cell support, DiD decomposition, wage quantiles and weights, cap calendar, and local source checksums."
    )


if __name__ == "__main__":
    main()
