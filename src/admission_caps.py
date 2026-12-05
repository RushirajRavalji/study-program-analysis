"""Step 3c: real intake limits of competitor programmes and OTH Amberg-Weiden's own intake.

Run from the project folder:  python src/admission_caps.py

Why: Destatis (Step 3b) cannot tell Cybersecurity, KI or Games apart - they are all inside "Informatik".
Universities do not publish first-year numbers per programme, but there is one official, legal source:
the "Zulassungszahlsatzung" (statute on admission numbers). A Bavarian university must publish one for every
programme with a numerus clausus (NC). It says how many first-years it may admit.
  - Programme IN the statute  = more applicants are expected than places -> sign of high demand.
    The number is the planned intake (actual intake is close to it, but not the same).
  - Programme NOT in the statute = admission-free: everyone who qualifies gets a place
    -> places are not scarce (demand is not higher than supply).

How it works:
  1. SOURCES: the official PDFs. Downloaded once to data/raw/intake/ (robots.txt checked, 5 s wait).
  2. CAPS: the numbers, typed by hand from the PDFs.
  3. check_against_pdf(): every row is checked automatically against its PDF:
     a capped programme must appear with its number; an admission-free one must NOT appear.
     So nobody has to trust the hand-typing.

Output (data/processed/):
  admission_caps.csv   one row per programme and winter semester
  oth_aw_intake.csv    OTH Amberg-Weiden first-years 2024/25 (to check the numbers the AIs gave)
"""

import re
import time
from pathlib import Path

import pandas as pd
import pymupdf
import requests

from benchmark_download import USER_AGENT, WAIT_SECONDS, allowed_by_robots

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw" / "intake"
OUT_DIR = PROJECT_DIR / "data" / "processed"

# key -> (what it is, url)
SOURCES = {
    "thi_zzs_2026": ("THI Zulassungszahlsatzung WS 2026/27 + SoSe 2027, 18.05.2026",
                     "https://www.thi.de/fileadmin/daten/recht/Amtliche_Bekanntmachungen/Mai_2026/2026_05_18_ZZS.pdf"),
    "othr_zzs_2025": ("OTH Regensburg Zulassungszahlsatzung WS 2025/26 + SoSe 2026, 03.06.2025",
                      "https://www.oth-regensburg.de/fileadmin/Bereiche/Organisation/Rechtliche_Grundlagen/Satzungen_Ordnungen/2025/Zulassungszahlsatzung_2025_06_03.pdf"),
    "othr_zzs_2026": ("OTH Regensburg Zulassungszahlsatzung WS 2026/27 + SoSe 2027, 09.04.2026",
                      "https://www.oth-regensburg.de/fileadmin/Bereiche/Organisation/Rechtliche_Grundlagen/Satzungen_Ordnungen/2026/Zulassungszahlsatzung_2026_2027.pdf"),
    "thn_zzs_2026": ("TH Nürnberg Satzung über Zulassungszahlen WS 2026/27 + SoSe 2027, 19.05.2026",
                     "https://www.th-nuernberg.de/fileadmin/zentrale-einrichtungen/szs/sb/sb_docs/Amtsblatt/2026/NC-Satzung_2026_Amtsblatt.pdf"),
    "othaw_zzs_2024": ("OTH Amberg-Weiden Satzung über Zulassungszahlen WS 2024/25 + SoSe 2025, 27.05.2024",
                       "https://www.oth-aw.de/files/oth-aw/Formalia/Gesetze-Verordnungen/Satzungen/Satzung_Zulassungszahlen_WS_24_25_05_2024._mit_Bekanntmachungsvermerkdocx.pdf"),
    "othaw_report_2425": ("OTH Amberg-Weiden Jahresbericht 2024/2025 (source inside: Primuss, 01.06.2025)",
                          "https://www.oth-aw.de/files/oth-aw/Aktuelles/Veroeffentlichungen/Jahresbericht/Jahresbericht_2024_2025.pdf"),
}

