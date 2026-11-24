"""Institution, year and price panel. All calendar lags use explicit year joins."""

import zipfile, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
from sources import AUD, RAW, OUT
from wages import CPI
import sys

sys.path.insert(0, str(AUD.parent / "scripts"))
from calibration_inputs import finance_inputs


def source(year, stem, cols):
    p = AUD / "data/ipeds" / str(year) / (stem + ".zip")
    if not p.exists():
        p = RAW / (stem + ".zip")
        missing = p.with_suffix(".unavailable")
        if missing.exists() and not p.exists():
            return pd.DataFrame(columns=cols)
        if not p.exists():
            for _ in range(2):
                r = subprocess.run(
                    [
                        "curl",
                        "-fsSL",
                        "--max-time",
                        "15",
                        "https://nces.ed.gov/ipeds/datacenter/data/" + p.name,
                        "-o",
                        str(p),
                    ],
                    capture_output=True,
                )
                if not r.returncode and zipfile.is_zipfile(p):
                    break
                p.unlink(missing_ok=True)
                if b"404" in r.stderr:
                    break
            if not p.exists():
                missing.write_text(r.stderr.decode(errors="replace")[:500])
    if not p.exists():
        return pd.DataFrame(columns=cols)
    with zipfile.ZipFile(p) as z:
        names = [s for s in z.namelist() if s.lower().endswith(".csv")]
        name = next((s for s in names if "_rv." in s.lower()), names[0])
        d = pd.read_csv(
            z.open(name),
            encoding="latin1",
            dtype=str,
            usecols=lambda s: s.strip().lstrip("ï»¿").upper() in cols,
            low_memory=False,
        )
        d.columns = d.columns.str.strip().str.lstrip("ï»¿").str.upper()
    return d.reindex(columns=cols)


