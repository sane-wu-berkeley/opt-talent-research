"""Record the dated USCIS display, historical releases and CPT passages in the rule."""

import re
import pandas as pd, pymupdf
from sources import OUT, RAW, AUD, fetch

TOOL = "https://egov.uscis.gov/processing-times/"
OLD = "https://www.uscis.gov/sites/default/files/document/questions-and-answers/NAFSAFall2024RegionalConferences-USCISCurrentIssuesSessionQandA.pdf"
FR = "https://www.govinfo.gov/content/pkg/FR-2026-10-08/html/2026-20660.htm"


def main():
    fetch(("proposed_rule.htm", FR))
    fetch(
        (
            "i765_fy22.pdf",
            "https://www.uscis.gov/sites/default/files/document/data/I-765_Application_for_Employment_FY22.pdf",
        )
    )
    rows = []

    def row(source, period, category, **kw):
        rows.append(
            dict(
                source=source,
                retrieved="2026-11-23",
                fy_or_date=period,
                category=category,
                **kw,
            )
        )

    row(
        TOOL,
        "six trailing months, displayed 2026-11-23",
        "I-765 (c)(3)",
        office="SCOPS",
        p80_months=6,
    )
    for year, median in [("FY2023", 1.2), ("FY2024 through August", 2.1)]:
        row(
            OLD,
            year,
            "ordinary OPT, excluding premium",
            office="national",
            p50_months=median,
        )
    hist = "https://www.uscis.gov/sites/default/files/document/fact-sheets/historical_pt_factsheet_fy16_to_fy24.pdf"
    for yr, median in zip(range(2018, 2021), [2.9, 3.3, 2.4]):
        row(
            hist,
            f"FY{yr}",
            "I-765 all other employment authorizations",
            office="national",
            p50_months=median,
        )
    for yr, median in zip(range(2021, 2027), [3, 4.7, 3.2, 3.1, 2.8, 4.0]):
        row(
            "https://egov.uscis.gov/processing-times/historic-pt",
            f"FY{yr}",
            "I-765 all other employment authorizations",
            office="national",
            p50_months=median,
        )
    for yr, path, url in [
        (2022, RAW / "i765_fy22.pdf", "I-765_Application_for_Employment_FY22.pdf"),
        (
            2023,
            AUD / "data/calibration/decisions.pdf",
            "i765_application_for_employment_fy23.pdf",
        ),
    ]:
        doc = "\n".join(p.get_text() for p in pymupdf.open(path))
        for key in ["C03B", "C03C"]:
            i = doc.index(key)
            j = doc.index("\nC0", i + 4)
            vals = [
                int(v.replace(",", "")) if v != "-" else 0
                for v in re.findall(r"^\s*(\d[\d,]*|-)\s*$", doc[i:j], re.M)[:15]
            ]
            rec, app, den = vals[12:15]
            row(
                "https://www.uscis.gov/sites/default/files/document/data/" + url,
                f"FY{yr}",
                key,
                office="national",
                receipts=rec,
                approvals=app,
                denials=den,
                approval_rate=app / (app + den),
            )
    from openpyxl import load_workbook

    base = "https://www.uscis.gov/sites/default/files/document/data/"
    names = ["i765_application_for_employment_fy24.xlsx"] + [
        f"i765_application_for_employment_fy2025_q{q}"
        + ("_v1" if q == 4 else "")
        + ".xlsx"
        for q in range(1, 5)
    ]
    quarters = {k: [] for k in ("C03B", "C03C")}
    for i, name in enumerate(names):
        fetch((name, base + name))
        w = load_workbook(RAW / name, read_only=True, data_only=True)
        st = w.worksheets[-1]
        date = st.cell(3, 1).value
        assert (
            "2024" in date
            if i == 0
            else ["December 31", "March 31", "June 30", "September 30"][i - 1] in date
        )
        for cells in st.values:
            key = cells[0]
            if key not in quarters:
                continue
            if i == 0:
                rec, app, den = cells[14:17]
                pending = None
            else:
                rec, app, den, pending = cells[18:22]
                quarters[key].append((rec, app, den, pending))
            row(
                base + name,
                "FY2024" if i == 0 else f"FY2025 Q{i}",
                key,
                office="national",
                receipts=rec,
                approvals=app,
                denials=den,
                pending=pending,
                approval_rate=app / (app + den),
            )
        w.close()
    for k, records in quarters.items():
        assert len(records) == 4
        rec, app, den = [sum(r[j] for r in records) for j in range(3)]
        row(
            " | ".join(base + n for n in names[1:]),
            "FY2025",
            k,
            office="national",
            receipts=rec,
            approvals=app,
            denials=den,
            pending=records[-1][-1],
            approval_rate=app / (app + den),
        )
    df = pd.DataFrame(rows)
    df["p93_months"] = pd.NA
    df.to_csv(OUT / "uscis_processing.csv", index=False)
    s = (
        (RAW / "proposed_rule.htm")
        .read_bytes()
        .replace(b"\x00", b"")
        .decode(errors="replace")
        .splitlines()
    )
    hits = []
    major = "Front matter"
    sub = ""
    item = ""
    for i, l in enumerate(s):
        if i > 245:
            if re.match(r"^[IVX]+\. ", l):
                major = l.split(".")[0]
                sub = ""
                item = ""
            if re.match(r"^[A-Z]\. ", l):
                sub = l[0]
                item = ""
            if re.match(r"^[1-9]\. ", l):
                item = l[0]
        if re.search(r"\bCPT\b|curricular", l, re.I):
            sec = ".".join(x for x in [major, sub, item] if x)
            hits.append((i + 1, sec, re.sub("<[^>]*>", "", l.strip())))
    text = (
        "# Curricular practical training in the October 8 proposal\n\nThe scope is stated in III.D. Section IV.C discusses monitoring potential fraud in CPT. VII.A mentions prior full-time CPT and cites a joint statistical series. Neither passage quantifies substitution toward a new course of study. This review covers the proposed text. [Federal Register, 91 FR 64566]("
        + FR
        + ")\n\n| HTML line | Section | Matching text |\n|---:|---|---|\n"
    )
    for i, k, l in hits:
        text += f"| {i} | {k} | {l} |\n"
    (OUT / "rule_cpt_mentions.md").write_text(text)


if __name__ == "__main__":
    main()