# (candidate, university, programme as written in the statute, winter term, source,
#  first-year cap in winter, first-year cap in the following summer)
# cap None = programme not in the statute = admission-free (no NC).
CAPS = [
    # TH Ingolstadt: only Cybersicherheit and Informatik are capped; Data Science, Robotik, KI,
    # Bio- und Medizininformatik are admission-free. "(I)" = faculty of computer science.
    ("Cybersecurity",     "TH Ingolstadt", "Cybersicherheit (I)", "WS 2026/27", "thi_zzs_2026", 40, 0),
    ("Informatik",        "TH Ingolstadt", "Informatik (I)", "WS 2026/27", "thi_zzs_2026", 44, 0),
    ("Data Science",      "TH Ingolstadt", "Data Science", "WS 2026/27", "thi_zzs_2026", None, None),
    ("Robotics",          "TH Ingolstadt", "Robotik", "WS 2026/27", "thi_zzs_2026", None, None),
    ("Medizininformatik", "TH Ingolstadt", "Medizininformatik", "WS 2026/27", "thi_zzs_2026", None, None),
    ("KI (EMI has it)",   "TH Ingolstadt", "Künstliche Intelligenz", "WS 2026/27", "thi_zzs_2026", None, None),
    # OTH Regensburg: in 2025/26 no computing bachelor except the English one was capped ...
    ("Informatik",        "OTH Regensburg", "Informatik (B)", "WS 2025/26", "othr_zzs_2025", None, None),
    ("Data Science",      "OTH Regensburg", "Künstliche Intelligenz und Data Science", "WS 2025/26", "othr_zzs_2025", None, None),
    ("Informatik",        "OTH Regensburg", "International Computer Science (B)", "WS 2025/26", "othr_zzs_2025", 54, None),
    # ... and from 2026/27 Informatik, KI & Data Science and Wirtschaftsinformatik are capped (new).
    ("Informatik",        "OTH Regensburg", "Informatik (B)", "WS 2026/27", "othr_zzs_2026", 60, 29),
    ("Data Science",      "OTH Regensburg", "Künstliche Intelligenz und Data Science (B)", "WS 2026/27", "othr_zzs_2026", 52, None),
    ("Informatik",        "OTH Regensburg", "Wirtschaftsinformatik (B)", "WS 2026/27", "othr_zzs_2026", 60, 29),
    ("Informatik",        "OTH Regensburg", "International Computer Science (B)", "WS 2026/27", "othr_zzs_2026", 50, None),
    ("Medizininformatik", "OTH Regensburg", "Medizinische Informatik", "WS 2026/27", "othr_zzs_2026", None, None),
    # TH Nürnberg: first-years only in winter (summer column 1 = 0).
    ("Informatik",        "TH Nürnberg", "Informatik (B-IN)", "WS 2026/27", "thn_zzs_2026", 105, 0),
    ("Informatik",        "TH Nürnberg", "Wirtschaftsinformatik (B-WIN)", "WS 2026/27", "thn_zzs_2026", 93, 0),
    ("Games",             "TH Nürnberg", "Medieninformatik (B-MIN)", "WS 2026/27", "thn_zzs_2026", 47, 0),
    # OTH Amberg-Weiden itself: only Physician Assistance was capped -> every EMI programme is admission-free.
    ("(own university)",  "OTH Amberg-Weiden", "Physician Assistance (B)", "WS 2024/25", "othaw_zzs_2024", 37, None),
    ("(own university)",  "OTH Amberg-Weiden", "Informatik", "WS 2024/25", "othaw_zzs_2024", None, None),
]

# Known caveats per (university, term), written into the output so nobody misreads a row.
NOTES = {
    ("TH Ingolstadt", "WS 2026/27"): "statute was amended on 16.11.2026 (amendment only on display at THI, not online); "
                                     "THI's admission info sheet (Oct 2026) lists Cybersicherheit and Informatik as "
                                     "admission-free for WS 2027/28",
    ("OTH Regensburg", "WS 2026/27"): "Informatik, KI & Data Science, Wirtschaftsinformatik capped for the first time "
                                      "(not capped in WS 2025/26)",
}

# OTH Amberg-Weiden first-years, study year 2024/25 (Jahresbericht p. 6, "auf einen Blick").
# Counted as first subject semester (1. Fachsemester). "OS" = orientation semester prepareING.
OTH_AW_INTAKE = [
    ("WS 2024/25", "Bachelor", 853), ("WS 2024/25", "Master", 244), ("WS 2024/25", "prepareING", 26),
    ("SoSe 2025", "Bachelor", 458), ("SoSe 2025", "Master", 139), ("SoSe 2025", "prepareING", 11),
]
OTH_AW_TOTALS = {"WS 2024/25": "1.123", "SoSe 2025": "608", "study year 2024/25": "1.731"}


