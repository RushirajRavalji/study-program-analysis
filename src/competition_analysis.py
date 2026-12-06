import re
import time
from datetime import date
from html import unescape
from pathlib import Path
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_DIR / "data" / "processed"
# Every downloaded page is saved here (git ignores data/raw/). If a page is already saved,
# the script reads the saved copy instead of downloading it again. Delete the folder to refresh.
RAW_DIR = PROJECT_DIR / "data" / "raw" / "competition"
VERIFIED_ON = "2026-12-05"  # date of the last hand check of VERIFIED_PUBLIC_BAVARIA_HAWS

BASE_URL = "https://www.studieren-studium.com"
USER_AGENT = "study-program-analysis (university student project, OTH Amberg-Weiden)"
HEADERS = {"User-Agent": USER_AGENT, "Accept-Language": "de-DE,de;q=0.9,en;q=0.8"}
WAIT_SECONDS = 3

CANDIDATE_SLUGS = {
    "Cybersecurity": ["cyber-security"],
    "Data Science": ["data-science"],
    "Robotics (proxy: Mechatronik)": ["mechatronik"], # studieren-studium.com has no "robotik" page (checked 2026-12-05), so Mechatronik is used as the closest field.
    "Informatik": ["informatik"],
    "Games Engineering": ["game-design"],
    "Medizininformatik": ["medizinische-informatik"],
}

OBERPFALZ_KEYWORDS = {"amberg", "weiden", "regensburg", "neumarkt", "cham", "schwandorf"}
DISTANCE_PRIVATE_KEYWORDS = {"iu ", "fernstudium", "wilhelm buechner", "fom ", "akad", "macromedia", "srh ", "ism "}

# Checked by hand on the programme's own page (last check 2026-12-05; THWS Informationssicherheit 2026-12-06).
# start_year "" = the page does not say when the programme started (we do not guess).
VERIFIED_PUBLIC_BAVARIA_HAWS = [
    {
        "candidate_field": "Cybersecurity",
        "scope": "Bavaria",
        "university": "Technische Hochschule Deggendorf",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Cyber Security",
        "degree": "Bachelor",
        "nc_restricted": "no",  # not stated; only entrance qualification needed, applications until 15.09. (typical for admission-free)
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.th-deg.de/cy-b",
        "note": "NC not stated on the page, inferred as 'no' (application period until 15.09.)",
    },
    {
        "candidate_field": "Cybersecurity",
        "scope": "Bavaria",
        "university": "Technische Hochschule Ingolstadt",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Cybersicherheit",
        "degree": "Bachelor",
        "nc_restricted": "yes",  # page: "Zulassungsbeschränkt: Ja"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.thi.de/informatik/studiengaenge/cybersicherheit-bsc/",
    },
    {
        "candidate_field": "Cybersecurity",
        "scope": "Bavaria",
        "university": "Hochschule Ansbach",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Datenschutz und IT-Sicherheit",
        "degree": "Bachelor",
        "nc_restricted": "no",  # page: "Zulassungsbeschränkung: keine"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.hs-ansbach.de/bachelor/datenschutz-und-it-sicherheit-1",
        "note": "related, not a dedicated Cybersecurity degree (data protection + IT security; Ansbach has no 'Cyber Security' bachelor)",
    },
    {
        "candidate_field": "Cybersecurity",
        "scope": "Bavaria",
        "university": "Technische Hochschule Würzburg-Schweinfurt (THWS)",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Informationssicherheit",
        "degree": "Bachelor",
        "nc_restricted": "no",  # page: no NC
        "start_year": 2023,
        "source_type": "verified_public_haw",
        "source_url": "https://www.thws.de/en/studies-at-thws/studying-at-thws/degree-programmes/information-security/",
        "retrieved_on": "2026-12-06",
    },
    {
        "candidate_field": "Data Science",
        "scope": "Bavaria",
        "university": "Technische Hochschule Ingolstadt",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Data Science in Technik und Wirtschaft",
        "degree": "Bachelor",
        "nc_restricted": "no",  # page: "Zulassungsbeschränkt: Nein"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.thi.de/studium/studienangebote/details/data-science-in-technik-und-wirtschaft-beng/",
        "note": "B.Eng.",
    },
    {
        "candidate_field": "Data Science",
        "scope": "Bavaria",
        "university": "OTH Regensburg",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": True,
        "program_name": "Künstliche Intelligenz und Data Science",
        "degree": "Bachelor",
        "nc_restricted": "yes",  # page: "Zulassung: Zulassungsbeschränkt"
        "start_year": 2020,      # page: "zum Wintersemester 2020/2021 gestartet"
        "source_type": "verified_public_haw",
        "source_url": "https://www.oth-regensburg.de/studiengang/kuenstliche-intelligenz-und-data-science-studieren-bachelor",
    },
    {
        "candidate_field": "Robotics",
        "scope": "Bavaria",
        "university": "Technische Hochschule Ingolstadt",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Robotik und autonome Systeme",
        "degree": "Bachelor",
        "nc_restricted": "no",  # page: "Zulassungsbeschränkt: Nein"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.thi.de/elektro-und-informationstechnik/studiengaenge/robotik-und-autonome-systeme-beng/",
    },
    {
        "candidate_field": "Robotics",
        "scope": "Bavaria",
        "university": "Technische Hochschule Würzburg-Schweinfurt (THWS)",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Robotik",  # page: "Studiengang: Robotik", "Sprache: Deutsch"
        "degree": "Bachelor",
        "nc_restricted": "no",  # page: "Zulassung: Ohne NC"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.thws.de/studium-an-der-thws/studieren/studiengaenge/robotik/",
    },
    {
        "candidate_field": "Informatik",
        "scope": "Bavaria",
        "university": "OTH Regensburg",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": True,
        "program_name": "Informatik",
        "degree": "Bachelor",
        "nc_restricted": "yes",  # page: "Zulassung: Zulassungsbeschränkt"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.oth-regensburg.de/studiengang/informatik-studieren-bachelor",
    },
    {
        "candidate_field": "Informatik",
        "scope": "Bavaria",
        "university": "Technische Hochschule Nürnberg Georg Simon Ohm",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Informatik",
        "degree": "Bachelor",
        "nc_restricted": "yes",  # page: "Zulassungsbeschränkung: Numerus Clausus"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.th-nuernberg.de/studiengang/informatik-bsc/",
    },
    {
        "candidate_field": "Games Engineering",
        "scope": "Bavaria",
        "university": "Hochschule Kempten",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Informatik - Game Engineering",
        "degree": "Bachelor",
        "nc_restricted": "no",  # page: "Zulassungsbeschränkung: nein"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.hs-kempten.de/informatik/bachelor/game-engineering",
    },
    {
        "candidate_field": "Games Engineering",
        "scope": "Bavaria",
        "university": "Hochschule Neu-Ulm",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": False,
        "program_name": "Game-Produktion und Management",
        "degree": "Bachelor",
        "nc_restricted": "no",  # page: "Der Studiengang ist zulassungsfrei"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.hnu.de/studium/studiengaenge/bachelorstudiengaenge/game-produktion-und-management-ba",
        "note": "B.A. (Bachelor of Arts): production and management focus, not an engineering degree - weak competitor",
    },
    {
        "candidate_field": "Medizininformatik",
        "scope": "Bavaria",
        "university": "OTH Regensburg",
        "university_type": "HAW",
        "is_private_or_distance": False,
        "is_oberpfalz": True,
        "program_name": "Medizinische Informatik",
        "degree": "Bachelor",
        "nc_restricted": "no",  # page: "Zulassung: Nicht zulassungsbeschränkt"
        "start_year": "",
        "source_type": "verified_public_haw",
        "source_url": "https://www.oth-regensburg.de/studiengang/medizinische-informatik-studieren-bachelor",
    },
    # Removed: TH Deggendorf "Angewandte Informatik / Medizininformatik" (th-deg.de/aif-b).
    # That page is "Angewandte Informatik/Infotronik" (B.Eng.) with the directions Embedded Systems,
    # Geoinformatik and Internet of Things - no Medizininformatik, so it is not a competitor here.
]