def yearpanel(y):
    school = source(
        y,
        f"hd{y}",
        "UNITID INSTNM CITY STABBR CONTROL CCBASIC C15BASIC C18BASIC C21BASIC".split(),
    )
    ef = source(y, f"ef{y}a", "UNITID EFALEVEL EFTOTLT EFNRALT".split())
    enr = ef[ef.EFALEVEL.str.strip().eq("12")].drop(columns="EFALEVEL")
    costs = source(
        y,
        "cost1_2024" if y == 2024 else f"ic{y}_ay",
        "UNITID TUITION7 FEE7 TUITION6 FEE6 CHG4AY3 CHG7AY3 CHG8AY3".split(),
    )
    costs = costs.set_index("UNITID").apply(pd.to_numeric, errors="coerce")
    costs["living"] = costs[["CHG4AY3", "CHG7AY3", "CHG8AY3"]].sum(axis=1, min_count=3)
    costs["sticker"] = costs.TUITION7 + costs.FEE7
    fin = source(y, f"f{(y - 1) % 100:02d}{y % 100:02d}_f1a", ["UNITID", "F1B11"])
    fte = source(
        y, f"efia{y}", "UNITID FTEUG FTEGD FTEDPP XFTEUG XFTEGD XFTEDPP".split()
    )
    f = fte.set_index("UNITID")
    for c in ["FTEUG", "FTEGD", "FTEDPP"]:
        f[c] = pd.to_numeric(f[c], errors="coerce").mask(f["X" + c].eq("A"), 0)
    f["fte"] = f[["FTEUG", "FTEGD", "FTEDPP"]].sum(axis=1, min_count=3)
    d = (
        school.merge(enr, on="UNITID", how="left")
        .join(costs, on="UNITID")
        .merge(fin, on="UNITID", how="left")
        .join(f[["fte"]], on="UNITID")
    )
    d["year"] = y
    for c in ["EFTOTLT", "EFNRALT", "F1B11"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["sticker"] = pd.to_numeric(d.sticker, errors="coerce").astype("float64")
    d["T"] = d.sticker.where(d.sticker > 0) * 313.689 / CPI[y] / 1000
    d["app"] = d.F1B11 / d.fte.where(d.fte > 0) * 313.689 / CPI[y] / 1000
    return d


def panel():
    with ThreadPoolExecutor(3) as pool:
        d = pd.concat(pool.map(yearpanel, range(2010, 2025)), ignore_index=True)
    assert not d.duplicated(["UNITID", "year"]).any()
    awards = pd.read_parquet(
        AUD / "data/benchmark/institution_degree_panel.parquet",
        columns=["UNITID", "level", "year", "nr"],
    )
    ma = (
        awards[awards.level.eq(7)]
        .groupby(["UNITID", "year"])
        .nr.sum(min_count=1)
        .rename("awards")
        .reset_index()
    )
    ma.UNITID = ma.UNITID.astype(str)
    d = d.merge(ma, on=["UNITID", "year"], how="left")
    d.to_parquet(OUT / "ipeds_tuition_panel.parquet", index=False)
    return d


def estimate(d):
    import pyfixest as pf

    d = d.copy()
    for c in ["T", "app", "EFNRALT", "awards"]:
        d[c] = pd.to_numeric(d[c], errors="coerce").astype("float64")
    # At least 20 on average across all three observed baseline enrollment surveys.
    b = d[d.year <= 2012].groupby("UNITID").EFNRALT.agg(["mean", "count"])
    d = d[d.UNITID.isin(b.index[(b["mean"] >= 20) & (b["count"] == 3)])]
    lag = (
        d[["UNITID", "year", "T", "app"]]
        .assign(year=lambda x: x.year + 1)
        .rename(columns={"T": "lagprice", "app": "lagapp"})
    )
    lead = (
        d[["UNITID", "year", "awards"]]
        .assign(year=lambda x: x.year - 2)
        .rename(columns={"awards": "lead_awards"})
    )
    d = d.merge(lag, on=["UNITID", "year"], how="left").merge(
        lead, on=["UNITID", "year"], how="left"
    )
    d["lognr"] = np.log(d.EFNRALT.where(d.EFNRALT > 0))
    d["logaw"] = np.log(d.lead_awards.where(d.lead_awards > 0))
    d["stateyear"] = d.STABBR + d.year.astype(str)
    fe = " | UNITID + stateyear"
    cl = {"CRV1": "UNITID"}
    rows = []

    def fit(label, g, formula, term, F=np.nan):
        r = pf.feols(formula, data=g, vcov=cl)
        rows.append(
            dict(
                spec=label,
                eta_per_1k=r.coef()[term],
                se=r.se()[term],
                n_obs=r._N,
                n_inst=r._G[0],
                first_stage_F=F,
            )
        )
        return r

    fit(
        "enrollment_FE",
        d.dropna(subset=["lognr", "lagprice"]),
        "lognr ~ lagprice" + fe,
        "lagprice",
    )
    fit(
        "awards_tplus2_FE",
        d.dropna(subset=["logaw", "lagprice"]),
        "logaw ~ lagprice" + fe,
        "lagprice",
    )
    g = d[d.CONTROL.eq("1")].dropna(subset=["lognr", "lagprice", "lagapp"])
    first = pf.feols("lagprice ~ lagapp" + fe, data=g, vcov=cl)
    F = (first.coef()["lagapp"] / first.se()["lagapp"]) ** 2
    fit("public_IV", g, "lognr ~ 1" + fe + " | lagprice ~ lagapp", "lagprice", F)
    # Stacked cohort-specific changes relative to event year -1 against not-yet-treated schools.
    jump = d[d["T"] >= 1.1 * d.lagprice].groupby("UNITID").year.min()
    d = d.assign(event=d.UNITID.map(jump))
    pairs = []
    for e in sorted(jump.unique()):
        for k in [-3, -2, 0, 1, 2, 3, 4]:
            yr = e + k
            eligible = d.event.eq(e) | d.event.isna() | d.event.gt(max(e, yr))
            z = d[eligible & d.year.isin([e - 1, yr])].pivot(
                index=["UNITID", "STABBR"], columns="year", values="lognr"
            )
            if e - 1 not in z or yr not in z:
                continue
            z = (z[yr] - z[e - 1]).dropna().rename("change").reset_index()
            z["jump_dollars"] = z.UNITID.map(
                (
                    d[d.year.eq(e)].set_index("UNITID")["T"]
                    - d[d.year.eq(e)].set_index("UNITID").lagprice
                ).to_dict()
            )
            z["treated"] = z.UNITID.map(jump).eq(e).astype(int)
            z["cohort_state"] = str(e) + z.STABBR
            z["k"] = k
            pairs.append(z)
    for k, z in pd.concat(pairs).groupby("k"):
        z = z[z.groupby("cohort_state").treated.transform("nunique").eq(2)]
        fit("event_" + str(k), z, "change ~ treated | cohort_state", "treated")
        rows[-1]["event_effect"] = rows[-1].pop("eta_per_1k")
        if k == 0:
            sample = z.dropna(subset=["jump_dollars"])
            sample = sample.copy()
            sample["jump_dollars"] = sample.jump_dollars.astype("float64")
            fs = pf.feols("jump_dollars ~ treated | cohort_state", data=sample, vcov=cl)
            fit(
                "event_zero_per_1k",
                sample,
                "change ~ 1 | cohort_state | jump_dollars ~ treated",
                "jump_dollars",
                (fs.coef()["treated"] / fs.se()["treated"]) ** 2,
            )
    eta = rows[0]["eta_per_1k"]
    if eta < 0:
        for share in [0.1, 0.3, 0.5]:
            rows.append(
                dict(
                    spec=f"FE_scale_at_share_{share:.1f}",
                    assumed_share=share,
                    implied_s_k=-(1 - share) / eta,
                )
            )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "ipeds_tuition_elasticity.csv", index=False)
    return out


def unclassified(d):
    quartile = finance_inputs().quartile
    ma = pd.read_parquet(AUD / "data/benchmark/ma_cells.parquet")
    g = (
        ma[ma.year.isin([2014, 2019]) & ma.cohort.eq(2008)]
        .groupby(["school", "year"])
        .nr.sum()
        .reset_index()
        .rename(columns={"school": "UNITID"})
    )
    g.UNITID = g.UNITID.astype(str)
    g = g[~g.UNITID.isin(quartile.dropna().index)]
    g = g.merge(d, on=["UNITID", "year"], how="left")
    g["carnegie"] = g[["C18BASIC", "C15BASIC", "CCBASIC"]].bfill(axis=1).iloc[:, 0]
    g["nr_concentration"] = pd.cut(
        g.EFNRALT / g.EFTOTLT, [0, 0.1, 0.25, 0.5, 1], include_lowest=True
    ).astype("string")
    res = []
    for col in ["CONTROL", "carnegie", "nr_concentration"]:
        t = (
            g.groupby(["year", col], dropna=False)
            .agg(awards=("nr", "sum"), institutions=("UNITID", "size"))
            .reset_index()
            .rename(columns={col: "value"})
        )
        t["dimension"] = col
        res.append(t)
    pd.concat(res).to_csv(OUT / "unclassified.csv", index=False)


if __name__ == "__main__":
    d = panel()
    unclassified(d)
    print(estimate(d).to_string(index=False))
