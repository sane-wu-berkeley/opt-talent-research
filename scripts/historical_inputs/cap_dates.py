"""Validate the historical H-1B calendar against agency notices and a congressional cross-check."""

import hashlib
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pandas as pd
import pymupdf
import requests
from dol_files import OUT, RAW
from lxml import html

ARCHIVE = "https://assets.aila.org/files/"
BULLETIN = "https://content.govdelivery.com/accounts/USDHSCIS/bulletins/"
HOUSE = (
    "https://www.govinfo.gov/content/pkg/CRPT-113hrpt676/html/CRPT-113hrpt676-pt1.htm"
)
GAO = "https://www.gao.gov/assets/a314508.html"
# For each primary document, verify date tokens in the text (not just the URL).
# The House Judiciary report's footnote 88 reproduces the historical dates.
DOCS = {
    "07regular": (
        ARCHIVE + "3c4a6047-4cab-4efb-a6ba-d8845856c53f/06060171.pdf?1697589730",
        ["May 26, 2006"],
    ),
    "07advanced": (
        "https://www.govinfo.gov/content/pkg/FR-2008-03-24/html/E8-5906.htm",
        ["July 26, 2006"],
    ),
    "08regular": (
        ARCHIVE + "b656a9da-6ffe-42ba-84c1-a293c047f590/07040368.pdf?1697589878",
        ["April 2, 2007", "April 3, 2007"],
    ),
    "house": (HOUSE, ["April 30, 2007", "April 5, 2008", "July 9, 2009"]),
    "09receipt": (
        ARCHIVE + "7045edef-e76a-41e3-9d89-c1f04af4311f/08040830.pdf?1697590550",
        ["April 7, 2008", "April 8, 2008"],
    ),
    "10regular": (
        ARCHIVE + "09c67f25-7d25-4dd5-b0a7-e99f37d4c5c2/cap_reached.pdf?1697590625",
        ["Dec. 21, 2009", "final receipt date"],
    ),
    "11regular": (BULLETIN + "3cbf5", ["Jan. 26, 2011"]),
    "11advanced": (
        "https://www.uscis.gov/sites/default/files/document/presentations/H-1B_Specialty_Occupation_Visa_Program.pdf",
        ["January 26, 2011", "December 22, 2010"],
    ),
    "12": (
        ARCHIVE + "0b6319ed-a168-4e03-aa6f-88069b8b9d53/11112369.pdf?1697590541",
        ["Nov. 22, 2011", "Oct. 19, 2011"],
    ),
    "13": (
        ARCHIVE + "ada58308-ae22-4986-8cf8-c72410ea2f52/12061242.pdf?1697590075",
        ["June 11, 2012", "June 7, 2012"],
    ),
    "14": (BULLETIN + "748d24", ["04/05/2013", "After today"]),
    "15": (
        ARCHIVE + "9e3b8732-fa01-47f2-8161-eb8a005b3274/14040740.pdf?1697590372",
        ["April 07, 2014", "filing period which ended today"],
    ),
    "16": (
        ARCHIVE + "fb5ecc9c-2eeb-4749-8ada-0350122883f8/15040767.pdf?1697590562",
        ["April 07, 2015", "ended April 7"],
    ),
    "17": (
        ARCHIVE + "2e8a6eb8-743d-4f07-b3e6-475744980f1d/16040730.pdf?1697590026",
        ["April 07, 2016", "ended April 7"],
    ),
    "18": (BULLETIN + "192d798", ["04/07/2017"]),
}

