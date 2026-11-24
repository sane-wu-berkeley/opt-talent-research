"""Cache the period-appropriate H-1B workbooks and disclosure layouts from OFLC."""

import csv
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "calibration_v2/historical_inputs"
RAW = ROOT / "research_audit_2026-10-27/data/historical_inputs"
BASE = "https://www.dol.gov/sites/dolgov/files/ETA/oflc/pdfs/"
FILES = {
    2009: [
        "Icert_ LCA_ FY2009.xlsx",
        "H-1B_Case_Data_FY2009.xlsx",
        "H1B_Layout_FY09.doc",
        "H-1B Efile Record Layout FY09.rtf",
    ],
    2010: ["H-1B_FY2010.xlsx", "H-1B_Record_Layout_FY10.doc", "PW_FY2010.xlsx"],
    2011: [
        "H-1B_iCert_LCA_FY2011_Q4.xlsx",
        "H-1B_Record_Layout_FY11_Q4.doc",
        "PW_FY2011.xlsx",
    ],
    2012: ["LCA_FY2012_Q4.xlsx", "LCA_Record_Layout_FY12.doc", "PW_FY2012.xlsx"],
    2016: [
        "H-1B_Disclosure_Data_FY16.xlsx",
        "H-1B FY16 Record Layout.pdf",
        "PW_Disclosure_Data_FY16.xlsx",
    ],
    2017: ["H-1B_Disclosure_Data_FY17.xlsx", "H-1B_FY17_Record_Layout.pdf"],
    2018: ["H-1B_Disclosure_Data_FY2018_EOY.xlsx", "H-1B_FY18_Record_Layout.pdf"],
}


def fetch(item):
    year, name = item
    p = RAW / name
    url = BASE + quote(name)
    if not p.exists():
        tmp = p.with_suffix(".partial")
        with requests.get(url, stream=True, timeout=(10, 60)) as response:
            response.raise_for_status()
            with tmp.open("wb") as f:
                for chunk in response.iter_content(1024 * 1024):
                    f.write(chunk)
        tmp.replace(p)
    with p.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return year, name, url, p.stat().st_size, digest


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    items = [(y, n) for y, fs in FILES.items() for n in fs]
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(fetch, items))
    with (OUT / "dol_source_manifest.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["fiscal_year", "filename", "source", "bytes", "sha256"])
        w.writerows(rows)
