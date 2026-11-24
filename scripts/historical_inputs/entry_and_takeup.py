"""Historical OPT authorization/award ratios and balanced-program entry contrasts."""

import sys

import duckdb
import numpy as np
import pandas as pd
from dol_files import OUT, ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from ipeds_io import load

DATA = ROOT / "research_audit_2026-10-27/data"
V1 = DATA / "icpsr/248186/V1"
YEARS = list(range(2004, 2015))
COHORTS = (2008, 2011, 2012)


def save(df, name):
    df.to_csv(
        OUT / (name + ".tsv"), sep="\t", index=False, float_format="%.10g", na_rep="NA"
    )


def awards():
    pieces = []
    for y in YEARS:
        nr = "CRACE17" if y < 2008 else "CNRALT"
        total = "CRACE24" if y < 2008 else "CTOTALT"
        cols = ["UNITID", "CIPCODE", "MAJORNUM", "AWLEVEL", nr, total]
        df = pd.read_stata(V1 / f"C{y}_A.dta", columns=cols, convert_categoricals=False)
        df = df[df.AWLEVEL.eq(7) & df.CIPCODE.str.fullmatch(r"\d{2}\.\d{4}")].copy()
        df = df.rename(
            columns={
                nr: "nr",
                total: "total",
                "CIPCODE": "cip",
                "UNITID": "school",
                "MAJORNUM": "major",
            }
        )
        df["year"] = y
        assert not df.duplicated(["school", "cip", "major"]).any()
        assert df[["nr", "total"]].notna().all().all()
        pieces.append(df[["school", "cip", "year", "major", "nr", "total"]])
    return pd.concat(pieces, ignore_index=True)


def takeup():
    # Degree totals, first major, all fields, current NCES releases. Reconcile
    # detailed counts to the independent 99 school-level total in every year.
    counts = {}
    for y in range(2007, 2015):
        nr = "CNRALT" if y >= 2008 else "CRACE17"
        d = load(y, f"c{y}_a", {"UNITID", "AWLEVEL", "MAJORNUM", "CIPCODE", nr})
        d = d[pd.to_numeric(d.AWLEVEL).eq(7) & pd.to_numeric(d.MAJORNUM).eq(1)].copy()
        d[nr] = pd.to_numeric(d[nr], errors="raise")
        assert d[nr].notna().all()
        k = d.CIPCODE.str.strip()
        by = d[k.str.fullmatch(r"\d{2}\.\d{4}")].groupby("UNITID")[nr].sum()
        totals = d[k.eq("99")].set_index("UNITID")[nr]
        pd.testing.assert_series_equal(
            by.sort_index(), totals.sort_index(), check_dtype=False
        )
        assert len(by) > 500 and by.sum() > 0
        counts[y] = int(by.sum())
    db = duckdb.connect(str(ROOT / "calibration_v2/work/sevis.duckdb"), read_only=True)
    # Remove the start date from the unique spell key to count a master's program
    # once even when it generated multiple initial post-completion authorizations.
    prog = "row(birth,entry_date,school,cip,begin_date,end_date)"
    rows = []
    # A within-release comparison avoids linking anonymous IDs across years.
    # A scheduled end defines this alternative population, not an awarded degree.
    summaries = []
    for label, offset in [("federal_fy", 3), ("ipeds_july_june", 6)]:
        within = db.sql(f"""with programs as (
            select fy, pid, school, begin_date, end_date, year(end_date+interval {offset} months) as yr,
                   bool_or(kind='opt' and opt='post-completion' and a0 is not null) as authorized,
                   bool_or(kind='opt' and opt='post-completion' and a0 is not null and birth is not null
                       and entry_date is not null and school is not null and cip is not null
                       and begin_date is not null) as authorized_with_link_fields
            from raw where fy between 2006 and 2014 and year(end_date+interval 3 months)=fy
              and yr between 2007 and 2014 and pid is not null
            group by all)
            select yr, count(*) as scheduled_programs, count_if(authorized) as with_authorization,
                count(distinct (fy,pid)) as scheduled_person_ids,
                count(distinct (fy,pid)) filter(where authorized) as authorized_person_ids,
                count_if(authorized_with_link_fields) as authorized_with_link_fields
            from programs group by yr order by yr""").df()
        within["awards"] = within.yr.map(counts)
        within["yr"] = within.yr.astype(str)
        within.loc[len(within)] = ["pooled", *within.iloc[:, 1:].sum()]
        within["per_100_scheduled"] = (
            100 * within.with_authorization / within.scheduled_programs
        )
        within["per_100_awards"] = 100 * within.with_authorization / within.awards
        within["calendar"] = label
        summaries.append(within)
    within = pd.concat(summaries, ignore_index=True)
    save(within, "sevis_within_release")
    screens = db.sql(f"""select year(end_date+interval 3 months) yr,
        count(distinct {prog}) as all_program_signatures,
        count(distinct {prog}) filter(where a0-end_date between -90 and 150) as timing_screened,
        count(distinct {prog}) filter(where a0-end_date between -90 and 150 and
            (j1 is null or j1-a0 between -365 and 365)) as timing_and_employer_screened
        from dedup where end_date between '2006-10-01' and '2014-09-30'
        group by yr order by yr""").df()
    screens["awards"] = screens.yr.map(counts)
    screens["yr"] = screens.yr.astype(str)
    screens.loc[len(screens)] = ["pooled", *screens.iloc[:, 1:].sum()]
    screens["unscreened_per_100_awards"] = (
        100 * screens.all_program_signatures / screens.awards
    )
    assert screens.timing_screened.equals(screens.timing_and_employer_screened)
    save(screens, "opt_linkage_sensitivity")
    for label, offset in [("federal_fy", 3), ("ipeds_july_june", 6)]:
        s = db.sql(f"""select year(end_date+interval {offset} months) as yr,
            count(*) n_spells,count(distinct {prog}) authorized_programs
            from dedup where a0-end_date between -90 and 150 and
            (j1 is null or j1-a0 between -365 and 365)
            group by yr order by yr""").df()
        s = s[s.yr.between(2007, 2014)].set_index("yr")
        for y, award_total in counts.items():
            rows.append(
                [
                    label,
                    y,
                    int(s.at[y, "n_spells"]),
                    int(s.at[y, "authorized_programs"]),
                    award_total,
                ]
            )
    out = pd.DataFrame(
        rows,
        columns=[
            "program_end_calendar",
            "ending_year",
            "authorization_spells",
            "authorized_programs",
            "nonresident_masters_awards_ay",
        ],
    )
    pooled = (
        out.groupby("program_end_calendar", as_index=False)[list(out.columns[2:])]
        .sum()
        .assign(ending_year="pooled")
    )
    out = pd.concat([out, pooled], ignore_index=True)
    out["programs_per_100_awards"] = (
        100 * out.authorized_programs / out.nonresident_masters_awards_ay
    )
    save(out, "opt_authorization_ratios")
    check = pd.read_csv(ROOT / "calibration_v2/sevis_offer_timing.csv").query(
        "field=='ALL' and cohort!='ALL'"
    )
    assert np.array_equal(
        out.iloc[:8].authorization_spells, check.sort_values("cohort").n_spells
    )