def download_sources():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    first = True
    for key, (_, url) in SOURCES.items():
        out = RAW_DIR / f"{key}.pdf"
        if out.exists():
            continue
        if not allowed_by_robots(url):
            raise SystemExit(f"robots.txt does not allow {url}")
        if not first:
            time.sleep(WAIT_SECONDS)
        first = False
        r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=120)
        r.raise_for_status()
        if not r.content.startswith(b"%PDF"):
            raise SystemExit(f"{url} did not return a PDF")
        out.write_bytes(r.content)
        print(f"  saved {out.name}")


def pdf_text(key):
    """Whole PDF as one line of text (line breaks -> spaces), so table rows can be searched."""
    with pymupdf.open(RAW_DIR / f"{key}.pdf") as doc:
        text = " ".join(page.get_text() for page in doc)
    return re.sub(r"\s+", " ", text)


def section(text, term):
    """Only the part of the statute for the winter semester. In OTH Regensburg's statutes the summer table
    has its own heading 'Zulassungszahlen im Sommersemester'; the others have winter and summer in one table."""
    return text.split("Zulassungszahlen im Sommersemester")[0] if term.startswith("WS") else text


def check_against_pdf(row, text):
    """True if the PDF says what the row says."""
    _, _, programme, term, _, cap_ws, _ = row
    winter = section(text, term)
    if cap_ws is None:
        return programme not in winter                         # admission-free: must not be listed
    # between name and number there may be "WiSe" (TH Nürnberg) or a footnote mark like "1" (OTH-AW)
    return re.search(re.escape(programme) + r"\s*(WiSe\s*)?(\d\s+)?" + str(cap_ws) + r"\b", winter) is not None


def build_caps():
    texts = {key: pdf_text(key) for key in {row[4] for row in CAPS}}
    rows, failed = [], []
    for row in CAPS:
        cand, uni, programme, term, src, cap_ws, cap_ss = row
        if not check_against_pdf(row, texts[src]):
            failed.append(f"{uni} / {programme} / {term}")
        rows.append({
            "candidate": cand, "university": uni, "programme": programme, "winter_term": term,
            "nc_restricted": "no" if cap_ws is None else "yes",
            "first_year_cap_winter": cap_ws, "first_year_cap_next_summer": cap_ss,
            "source": SOURCES[src][0], "source_url": SOURCES[src][1],
            "note": NOTES.get((uni, term), ""),
        })
    if failed:
        raise SystemExit("These rows do not match their PDF - check by hand:\n  " + "\n  ".join(failed))
    df = pd.DataFrame(rows)
    for col in ["first_year_cap_winter", "first_year_cap_next_summer"]:
        df[col] = df[col].astype("Int64")                      # 40, not 40.0; empty = no cap
    return df


def build_oth_aw_intake():
    text = pdf_text("othaw_report_2425")
    missing = [v for v in OTH_AW_TOTALS.values() if v not in text]
    if missing:
        raise SystemExit(f"OTH-AW report does not contain {missing}")
    df = pd.DataFrame(OTH_AW_INTAKE, columns=["term", "level", "first_years"])
    totals = df.groupby("term", sort=False)["first_years"].sum()
    assert totals["WS 2024/25"] == 1123 and totals["SoSe 2025"] == 608, "parts do not add up to the report totals"
    df["source"] = SOURCES["othaw_report_2425"][0]
    df["source_url"] = SOURCES["othaw_report_2425"][1]
    return df


if __name__ == "__main__":
    download_sources()
    caps = build_caps()
    intake = build_oth_aw_intake()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    caps.to_csv(OUT_DIR / "admission_caps.csv", index=False, encoding="utf-8")
    intake.to_csv(OUT_DIR / "oth_aw_intake.csv", index=False, encoding="utf-8")
    print(caps[["candidate", "university", "programme", "winter_term", "nc_restricted",
                "first_year_cap_winter"]].to_string(index=False))
    print(f"\n  all {len(caps)} rows match their PDF. OTH-AW first-years 2024/25: {intake['first_years'].sum()}")
    print("  saved admission_caps.csv, oth_aw_intake.csv")
