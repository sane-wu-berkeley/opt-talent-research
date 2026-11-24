"""Download quarterly DOL disclosures and official documentation."""

from pathlib import Path
import subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "calibration_v2"
RAW = OUT / "raw"
WORK = OUT / "work"
AUD = ROOT / "research_audit_2026-10-27"
for directory in (RAW, WORK):
    directory.mkdir(exist_ok=True, parents=True)


def fetch(item):
    name, url = item
    dest = RAW / name
    if dest.exists():
        return
    tmp = dest.with_suffix(".partial")
    subprocess.run(
        ["curl", "-fsSL", "--retry", "1", "--max-time", "180", url, "-o", str(tmp)],
        check=True,
    )
    tmp.replace(dest)


if __name__ == "__main__":
    files = [
        f"LCA_Disclosure_Data_FY{y}_Q{q}.xlsx"
        for y in range(2023, 2026)
        for q in range(1, 5)
    ]
    files += [f"LCA_Record_Layout_FY{y}_Q4.pdf" for y in range(2023, 2026)]
    with ThreadPoolExecutor(3) as pool:
        list(
            pool.map(
                fetch,
                [
                    (f, "https://www.dol.gov/sites/dolgov/files/ETA/oflc/pdfs/" + f)
                    for f in files
                ],
            )
        )
