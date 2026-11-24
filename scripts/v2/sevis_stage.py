"""Stream one archive member at a time. Persist reduced, local-only yearly records."""

import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path
import duckdb
from sources import AUD, OUT, WORK


def stage():
    folder = WORK / "sevis"
    folder.mkdir(exist_ok=True)
    db = duckdb.connect()
    db.execute("SET threads=4; SET memory_limit='3GB'")
    columns = {
        "INDIVIDUAL_KEY": "pid",
        "STUDENT_KEY": "sid",
        "COUNTRY_OF_BIRTH": "birth",
        "COUNTRY_OF_CITIZENSHIP": "citizen",
        "FIRST_ENTRY_DATE": "entry_date",
        "SCHOOL_NAME": "school",
        "CAMPUS_STATE": "state",
        "CAMPUS_CITY": "city",
        "PROGRAM_START_DATE": "begin_date",
        "PROGRAM_END_DATE": "end_date",
        "EMPLOYMENT_DESCRIPTION": "kind",
        "EMPLOYMENT_OPT_TYPE": "opt",
        "AUTHORIZATION_START_DATE": "auth",
        "AUTHORIZATION_END_DATE": "auth_end",
        "OPT_AUTHORIZATION_START_DATE": "a0",
        "OPT_AUTHORIZATION_END_DATE": "a1",
        "OPT_EMPLOYER_START_DATE": "j1",
        "EMPLOYER_NAME": "employer",
        "UNEMPLOYMENT_DAYS": "unemp",
        "TUITION_FEES": "tuition",
        "STUDENTS_PERSONAL_FUNDS": "personal",
        "FUNDS_FROM_THIS_SCHOOL": "schoolfund",
        "FUNDS_FROM_OTHER_SOURCES": "otherfund",
        "ON_CAMPUS_EMPLOYMENT": "campusfund",
        "REQUESTED_STATUS": "status",
    }
    fields = []
    for col, alias in columns.items():
        typ = (
            "DATE"
            if col.endswith("_DATE")
            else "DOUBLE"
            if alias
            in ["unemp", "tuition", "personal", "schoolfund", "otherfund", "campusfund"]
            else None
        )
        fields.append((f"try_cast({col} as {typ})" if typ else col) + " as " + alias)
    fields.append(
        "lpad(cast(round(10000*try_cast(MAJOR_1_CIP_CODE as double)) as bigint)::varchar,6,'0') as cip"
    )
    source = next((AUD / "data/sevis").glob("*.zip"))
    with (
        zipfile.ZipFile(source) as z,
        tempfile.TemporaryDirectory(prefix="opt-sevis-") as tmp,
    ):
        hashes = {}
        for yr in (2004, 2006):
            with z.open(f"cleaned_{yr}_all.csv") as fin:
                hashes[yr] = hashlib.file_digest(fin, "sha256").hexdigest()
        (OUT / "sevis_hashes.json").write_text(json.dumps(hashes, indent=2) + "\n")
        for yr in range(2006, 2023):
            dst = folder / f"y{yr}.parquet"
            if dst.exists():
                continue
            csv = Path(tmp) / "source.csv"
            with z.open(f"cleaned_{yr}_all.csv") as fin, csv.open("wb") as fout:
                shutil.copyfileobj(fin, fout, 4 * 1024 * 1024)
            db.execute(
                f"""COPY (SELECT {yr} as fy, {",".join(fields)} FROM read_csv(?,all_varchar=true,
                        auto_detect=false,header=true,delim=',',quote='"',escape='"',nullstr=['','NA'],
                        columns=?) WHERE CLASS_OF_ADMISSION='f1' AND STUDENT_EDU_LEVEL_DESC='masters')
                        TO '{dst.with_suffix(".partial")}' (FORMAT parquet, COMPRESSION zstd)""",
                [str(csv), header_types(csv)],
            )
            dst.with_suffix(".partial").replace(dst)
            print(yr, dst.stat().st_size, flush=True)


def header_types(path):
    import csv

    with path.open() as src:
        names = next(csv.reader(src))
    # The headers YEAR and Year are duplicates for a case-insensitive reader.
    names[-1] = "extra_year"
    return {n: "VARCHAR" for n in names}


if __name__ == "__main__":
    stage()
