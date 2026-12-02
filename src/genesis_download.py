"""Download the raw Destatis data for Step 3 (student demand).

Run from the project folder:  python src/genesis_download.py

What it downloads (everything goes to data/raw/, which git ignores):
  1. GENESIS table 21311-0012: first-year students, Germany, per subject, WS 1998/99 until today
  2. GENESIS table 21311-0015: the same, but only for Bavaria (Land code 09)
  3. Destatis "Statistischer Bericht - Statistik der Studierenden" (Excel), WS 2022/23 - 2025/26.
     Its table 21311-13 splits first-year students by type of university (Uni / HAW) and subject.

Files that already exist are skipped, so the script can be re-run safely.
Delete data/raw/ to download everything again.
"""

import io
import time
import zipfile
from datetime import date
from pathlib import Path

import requests

from genesis_check import BASE_URL, get_token

# ---------------------------------------------------------------- settings

PROJECT_DIR = Path(__file__).resolve().parent.parent  # the folder above src/
RAW_DIR = PROJECT_DIR / "data" / "raw"

FIRST_YEAR = 1998           # first winter semester in GENESIS: WS 1998/99
LAST_YEAR = date.today().year
CHUNK_YEARS = 10            # the whole table is too big for one request (Destatis error 98)

GENESIS_TABLES = [
    # (table code, short name for the file, extra filter)
    ("21311-0012", "germany", {}),
    ("21311-0015", "bavaria", {"regionalvariable": "DLAND", "regionalkey": "09"}),
]

# Excel reports: winter semester -> address on destatis.de
REPORT_URL = (
    "https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bildung-Forschung-Kultur/"
    "Hochschulen/Publikationen/Downloads-Hochschulen/"
    "statistischer-bericht-studierende-hochschulen-endg-{id}.xlsx?__blob=publicationFile"
)
REPORTS = {
    "WS2022": REPORT_URL.format(id="2110410237005"),
    "WS2023": REPORT_URL.format(id="2110410247005"),
    "WS2024": REPORT_URL.format(id="2110410257005"),
    "WS2025": REPORT_URL.format(id="2110410267005"),
}
DESTATIS_WAIT_SECONDS = 30  # destatis.de robots.txt: "Crawl-delay: 30"

# We say honestly who we are (no fake browser name).
USER_AGENT = "study-program-analysis (university student project, Python requests)"


# ---------------------------------------------------------------- GENESIS

def genesis_headers(token):
    """Login headers for the GENESIS API (see genesis_check.py for why they look like this)."""
    return {
        "username": token,
        "password": "",
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": USER_AGENT,
    }


def year_chunks(first, last, size):
    """Split the years into pieces, e.g. (1998, 2007), (2008, 2017), (2018, 2026)."""
    return [(start, min(start + size - 1, last)) for start in range(first, last + 1, size)]


def download_genesis_chunk(headers, table, start, end, extra):
    """Download one piece of a GENESIS table and return the CSV text."""
    params = {
        "name": table,
        "area": "all",
        "format": "ffcsv",  # "flat file CSV": one number per row, easy to read with pandas
        "startyear": str(start),
        "endyear": str(end),
        "language": "de",
        **extra,  # e.g. the Bavaria filter
    }
    response = requests.post(BASE_URL + "data/tablefile", headers=headers, data=params, timeout=300)
    response.raise_for_status()

    # Success = a zip file with one CSV inside. Failure = a JSON message (e.g. "table too big").
    if "zip" not in response.headers.get("Content-Type", ""):
        message = response.json().get("Status", {}).get("Content", response.text[:300])
        raise RuntimeError(f"{table} {start}-{end}: GENESIS says: {message}")

    with zipfile.ZipFile(io.BytesIO(response.content)) as zipped:
        csv_name = zipped.namelist()[0]
        return zipped.read(csv_name).decode("utf-8-sig")  # utf-8-sig removes the invisible BOM mark


def download_genesis_tables(token):
    headers = genesis_headers(token)
    out_dir = RAW_DIR / "genesis"
    out_dir.mkdir(parents=True, exist_ok=True)

    for table, short_name, extra in GENESIS_TABLES:
        for start, end in year_chunks(FIRST_YEAR, LAST_YEAR, CHUNK_YEARS):
            out_file = out_dir / f"{table}_{short_name}_{start}-{end}.csv"
            if out_file.exists():
                print(f"  skip (already there): {out_file.name}")
                continue
            text = download_genesis_chunk(headers, table, start, end, extra)
            out_file.write_text(text, encoding="utf-8")
            rows = text.count("\n")
            print(f"  saved {out_file.name}  ({rows} rows)")


# ---------------------------------------------------------------- Destatis Excel reports

def download_reports():
    out_dir = RAW_DIR / "destatis_reports"
    out_dir.mkdir(parents=True, exist_ok=True)

    first_request = True
    for semester, url in REPORTS.items():
        out_file = out_dir / f"statistischer_bericht_studierende_{semester}.xlsx"
        if out_file.exists():
            print(f"  skip (already there): {out_file.name}")
            continue
        if not first_request:
            print(f"  waiting {DESTATIS_WAIT_SECONDS} s (destatis.de asks for this pause) ...")
            time.sleep(DESTATIS_WAIT_SECONDS)
        first_request = False

        response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=120)
        response.raise_for_status()
        out_file.write_bytes(response.content)
        print(f"  saved {out_file.name}  ({len(response.content) // 1024} KB)")


# ---------------------------------------------------------------- main

if __name__ == "__main__":
    print("1) GENESIS tables")
    download_genesis_tables(get_token())
    print("2) Destatis Excel reports")
    download_reports()
    print("Done. Files are in", RAW_DIR)
