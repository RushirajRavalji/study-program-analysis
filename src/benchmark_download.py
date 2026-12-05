"""Step 2b (part 1): download the official module handbooks of one benchmark programme per candidate.

Run from the project folder:  python src/benchmark_download.py

Why: to judge "how much of a new programme could EMI teach with its existing modules", we need to know
what such a programme contains. We take a real, public programme (mostly a Bavarian HAW from Step 4)
and its official module handbook (Modulhandbuch) or study regulation (SPO).

Files go to data/raw/benchmarks/ (git ignores data/raw/). Existing files are skipped.
"""

import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_DIR / "data" / "raw" / "benchmarks"
USER_AGENT = "study-program-analysis (university student project, Python requests)"
WAIT_SECONDS = 5

# key -> (candidate, university, programme, document, url)
BENCHMARKS = {
    "cybersecurity_thi": (
        "Cybersecurity", "TH Ingolstadt", "Cybersicherheit (B.Sc.)", "Modulhandbuch SPO WS 22/23",
        "https://www.thi.de/fileadmin/daten/fakultaetI/Modulhandbuecher/MHBuch_CSI-B.pdf"),
    "robotics_thi": (
        "Robotics", "TH Ingolstadt", "Robotik und autonome Systeme (B.Eng.)", "SPO-Anlage, Stand 29.07.2024",
        "https://www.thi.de/fileadmin/daten/recht/SPOs_Fakultaet_E/Bachelor_Fakultaet_E/Bachelor_Robotik/2024_07_29_SPO_BA_ROB_Anlage.pdf"),
    "games_kempten": (
        "Games", "HS Kempten", "Informatik - Game Engineering (B.Sc.)", "Modulhandbuch WS 2025/26",
        "https://www.hs-kempten.de/fileadmin/Fakultaet/IF/Stg/ba/Game_Engineering/WS2526_GE_Modulhandbuch.pdf"),
    "datascience_thi": (
        "Data Science", "TH Ingolstadt", "Data Science in Technik und Wirtschaft (B.Eng.)", "Modulhandbuch WS 2025/26",
        "https://www.thi.de/fileadmin/daten/fakultaetWI/Modulhandbuch/Bachelor_DS/MHB_B_DS_Neue_SPO_WS_2025_26.pdf"),
    "informatik_othr": (
        "Informatik", "OTH Regensburg", "Informatik (B.Sc.)", "Modulhandbuch",
        "https://www.oth-regensburg.de/fileadmin/Bereiche/Fakultaet_IM/studium/informatik_bachelor/Modulhandbuch_I.pdf"),
    "medinf_othr": (
        "Medizininformatik", "OTH Regensburg", "Medizinische Informatik (B.Sc.)", "Modulhandbuch",
        "https://www.oth-regensburg.de/fileadmin/Bereiche/Fakultaet_IM/studium/medizinische_informatik_bachelor/Modulhandbuch_IM.pdf"),
    # No Energieinformatik bachelor in Bavaria, so we use the clearest German example.
    "energyinf_hrw": (
        "Energieinformatik", "HS Ruhr West", "Energieinformatik (B.Sc.)", "Modulhandbuch BPO 2024",
        "https://www.hochschule-ruhr-west.de/content/download/5858/file/Modulhandbuch_EnergieinformatikBPO2024.pdf"),
}


def allowed_by_robots(url):
    """Ask the website's robots.txt whether we may download this file."""
    parts = urlparse(url)
    rp = RobotFileParser()
    rp.set_url(f"{parts.scheme}://{parts.netloc}/robots.txt")
    try:
        rp.read()
    except Exception as exc:
        print(f"  cannot read robots.txt of {parts.netloc} ({exc}) - skipping to be safe")
        return False
    return rp.can_fetch(USER_AGENT, url)


def download_all():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    first = True
    for key, (_, university, programme, _, url) in BENCHMARKS.items():
        out_file = OUT_DIR / f"{key}.pdf"
        if out_file.exists():
            print(f"  skip (already there): {out_file.name}")
            continue
        if not allowed_by_robots(url):
            print(f"  NOT allowed by robots.txt: {url}")
            continue
        if not first:
            time.sleep(WAIT_SECONDS)
        first = False

        response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=120)
        response.raise_for_status()
        if not response.content.startswith(b"%PDF"):
            print(f"  WARNING: {url} did not return a PDF - not saved")
            continue
        out_file.write_bytes(response.content)
        print(f"  saved {out_file.name}  ({len(response.content) // 1024} KB)  {university}, {programme}")


if __name__ == "__main__":
    download_all()
