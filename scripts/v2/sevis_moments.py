"""Aggregate starts, censoring, documented funding and practical-training participation."""

import itertools, json, re, sys
import numpy as np, pandas as pd, duckdb, pymupdf
from sources import OUT, WORK, AUD
from wages import CPI

sys.path.insert(0, str(AUD.parent / "scripts"))
from calibration_inputs import finance_inputs


def field(d, yearcol):
    e = pd.read_parquet(AUD / "data/benchmark/eligibility.parquet")
    e = e[~e.ambiguous & ~e.reversal].copy()
    e["raw"] = e.cip.str.replace(".", "", regex=False)
    e["harm"] = e.c10.str.replace(".", "", regex=False)
    vintage = np.select(
        [d[yearcol].lt(2010), d[yearcol].lt(2020)], [2000, 2010], default=2020
    )
    key = pd.MultiIndex.from_arrays([vintage, d.cip])
    e = e.drop_duplicates(["vintage", "raw"]).set_index(["vintage", "raw"]).reindex(key)
    cip = pd.Series(e.harm.to_numpy(), index=d.index, dtype="string").str[:4]
    cohort = e.cohort.to_numpy()
    stamp = d["a0"] if "a0" in d else d["begin_date"]
    dates = {
        2008: "2008-04-08",
        2011: "2011-05-12",
        2012: "2012-05-11",
        2016: "2016-05-10",
    }
    designation = pd.to_datetime(pd.Series(cohort, index=d.index).map(dates))
    d["field"] = np.select(
        [
            cip.isin(["1101", "1107"]),
            cip.isin(["1409", "1410"]),
            cip.isin(["2705", "3070", "3008"]),
            (stamp >= designation),
            cip.isna(),
        ],
        ["cs", "ee", "data", "other_stem", "unmapped"],
        default="nonstem",
    )
    # Date the January 2022 notice using the spell start or the program entry date.
    notice = AUD / "documentation/policy/stem_additions_2022.pdf"
    with pymupdf.open(notice) as doc:
        additions = {
            x.replace(".", "")
            for page in doc
            for x in re.findall(r"\b\d{2}\.\d{4}\b", page.get_text())
        }
    assert len(additions) == 22
    new = d.cip.isin(additions) & stamp.ge("2022-01-21")
    d.loc[new, "field"] = "other_stem"
    d.loc[new & d.cip.str.startswith("1101", na=False), "field"] = "cs"
    d.loc[new & d.cip.str.startswith("3070", na=False), "field"] = "data"


def groups(d, cols):
    for k in range(len(cols) + 1):
        for dims in itertools.combinations(cols, k):
            for key, g in (
                d.groupby(list(dims), observed=True, dropna=False)
                if dims
                else [((), d)]
            ):
                values = dict.fromkeys(cols, "ALL")
                values.update(zip(dims, key if isinstance(key, tuple) else [key]))
                yield values, g


def timing(g):
    v = (g.j1 - g.a0).dt.days
    a = (g.a0 - g.end_date).dt.days
    out = {
        "n_spells": len(g),
        "n_equal_dates": int(v.eq(0).sum()),
        "share_no_J1": v.isna().mean(),
        "mean_U": g.U.mean(),
        "n_U": g.U.count(),
        "share_stem_next": g.stem_next.mean(),
    }
    for k in [0, 7, 14, 30, 60, 90]:
        out["share_J1_le_A0" + (f"_{k}" if k else "")] = v.le(k).mean()
    for lab, col in [("auth", a), ("emp", v)]:
        for k in [25, 50, 75]:
            out[f"p{k}_{lab}"] = col.quantile(k / 100)
    return out