def check_robots(sample_path: str) -> bool:
    rp = RobotFileParser()
    rp.set_url(f"{BASE_URL}/robots.txt")
    try:
        rp.read()
        allowed = rp.can_fetch(USER_AGENT, f"{BASE_URL}{sample_path}")
        print(f"robots.txt allowed={allowed} for {BASE_URL}{sample_path}")
        return allowed
    except Exception as exc:
        print(f"Could not read robots.txt ({exc}); proceeding cautiously.")
        return True


def fetch_page(slugs: list[str], bavaria_only: bool) -> tuple[str, str, str, str, bool]:
    """Return (slug, url, html, retrieved_on, downloaded).

    retrieved_on = the day the page was downloaded (taken from the saved file's date).
    downloaded = True only if we really asked the website (then the caller waits before the next request).
    """
    scope = "bavaria" if bavaria_only else "germany"
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    for slug in slugs:
        path = f"/studium/{slug}/deutschland/bayern" if bavaria_only else f"/studium/{slug}/deutschland"
        url = f"{BASE_URL}{path}"
        saved = RAW_DIR / f"{slug}_{scope}.html"

        if saved.exists():
            print(f"  using saved copy: {saved.name}")
            day = date.fromtimestamp(saved.stat().st_mtime).isoformat()
            return slug, url, unescape(saved.read_text(encoding="utf-8")), day, False

        resp = requests.get(url, headers=HEADERS, timeout=30)
        if resp.status_code == 200:
            saved.write_text(resp.text, encoding="utf-8")
            print(f"  downloaded and saved: {saved.name}")
            return slug, url, unescape(resp.text), date.today().isoformat(), True
        time.sleep(1)
    return slugs[0], f"{BASE_URL}/studium/{slugs[0]}", "", date.today().isoformat(), True


