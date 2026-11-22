"""Build an auditable 2010–2019 IPEDS master's completions pilot panel.

Run with the bundled Python runtime (pandas and pypdf required). Output data are
derived from public files and are kept out of Git; only aggregate diagnostics
are intended for version control. No causal estimate is computed here.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import zipfile
from pathlib import Path

import pandas as pd
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parent
IPEDS = ROOT / "data" / "ipeds"
POLICY = ROOT / "documentation" / "policy"
OUT = ROOT / "pilot_2016"
CORE = {"14", "26", "27", "40"}
CIP = re.compile(r"^\d{2}\.\d{4}$")


def pdf_codes(path: Path) -> set[str]:
    text = "\n".join(page.extract_text() for page in PdfReader(path).pages)
    raw = re.findall(r"(?<!\d)(\d{1,2}\.\d{4})(?!\d)", text)
    return {f"{int(code.split('.')[0]):02d}.{code.split('.')[1]}" for code in raw}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    OUT.mkdir(exist_ok=True)
    list_2012 = POLICY / "stem_list_2012.pdf"
    list_2016 = POLICY / "stem_list_2016.pdf"
    old_codes, new_explicit = pdf_codes(list_2012), pdf_codes(list_2016)
    old_related = {c for c in old_codes if c[:2] not in CORE}
    new_related = {c for c in new_explicit if c[:2] not in CORE}
    if old_related != new_related:
        raise ValueError("2012 and 2016 lists disagree outside the four core series")
    if not {c for c in old_codes if c[:2] in CORE}.isdisjoint(new_explicit):
        raise ValueError("2016 PDF parser unexpectedly found explicit core-series codes")

    chunks: list[pd.DataFrame] = []
    reconciliation: list[dict] = []
    file_hashes: dict[str, str] = {}
    for year in range(2010, 2020):
        path = IPEDS / str(year) / f"c{year}_a.zip"
        file_hashes[str(year)] = sha256(path)
        with zipfile.ZipFile(path) as archive:
            with archive.open(f"c{year}_a.csv") as handle:
                df = pd.read_csv(
                    handle,
                    encoding="latin1",
                    dtype={"UNITID": str, "CIPCODE": str, "MAJORNUM": str, "AWLEVEL": str},
                    low_memory=False,
                )
        master = df.loc[(df.AWLEVEL == "07") & (df.MAJORNUM == "1")].copy()
        totals = master.loc[master.CIPCODE == "99", ["UNITID", "CTOTALT", "CNRALT"]].copy()
        totals["year"] = year
        detail = master.loc[master.CIPCODE.str.fullmatch(CIP.pattern, na=False)].copy()
        detail["year"] = year
        detail["total_awards"] = pd.to_numeric(detail.CTOTALT, errors="coerce")
        detail["nonresident_awards"] = pd.to_numeric(detail.CNRALT, errors="coerce")
        detail["other_awards"] = detail.total_awards - detail.nonresident_awards
        detail["eligible_2016"] = detail.CIPCODE.str[:2].isin(CORE) | detail.CIPCODE.isin(new_related)
        detail["listed_2012"] = detail.CIPCODE.isin(old_codes)
        detail["core_2016_not_explicit_2012"] = (
            detail.CIPCODE.str[:2].isin(CORE) & ~detail.listed_2012
        )
        cols = [
            "year", "UNITID", "CIPCODE", "AWLEVEL", "MAJORNUM", "CTOTALT", "CNRALT",
            "XCTOTALT", "XCNRALT", "total_awards", "nonresident_awards", "other_awards",
            "eligible_2016", "listed_2012", "core_2016_not_explicit_2012",
        ]
        chunks.append(detail[cols].rename(columns={"UNITID": "unitid", "CIPCODE": "cipcode"}))
        by_school = detail.groupby("UNITID")[["total_awards", "nonresident_awards"]].sum(min_count=1)
        totals = totals.join(by_school, on="UNITID")
        for src, derived in [("CTOTALT", "total_awards"), ("CNRALT", "nonresident_awards")]:
            official = pd.to_numeric(totals[src], errors="coerce")
            available = official.notna() & totals[derived].notna()
            reconciliation.append({
                "year": year,
                "measure": src,
                "schools_with_both": int(available.sum()),
                "schools_equal": int((official[available] == totals.loc[available, derived]).sum()),
                "reported_sum": int(official[available].sum()),
                "detail_sum": int(totals.loc[available, derived].sum()),
                "absolute_difference_sum": int((official[available] - totals.loc[available, derived]).abs().sum()),
            })

    panel = pd.concat(chunks, ignore_index=True)
    assert not panel.duplicated(["year", "unitid", "cipcode", "AWLEVEL", "MAJORNUM"]).any()
    if (panel.other_awards.dropna() < 0).any():
        raise ValueError("Nonresident awards exceed total awards in some rows")
    panel.to_csv(OUT / "masters_program_panel_2010_2019.csv.gz", index=False, compression="gzip")

    summary = (
        panel.groupby(["year", "eligible_2016"], dropna=False)
        .agg(
            rows=("cipcode", "size"),
            institutions=("unitid", "nunique"),
            programs=("cipcode", "nunique"),
            total_awards=("total_awards", "sum"),
            nonresident_awards=("nonresident_awards", "sum"),
            other_awards=("other_awards", "sum"),
            missing_total=("total_awards", lambda x: int(x.isna().sum())),
            missing_nonresident=("nonresident_awards", lambda x: int(x.isna().sum())),
            newly_core_rows=("core_2016_not_explicit_2012", "sum"),
        )
        .reset_index()
    )
    summary["nonresident_share"] = summary.nonresident_awards / summary.total_awards
    summary.to_csv(OUT / "yearly_eligibility_summary.csv", index=False)
    trend = []
    for year, group in summary.groupby("year"):
        by_status = group.set_index("eligible_2016")
        eligible_ratio = by_status.loc[True, "nonresident_awards"] / by_status.loc[True, "other_awards"]
        comparison_ratio = by_status.loc[False, "nonresident_awards"] / by_status.loc[False, "other_awards"]
        trend.append({
            "year": year,
            "eligible_nonresident_to_other": eligible_ratio,
            "comparison_nonresident_to_other": comparison_ratio,
            "log_relative_ratio": math.log(eligible_ratio / comparison_ratio),
        })
    pd.DataFrame(trend).to_csv(OUT / "national_relative_trend.csv", index=False)

    # These are observed school×code cells, not verified program birth/death.
    endpoints = panel.loc[panel.year.isin([2012, 2019]), [
        "year", "unitid", "cipcode", "eligible_2016", "nonresident_awards"
    ]]
    wide = endpoints.pivot(index=["unitid", "cipcode", "eligible_2016"], columns="year", values="nonresident_awards")
    wide = wide.rename(columns={2012: "awards_2012", 2019: "awards_2019"}).reset_index()
    wide["cell_status"] = "both_years"
    wide.loc[wide.awards_2012.isna(), "cell_status"] = "observed_2019_only"
    wide.loc[wide.awards_2019.isna(), "cell_status"] = "observed_2012_only"
    decomposition = wide.groupby(["eligible_2016", "cell_status"], as_index=False).agg(
        school_code_cells=("unitid", "size"),
        nonresident_awards_2012=("awards_2012", "sum"),
        nonresident_awards_2019=("awards_2019", "sum"),
    )
    decomposition["change"] = decomposition.nonresident_awards_2019 - decomposition.nonresident_awards_2012
    decomposition.to_csv(OUT / "observed_cell_decomposition_2012_2019.csv", index=False)
    pd.DataFrame(reconciliation).to_csv(OUT / "ipeds_reconciliation.csv", index=False)
    metadata = {
        "source_2012": "https://www.ice.gov/sites/default/files/documents/Document/2014/stem-list.pdf",
        "source_2016": "https://www.ice.gov/sites/default/files/documents/stem-list-archived.pdf",
        "source_hashes": {"2012": sha256(list_2012), "2016": sha256(list_2016)},
        "ipeds_zip_hashes": file_hashes,
        "extraction": {
            "2012_explicit_codes": len(old_codes),
            "2012_related_codes": len(old_related),
            "2016_explicit_related_codes": len(new_related),
            "outside_core_symmetric_difference": len(old_related ^ new_related),
            "2016_core_series": sorted(CORE),
        },
        "panel_rows": len(panel),
        "panel_unique_institutions": int(panel.unitid.nunique()),
        "panel_unique_cipcodes": int(panel.cipcode.nunique()),
        "nonresident_is_f1": False,
        "note": "IPEDS counts awards, not unique graduates. Eligibility is fixed to the 2016 rule. The 2012 list is not the correct contemporaneous classification for 2010–2011; prior reforms require separate flags.",
    }
    (OUT / "panel_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({"rows": len(panel), "schools": metadata["panel_unique_institutions"], "codes": metadata["panel_unique_cipcodes"], "related_codes_agree": True}, indent=2))


if __name__ == "__main__":
    main()