def survival(g, origin):
    start = g[origin]
    t = (g.j1 - start).dt.days
    cens = (g.a1 - start).dt.days
    # File snapshots contain retrospective dates beyond the FY label. Authorization
    # end defines administrative censoring; missing end dates have unknown follow-up.
    ok = cens.ge(0)
    t = t[ok]
    cens = cens[ok]
    event = t.notna() & (t <= cens)
    dur = cens.where(~event, t).clip(lower=0)
    stats = (
        pd.DataFrame({"time": dur, "event": event})
        .groupby("time")
        .event.agg(["sum", "count"])
    )
    n = len(dur) - stats["count"].cumsum() + stats["count"]
    surv = (1 - stats["sum"] / n).cumprod()
    green = (
        (stats["sum"] / (n * (n - stats["sum"])).replace(0, np.nan)).fillna(0).cumsum()
    )
    out = []
    for months in np.arange(0, 12.01, 0.5):
        i = stats.index.searchsorted(months * 365.25 / 12, side="right") - 1
        s = surv.iloc[i] if i >= 0 else 1.0
        se = s * np.sqrt(green.iloc[i]) if i >= 0 else 0.0
        out.append(
            dict(origin=origin, months=months, survival=s, se=se, n_followup=len(dur))
        )
    return out


def main():
    db = duckdb.connect(str(WORK / "sevis.duckdb"), read_only=True)
    cross = pd.read_csv(OUT / "sevis_unitid_crosswalk.csv", dtype={"UNITID": "str"})[
        ["school", "city", "state", "UNITID", "st"]
    ]
    q = finance_inputs().quartile

    def annotate(g):
        g = g.merge(cross, on=["school", "city", "state"], how="left", validate="m:1")
        g["capacity"] = g.UNITID.map(q).astype("string").fillna("Unclassified")
        return g

    g = annotate(db.table("spells").df())
    field(g, "cohort")
    out = []
    km = []
    for key, z in groups(g, ["cohort", "field"]):
        out.append({**key, **timing(z)})
        for origin in ["end_date", "a0"]:
            km.extend([{**key, **k} for k in survival(z, origin)])
    pd.DataFrame(out).to_csv(OUT / "sevis_offer_timing.csv", index=False)
    pd.DataFrame(km).to_csv(OUT / "sevis_offer_survival.csv", index=False)
    other = []
    for c in ["capacity", "citizen"]:
        z = (
            g
            if c == "capacity"
            else g[g.citizen.isin(g.citizen.value_counts().head(10).index)]
        )
        for (yr, k), s in z.groupby(["cohort", c]):
            other.append(dict(cohort=yr, dimension=c, group=k, **timing(s)))
    pd.DataFrame(other).to_csv(OUT / "sevis_offer_timing_by_group.csv", index=False)
    cos = []
    for k, z in groups(g[g.cohort.ge(2008)], ["cohort", "stem_next"]):
        cos.append({**k, "n": len(z), "share_request": z.cos.mean()})
    pd.DataFrame(cos).to_csv(OUT / "sevis_h1b_cos.csv", index=False)
    ice = (
        pymupdf.open(AUD / "data/sevis/annual_opt_stem_cpt_2007_2024.pdf")[0]
        .get_text()
        .splitlines()
    )
    counts = lambda tag: dict(
        zip(
            range(2007, 2025),
            [
                int(i.replace(",", ""))
                for i in ice[ice.index(tag) + 1 : ice.index(tag) + 19]
            ],
        )
    )
    cpt = annotate(db.table("cpt").df())
    cpt["campuskey"] = cpt.UNITID.fillna(
        "unmatched:"
        + cpt.school.fillna("")
        + "|"
        + cpt.city.fillna("")
        + "|"
        + cpt.state.fillna("")
    )
    lookup = pd.read_parquet(OUT / "ipeds_tuition_panel.parquet")
    cpt = cpt.groupby(["fy", "campuskey"], as_index=False)[
        ["n_students", "n_any_cpt", "n_cpt_le30", "n_opt"]
    ].sum()
    cpt["share_cpt_le30"] = cpt.n_cpt_le30 / cpt.n_students
    cpt["flag_day1"] = cpt.share_cpt_le30.ge(0.5)
    cpt = cpt.merge(
        lookup[["UNITID", "year", "sticker"]],
        how="left",
        left_on=["campuskey", "fy"],
        right_on=["UNITID", "year"],
    )
    cpt.to_csv(OUT / "sevis_cpt_day1.csv", index=False)
    annual = []
    for y, z in cpt.groupby("fy"):
        flag = z[z.flag_day1 & z.UNITID.notna()]
        annual.append(
            {
                "fy": y,
                "n": z.n_students.sum(),
                "any_cpt": z.n_any_cpt.sum(),
                "any_opt": z.n_opt.sum(),
                "cpt_30": z.n_cpt_le30.sum(),
                "flag_identified": len(flag),
                "flag_unmatched": sum(z.flag_day1 & z.UNITID.isna()),
                "students_at_flag": flag.n_students.sum(),
                "ice_calendar_cpt": counts("CPT")[y],
                "ratio_cpt": z.n_any_cpt.sum() / counts("CPT")[y],
            }
        )
    pd.DataFrame(annual).to_csv(OUT / "sevis_cpt_trend.csv", index=False)
    z = g.groupby("cohort").size().rename("spells").to_frame()
    z["ice_calendar_opt"] = z.index.map(counts("OPT"))
    z["ratio"] = z.spells / z.ice_calendar_opt
    z.to_csv(OUT / "sevis_opt_check.csv")
    # Cohort is program entry fiscal year. Use published cost in the academic
    # year starting before entry (July--June), preserving missing cost cells.
    b = annotate(db.table("prog_unique").df())
    b["cohort"] = b.begin_date.dt.year + (b.begin_date.dt.month >= 10).astype(int)
    b["year"] = b.begin_date.dt.year - (b.begin_date.dt.month < 7).astype(int)
    b = b[b.cohort.between(2010, 2022)].copy()
    field(b, "cohort")
    b = b.merge(
        lookup[["UNITID", "year", "living"]],
        on=["UNITID", "year"],
        how="left",
        validate="m:1",
    )
    med = lookup.groupby(["STABBR", "year"]).living.median()
    fallback = med.reindex(pd.MultiIndex.from_frame(b[["st", "year"]])).to_numpy()
    b["living_source"] = np.where(
        b.living.notna(), "school", np.where(pd.notna(fallback), "state", "missing")
    )
    b["living"] = b.living.fillna(pd.Series(fallback, index=b.index))
    flow = {"entry_cohorts": len(b)}
    b = b[b.tuition > 0].copy()
    flow["positive_tuition"] = len(b)
    keep = np.ones(len(b), bool)
    for col in ["personal", "tuition", "otherfund", "schoolfund", "campusfund"]:
        q999 = b.groupby("cohort")[col].transform("quantile", q=0.999)
        bad = b[col] > q999
        flow["upper_trim_" + col] = int(bad.sum())
        keep &= ~bad.to_numpy()
    b = b[keep].copy()
    flow["survive_joint_trim"] = len(b)
    b["factor"] = 313.689 / b.year.map(CPI)
    b["buffer"] = (b.personal + b.otherfund - b.tuition - b.living) * b.factor
    for col in ["personal", "tuition", "otherfund", "schoolfund", "campusfund"]:
        b[col] = b[col] * b.factor
    flow["buffer_observed"] = int(b.buffer.count())
    flow["school_cost"] = int((b.living_source == "school").sum())
    flow["state_cost"] = int((b.living_source == "state").sum())
    (OUT / "liquidity_flow.json").write_text(json.dumps(flow, indent=2) + "\n")
    b = b.dropna(subset=["buffer"])
    res = []
    for k, v in groups(b, ["cohort", "field", "capacity"]):
        res.append(
            {
                **k,
                "n": len(v),
                **{f"p{j}": v.buffer.quantile(j / 100) for j in (10, 25, 50, 75, 90)},
                "share_buffer_ge_65": (v.buffer >= 65059).mean(),
                "share_buffer_ge_28": (v.buffer >= 27883).mean(),
                "share_PF_zero": v.personal.eq(0).mean(),
                **{
                    f"median_{c}": v[c].median()
                    for c in [
                        "personal",
                        "tuition",
                        "otherfund",
                        "schoolfund",
                        "campusfund",
                    ]
                },
            }
        )
    pd.DataFrame(res).to_csv(OUT / "sevis_liquidity_buffer.csv", index=False)
    print("timing", out[0], "liquidity", res[0], "latest CPT", annual[-1], flush=True)


if __name__ == "__main__":
    main()
