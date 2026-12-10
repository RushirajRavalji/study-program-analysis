"""Step 5: Collect German job-ad counts per candidate field from one public source.

Run from the project folder:  python src/job_market.py

Method & Ethics:
  - Checks robots.txt before sending requests and waits 3 seconds between queries.
  - Uses one public German job portal (stellenmarkt.de) and the exact same URL
    structure (/stellenangebote/<field>) for all 7 candidates.
  - Saves data/processed/job_market.csv with columns: candidate, jobs_value, source
    (read directly by src/scoring.py).
"""

import re
import time
from html import unescape
from pathlib import Path
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUT_FILE = PROJECT_DIR / "data" / "processed" / "job_market.csv"

BASE_URL = "https://www.stellenmarkt.de"
USER_AGENT = "study-program-analysis (university student project, OTH Amberg-Weiden)"
HEADERS = {"User-Agent": USER_AGENT, "Accept-Language": "de-DE,de;q=0.9,en;q=0.8"}
WAIT_SECONDS = 3

# Exact candidate names expected by src/scoring.py -> uniform German field slugs
CANDIDATE_SLUGS = [
    ("Cybersecurity", "cybersecurity"),
    ("Robotics", "robotik"),
    ("Games", "games"),
    ("Data Science", "data-science"),
    ("Informatik", "informatik"),
    ("Medizininformatik", "medizininformatik"),
    ("Energieinformatik", "energieinformatik"),
]


def check_robots(sample_url: str) -> bool:
    rp = RobotFileParser()
    rp.set_url(f"{BASE_URL}/robots.txt")
    rp.read()
    allowed = rp.can_fetch(USER_AGENT, sample_url)
    print(f"robots.txt allowed={allowed} for {sample_url}")
    return allowed


def fetch_job_count(url: str) -> tuple[int, str]:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    html = unescape(resp.text)
    title_m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else ""

    # stellenmarkt.de titles follow: "<N> Jobs und Stellenangebote für <Field> - ..."
    m = re.search(r"^(\d[\d\.]*)\s+Jobs\b", title, re.I)
    if m:
        return int(m.group(1).replace(".", "")), title

    # Fallback if 0 results omit the leading number
    if re.match(r"^Jobs\s+und\s+Stellenangebote\b", title, re.I) or re.search(r"keine\s+Jobs|0\s+Jobs", title, re.I):
        return 0, title

    raise RuntimeError(f"Unexpected page title format on {url}: {title!r}")


def main():
    sample_url = f"{BASE_URL}/stellenangebote/informatik"
    if not check_robots(sample_url):
        raise SystemExit("robots.txt disallows scraping stellenmarkt.de")

    rows = []
    for i, (candidate, slug) in enumerate(CANDIDATE_SLUGS):
        if i > 0:
            time.sleep(WAIT_SECONDS)
        url = f"{BASE_URL}/stellenangebote/{slug}"
        count, title = fetch_job_count(url)
        print(f"  {candidate:<18} -> {count:>5} ads  ({title})")
        rows.append({
            "candidate": candidate,
            "jobs_value": count,
            "source": url,
        })

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows, columns=["candidate", "jobs_value", "source"])
    df.to_csv(OUT_FILE, index=False, encoding="utf-8")
    print(f"\nSaved {OUT_FILE} ({len(df)} rows).")


if __name__ == "__main__":
    main()