def estimator(panel):
    idx = panel.index
    codes = idx.get_level_values("cip")
    cohorts = idx.get_level_values("cohort").to_numpy()
    controls = (cohorts == 0) | (cohorts > 2014)
    acc = np.zeros(len(idx))
    terms = []
    summaries = []
    for cohort in COHORTS:
        tr = cohorts == cohort
        assert tr.any() and controls.any()
        local = []
        for y in range(cohort, min(cohort + 6, 2014) + 1):
            delta = (panel[y] - panel[cohort - 1]).to_numpy(dtype=float)
            mt, mc = delta[tr].mean(), delta[controls].mean()
            influence = np.zeros(len(idx))
            influence[tr] = (delta[tr] - mt) / tr.sum()
            influence[controls] = -(delta[controls] - mc) / controls.sum()
            terms.append((tr, mt - mc, influence))
            local.append(mt - mc)
        summaries.append([cohort, tr.sum(), np.mean(local)])
    n = sum(t.sum() for t, b, v in terms)
    b = sum(t.sum() * v for t, v, inf in terms) / n
    for t, v, inf in terms:
        acc += (t.sum() * inf + t * (v - b)) / n
    score = pd.Series(acc, index=codes).groupby(level=0).sum()
    return b, score, summaries


def run_did(df):
    cls = pd.read_parquet(DATA / "icpsr_checks/classification.parquet")[
        ["cip", "cohort"]
    ]
    verified = pd.read_stata(
        V1 / "ipeds_cip_panel_ready.dta",
        columns=["year", "CIPCODE", "AWLEVEL", "asin_nra_t", "nra_t"],
        convert_categoricals=False,
    )
    obs = (
        verified[verified.year.isin(YEARS) & verified.AWLEVEL.eq(7)]
        .rename(columns={"CIPCODE": "cip"})
        .merge(cls, on="cip", validate="m:1")
    )
    obs["year"] = obs.year.astype(int)
    dep = (
        obs.pivot(index=["cip", "cohort"], columns="year", values="asin_nra_t")
        .reindex(columns=YEARS)
        .dropna()
    )
    a = df.merge(cls, on="cip", validate="m:1")
    cells = a.groupby(["cip", "cohort", "school", "year"], as_index=False)[
        ["nr", "total"]
    ].sum()
    rec = cells.groupby(["cip", "year"]).nr.sum().sort_index()
    source = obs.set_index(["cip", "year"]).nra_t.sort_index()
    pd.testing.assert_series_equal(rec, source, check_names=False, check_dtype=False)
    supported = set(dep.index.get_level_values("cip"))
    eligible = cells[cells.cip.isin(supported)].copy()

    def balanced(d):
        retained = d[
            d.groupby(["school", "cip"]).year.transform("nunique").eq(len(YEARS))
        ]
        assert (
            set(retained.year.unique()) == set(YEARS)
            and not retained.duplicated(["school", "cip", "year"]).any()
        )
        return retained

    full = balanced(eligible)
    keys = ["cip", "cohort"]

    def field_panel(d):
        z = d.groupby(keys + ["year"]).nr.sum().unstack().reindex(columns=YEARS)
        assert z.notna().all().all()
        return np.arcsinh(z.astype("float64"))

    pfull = field_panel(full)

    def run(label, p, ref=None, cells_n=None):
        b, score, coh = estimator(p)
        se = np.linalg.norm(score)
        delta = dse = np.nan
        if ref is not None:
            ref_b, ref_score, _ = estimator(ref)
            delta = b - ref_b
            dse = np.linalg.norm(score.subtract(ref_score, fill_value=0))
        gs = p.index.get_level_values("cohort")
        results.append(
            {
                "sample": label,
                "n_fields": p.index.get_level_values("cip").nunique(),
                "n_cells": cells_n,
                "n_units": len(p),
                "treat_units": int(gs.isin(COHORTS).sum()),
                "control_units": int(((gs == 0) | (gs > 2014)).sum()),
                "att": b,
                "se_cip": se,
                "ci_low": b - 1.96 * se,
                "ci_high": b + 1.96 * se,
                "change_vs_comparator": delta,
                "change_se_paired_cip": dse,
            }
        )
        for g, n, t in coh:
            cohorts.append([label, g, n, t])

    results = []
    cohorts = []
    original = estimator(dep)
    assert (
        len(dep) == 764
        and abs(original[0] - 0.1269) < 0.00005
        and abs(np.linalg.norm(original[1]) - 0.0551) < 0.00005
    )
    run(
        "deposited_benchmark",
        dep,
        cells_n=eligible[["cip", "school"]].drop_duplicates().shape[0],
    )
    same = dep.loc[pfull.index]
    run(
        "unrestricted_common_fields",
        same,
        dep,
        eligible.loc[
            eligible.cip.isin(pfull.index.get_level_values("cip")), ["cip", "school"]
        ]
        .drop_duplicates()
        .shape[0],
    )
    n = len(full) // len(YEARS)
    run("continuous_fields_vs_benchmark", pfull, dep, n)
    run("continuous_fields_vs_common_fields", pfull, same, n)
    # Each secondary restriction is compared with unrestricted counts for
    # its own field set. An asinh is applied only AFTER national aggregation.
    first = balanced(a[a.major.eq(1) & a.cip.isin(supported)])
    first_all = field_panel_for_reported(a[a.major.eq(1) & a.cip.isin(supported)])
    firstp = field_panel(first)
    run(
        "continuous_first_major_only",
        firstp,
        first_all.loc[firstp.index],
        len(first) // len(YEARS),
    )
    always = balanced(eligible[eligible.total.gt(0)])
    posp = field_panel(always)
    run(
        "positive_total_every_year",
        posp,
        dep.loc[posp.index],
        len(always) // len(YEARS),
    )
    tax = pd.read_parquet(DATA / "benchmark/eligibility.parquet")
    st = tax[
        tax.vintage.eq(2010)
        & tax.cip.eq(tax.c00)
        & tax.cip.eq(tax.c10)
        & ~tax.ambiguous
        & ~tax.reversal
    ]
    stable = pfull[pfull.index.get_level_values("cip").isin(st.cip)]
    run(
        "unchanged_unambiguous_taxonomy",
        stable,
        dep.loc[stable.index],
        len(full[full.cip.isin(st.cip)]) // len(YEARS),
    )
    cp = full.pivot(index=keys + ["school"], columns="year", values="nr")
    run("equal_weight_program_asinh", np.arcsinh(cp.astype(float)), cells_n=n)
    save(pd.DataFrame(results), "balanced_entry_did")
    save(
        pd.DataFrame(
            cohorts,
            columns=["sample", "first_eligibility", "treated_units", "mean_post_att"],
        ),
        "balanced_entry_cohorts",
    )
    support = []
    for g in sorted(eligible.cohort.unique()):
        for name, s in [("unrestricted", eligible), ("continuous", full)]:
            z = s[s.cohort.eq(g)]
            support.append(
                [
                    g,
                    name,
                    z.cip.nunique(),
                    len(z[["school", "cip"]].drop_duplicates()),
                    len(z),
                    z.nr.sum(),
                ]
            )
    save(
        pd.DataFrame(
            support,
            columns=["cohort", "sample", "fields", "cells", "cell_years", "nr_awards"],
        ),
        "balanced_entry_support",
    )


def field_panel_for_reported(d):
    return np.arcsinh(
        d.groupby(["cip", "cohort", "year"]).nr.sum().unstack().dropna().astype(float)
    )


if __name__ == "__main__":
    takeup()
    run_did(awards())
