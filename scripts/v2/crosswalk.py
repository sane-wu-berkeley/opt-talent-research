"""Link school records to NCES. Never combine ambiguous campus matches."""

import re, unicodedata
import pandas as pd, duckdb, us
from rapidfuzz import fuzz, process
from sources import OUT, WORK


def norm(x):
    return re.sub(
        r"\s+",
        " ",
        re.sub(
            "[^a-z0-9 ]",
            " ",
            unicodedata.normalize("NFKD", str(x)).lower().replace("&", " and "),
        ),
    ).strip()


def main():
    db = duckdb.connect(str(WORK / "sevis.duckdb"), read_only=True)
    se = db.sql("""select school,state,city,sum(n) n from (select distinct school,state,city,0 n from prog_unique
        union all select school,state,city,count(*) n from spells group by all
        union all select distinct school,state,city,0 n from cpt) group by all order by n desc,school,state,city""").df()
    panel = pd.read_parquet(OUT / "ipeds_tuition_panel.parquet")
    h = panel[["UNITID", "INSTNM", "STABBR", "CITY"]].dropna().drop_duplicates()
    h["name"] = h.INSTNM.map(norm)
    h["town"] = h.CITY.map(norm)
    res = []
    for k, t in se.iterrows():
        state = us.states.lookup(str(t.state))
        st = state.abbr if state else ""
        sub = h[h.STABBR.eq(st)]
        name = norm(t.school)
        town = norm(t.city)
        exact = sub[sub.name.eq(name)]
        if exact.UNITID.nunique() > 1:
            exact = exact[exact.town.eq(town)]
        if exact.UNITID.nunique() == 1:
            chosen = exact.iloc[0]
            method = "exact"
            score = 100
        else:
            candidates = sub[sub.town.eq(town)]
            best = process.extract(
                name, candidates.name.unique(), scorer=fuzz.token_set_ratio, limit=2
            )
            match = (
                candidates[candidates.name.eq(best[0][0])]
                if best
                else candidates.iloc[:0]
            )
            if (
                best
                and best[0][1] >= 92
                and (len(best) == 1 or best[0][1] > best[1][1])
                and match.UNITID.nunique() == 1
            ):
                chosen = match.iloc[0]
                method = "fuzzy city"
                score = best[0][1]
            else:
                chosen = None
                method = "unresolved"
                score = None
        res.append(
            [
                st,
                None if chosen is None else chosen.UNITID,
                None if chosen is None else chosen.INSTNM,
                method,
                score,
            ]
        )
    output = pd.concat(
        [
            se,
            pd.DataFrame(res, columns=["st", "UNITID", "candidate", "method", "score"]),
        ],
        axis=1,
    )
    overrides = OUT / "school_review.tsv"
    if overrides.exists():
        a = pd.read_csv(overrides, sep="\t", dtype=str, keep_default_na=False)
        for r in a.itertuples():
            ix = (
                output.school.eq(r.school)
                & output.state.eq(r.state)
                & output.city.eq(r.city)
            )
            assert ix.sum() == 1
            output.loc[ix, "UNITID"] = r.unitid or None
            output.loc[ix, "method"] = "reviewed " + (
                "match" if r.unitid else "unresolved"
            )
    output.to_csv(OUT / "sevis_unitid_crosswalk.csv", index=False)


if __name__ == "__main__":
    main()