# "Reached by" may be the announcement date; do not infer an exact crossing
# day or last admitted filing when an agency reports only sufficiency as of a date.
# Dates below refer to calendar time, and FY refers to the cap for employment.
COLUMNS = [
    "cap_fy",
    "regular_reached_by",
    "us_advanced_reached_by",
    "last_regular_filing_explicit",
    "regular_notice_date",
    "interpretation",
    "sources",
]
ROWS = [
    (
        2007,
        "2006-05-26",
        "2006-07-26",
        "2006-05-26",
        "2006-06-01",
        "Regular final receipt; advanced exemption date confirmed in the USCIS interim rule.",
        ["07regular", "07advanced"],
    ),
    (
        2008,
        "2007-04-02",
        "2007-04-30",
        "2007-04-03",
        "2007-04-03",
        "USCIS set the regular final receipt date at April 2 but also admitted April 3 filings to the draw. Advanced exemption reached April 30.",
        ["08regular", "house"],
    ),
    (
        2009,
        "2008-04-05",
        "2008-04-05",
        "2008-04-07",
        "2008-04-08",
        "GAO Figure 3 dates both thresholds April 5; the USCIS announcement explicitly admits filings through April 7.",
        ["09receipt", "house"],
    ),
    (
        2010,
        "2009-12-21",
        "2009-07-09",
        "2009-12-21",
        "2009-12-22",
        "Advanced threshold from GAO Figure 3 (DHS data); the USCIS December notice dates the regular final receipt.",
        ["10regular", "house"],
    ),
    (
        2011,
        "2011-01-26",
        "2010-12-22",
        "2011-01-26",
        "2011-01-27",
        "USCIS final receipt and agency presentation on the two thresholds.",
        ["11regular", "11advanced"],
    ),
    (
        2012,
        "2011-11-22",
        "2011-10-19",
        "2011-11-22",
        "2011-11-23",
        "Regular final receipt and advanced sufficiency as of October 19.",
        ["12"],
    ),
    (
        2013,
        "2012-06-11",
        "2012-06-07",
        "2012-06-11",
        "2012-06-12",
        "Regular final receipt and advanced sufficiency as of June 7.",
        ["13"],
    ),
    (
        2014,
        "2013-04-05",
        "2013-04-05",
        "2013-04-05",
        "2013-04-05",
        "Both pools closed to further filings after April 5.",
        ["14"],
    ),
    (
        2015,
        "2014-04-07",
        "2014-04-07",
        "2014-04-07",
        "2014-04-07",
        "Both pools sufficient and filing period ended that day.",
        ["15"],
    ),
    (
        2016,
        "2015-04-07",
        "2015-04-07",
        "2015-04-07",
        "2015-04-07",
        "Both pools sufficient by the announcement; filing period ended April 7.",
        ["16"],
    ),
    (
        2017,
        "2016-04-07",
        "2016-04-07",
        "2016-04-07",
        "2016-04-07",
        "Both pools sufficient by the announcement; filing period ended April 7.",
        ["17"],
    ),
    (
        2018,
        "2017-04-07",
        "2017-04-07",
        None,
        "2017-04-07",
        "Both pools sufficient by the announcement.",
        ["18"],
    ),
]


def verify_source(item):
    key, (url, tokens) = item
    path = RAW / ("cap-" + key + ".source")
    if path.exists():
        body = path.read_bytes()
    else:
        response = requests.get(url, timeout=(8, 25))
        response.raise_for_status()
        body = response.content
    if body.startswith(b"%PDF"):
        with pymupdf.open(stream=body, filetype="pdf") as doc:
            content = " ".join(p.get_text() for p in doc)
    else:
        content = html.fromstring(body).text_content()
    text = re.sub(r"\s+", " ", content).lower()
    for token in tokens:
        if token.lower() not in text:
            raise ValueError(f"{key}: expected source text {token!r} in {url}")
    if not path.exists():
        path.write_bytes(body)
    return [key, url, hashlib.sha256(body).hexdigest(), " | ".join(tokens)]


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        docs = list(pool.map(verify_source, DOCS.items()))
    dates = pd.DataFrame(ROWS, columns=COLUMNS)
    assert dates.cap_fy.tolist() == list(range(2007, 2019))
    for row in dates.itertuples():
        reg = date.fromisoformat(row.regular_reached_by)
        assert reg <= date.fromisoformat(row.regular_notice_date) and reg.year in (
            row.cap_fy - 1,
            row.cap_fy,
        )
        if pd.notna(row.last_regular_filing_explicit):
            assert (
                reg
                <= date.fromisoformat(row.last_regular_filing_explicit)
                <= date.fromisoformat(row.regular_notice_date)
            )
    dates["sources"] = [
        " | ".join(
            [DOCS[k][0] for k in row.sources]
            + ([GAO] if row.cap_fy in (2008, 2009, 2010) else [])
        )
        for row in dates.itertuples()
    ]
    dates.to_csv(OUT / "h1b_cap_calendar.tsv", sep="\t", index=False)
    pd.DataFrame(docs, columns=["key", "source", "sha256", "tokens_verified"]).to_csv(
        OUT / "cap_sources.tsv", sep="\t", index=False
    )


if __name__ == "__main__":
    main()