def extract_count(html: str) -> tuple[int, str]:
    if not html:
        return 0, "Not found"
    title_m = re.search(r"<title>(.*?)</title>", html, flags=re.S | re.I)
    title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else ""
    count_m = re.search(r"(\d+)\s+(?:Bachelor-)?Studieng[äa]nge", title + " " + html[:5000])
    count = int(count_m.group(1)) if count_m else 0
    return count, title


def parse_program_slug(link_param: str) -> tuple[str, str, str, str]:
    clean_path = link_param.split("?")[0].removeprefix("/studieren/")
    clean_path = re.sub(r"[_-]\d+$", "", clean_path)
    sep = "_" if "_" in clean_path else "-"
    parts = [p for p in clean_path.split(sep) if p]

    deg_idx = next((i for i, p in enumerate(parts) if p.lower() in {"bachelor", "master"}), None)
    if deg_idx is not None:
        prog = " ".join(parts[:deg_idx])
        deg = parts[deg_idx].title()
        uni_parts = [p for p in parts[deg_idx + 1 :] if p.lower() not in {"fernstudium", "studium", "plus", "an", "der"}]
        uni = " ".join(uni_parts)
    else:
        prog = " ".join(parts)
        deg = "Bachelor"
        uni = ""

    if sep == "-":
        prog = prog.title()
        uni = uni.title()
    return prog.strip(), deg.strip(), uni.strip(), f"{BASE_URL}{link_param.split('?')[0]}"


def extract_bavaria_programs(html: str, field: str) -> list[dict]:
    if not html:
        return []

    matches = list(re.finditer(r'data-studiengang-list-link-param="(/studieren/[^"]+)"', html))
    seen = set()
    rows = []

    for m in matches:
        link_param = m.group(1)
        prog_name, degree, university, clean_url = parse_program_slug(link_param)
        if clean_url in seen:
            continue
        seen.add(clean_url)

        snippet = re.sub(r"<[^>]+>", " ", html[m.end() : m.end() + 1200])
        snippet = re.sub(r"\s+", " ", snippet)

        nc = (
            "yes"
            if re.search(r"\bNC\b|zulassungsbeschränkt|Eignungsprüfung", snippet, re.I)
            else ("no" if re.search(r"zulassungsfrei|kein NC", snippet, re.I) else "unknown")
        )
        combined = f"{university} {prog_name}".lower()
        is_haw = bool(re.search(r"hochschule|haw|th |fh |oth ", combined))
        is_oberpfalz = any(city in combined for city in OBERPFALZ_KEYWORDS)
        is_private_or_distance = any(k in combined for k in DISTANCE_PRIVATE_KEYWORDS)

        rows.append({
            "candidate_field": field,
            "scope": "Bavaria",
            "university": university,
            "university_type": "HAW" if is_haw else "Uni",
            "is_private_or_distance": is_private_or_distance,
            "is_oberpfalz": is_oberpfalz,
            "program_name": prog_name,
            "degree": degree,
            "nc_restricted": nc,
            "start_year": "",
            "source_type": "directory_scrape",
            "source_url": clean_url,
        })
    return rows


def main():
    if not check_robots("/studium/cyber-security/deutschland/bayern"):
        raise SystemExit("Blocked by robots.txt — switch to manual university website counts.")

    summary_rows = []
    program_rows = []

    for field, slugs in CANDIDATE_SLUGS.items():
        for bavaria in [False, True]:
            scope = "Bavaria" if bavaria else "Germany"
            print(f"Fetching {field} ({scope})...")
            used_slug, url, html, retrieved_on, downloaded = fetch_page(slugs, bavaria)
            count, title = extract_count(html)
            summary_rows.append({
                "candidate_field": field,
                "slug": used_slug,
                "scope": scope,
                "bachelor_count": count,
                "page_title": title,
                "source_url": url,
                "retrieved_on": retrieved_on,
            })
            if bavaria and html:
                for row in extract_bavaria_programs(html, field):
                    row["retrieved_on"] = retrieved_on
                    program_rows.append(row)
            if downloaded:
                time.sleep(WAIT_SECONDS)  # be polite: pause only after a real request

    for row in VERIFIED_PUBLIC_BAVARIA_HAWS:
        program_rows.append({"retrieved_on": VERIFIED_ON, **row})
    programs_df = pd.DataFrame(program_rows).drop_duplicates(
        subset=["candidate_field", "university", "program_name"], keep="last"
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(OUT_DIR / "competition_summary.csv", index=False, encoding="utf-8")
    programs_df.to_csv(OUT_DIR / "competition_programs.csv", index=False, encoding="utf-8")

    print("\nSaved data/processed/competition_summary.csv:")
    print(summary_df[["candidate_field", "scope", "bachelor_count"]].to_string(index=False))

    public_haw_df = programs_df[programs_df["source_type"] == "verified_public_haw"]
    print(f"\nVerified public Bavarian HAW programs ({len(public_haw_df)} rows):")
    print(
        public_haw_df[
            ["candidate_field", "university", "program_name", "nc_restricted", "start_year", "is_oberpfalz"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
