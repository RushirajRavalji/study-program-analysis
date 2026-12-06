"""Step 4b: count PUBLIC, on-campus Bachelor programmes in Bavaria per field.

Run from the project folder (after competition_analysis.py):  python src/competition_public.py

Why: the totals in competition_summary.csv mix public and private providers (e.g. 4 of 7 Games programmes
are private), so they cannot be compared fairly between fields.

How: studieren-studium.com shows only the first 10 programmes per page, and its "load more" address is
blocked by robots.txt. The pages per city are allowed and short, so we read those and put them together.
Private providers are removed (PRIVATE), programmes that closed are removed (CLOSED), and public
programmes that the directory misses are added by hand (ADDED), each with its own source.

One rule for every field (NAME_RULE): a programme counts only if the field is in its name. The directory itself
is too loose: its "Informatik" contains Cyber Security and Ingenieurpsychologie, its "Mechatronik" teacher
training. The rule is applied to all programmes found, whatever directory page they were on.
Second source: studis-online.de lists the same Cybersecurity and Robotik programmes (checked 2026-12-06),
except FAU Informatik/IT-Sicherheit, which is only in the first directory.

Output (data/processed/):
  competition_public.csv         one row per programme; "counted_as" = the field it counts for (empty = not counted)
  competition_public_counts.csv  public programmes per candidate (used by scoring.py)
"""

import re
import time
from html import unescape
from pathlib import Path

import pandas as pd
import requests

from benchmark_download import USER_AGENT, allowed_by_robots

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw" / "competition"
OUT_FILE = PROJECT_DIR / "data" / "processed" / "competition_public.csv"
BASE = "https://www.studieren-studium.com/studium"
WAIT_SECONDS = 3

FIELDS = {"Cybersecurity": "cyber-security", "Robotics": "mechatronik", "Games": "game-design",
          "Data Science": "data-science", "Informatik": "informatik", "Medizininformatik": "medizinische-informatik"}

# Private providers (checked by hand in the list of all universities found)
PRIVATE = r"FOM |IU |Macromedia|International School of Management|angewandtes Management|SRH|Büchner|AKAD" \
          r"|Bayerischen Wirtschaft|HDBW|Mediadesign|Wismar|DIPLOMA|Hamburger Fern|Euro-FH|Munich Business|accadis" \
          r"|Steinbeis|CBS|EU Business|Gisma|Fresenius|PFH|Allensbach|Design Akademie|SAE|Media University|ISM|VWA"

# (field, university, programme, reason / source)
CLOSED = [("Games", "Technische Universität München", "Informatik: Games Engineering",
           "no new students, https://www.cit.tum.de/cit/studium/studiengaenge/bachelor-informatik-games-engineering/")]
ADDED = [("Games", "Universität Würzburg", "Games Engineering",
          "https://www.daad.de/en/studying-in-germany/universities/all-degree-programmes/detail/university-of-wuerzburg-games-engineering-g2297166"),
         ("Games", "Technische Hochschule Augsburg", "Interaktive Medien (games only as a specialisation)",
          "https://www.tha.de/hochschule/fakultaet/gestaltung/studienangebot/interaktive-medien/"),
         ("Robotics", "Hochschule für angewandte Wissenschaften Kempten", "Robotik",
          "https://www.studis-online.de/studium/robotik/kempten-allgaeu/"),
         ("Robotics", "Technische Hochschule Deggendorf", "Elektromobilität, autonomes Fahren und mobile Robotik",
          "https://www.studis-online.de/studium/robotik/deggendorf/"),
         ("Robotics", "Technische Hochschule Augsburg", "Künstliche Intelligenz und Robotik",
          "https://idw-online.de/de/news872166")]

# candidate -> (the name must contain this, the name must not contain this)
NAME_RULE = {
    "Cybersecurity": (r"Sicherheit|sicherheit|Security", None),
    "Robotics": (r"Robot|robot", None),
    "Games": (r"^(Informatik.*)?Game", None),
    "Data Science": (r"Data,? Science", None),
    "Medizininformatik": (r"Medizin(ische )?[Ii]nformatik|Health Informatics", None),
    # general Informatik only: no specialisation that is its own field, no teacher training
    "Informatik": (r"^Informatik|Computer Science", r"Sicherheit|Game|Gymnasium|Realschule"),
}


def counted_as(name):
    name = name.replace("­", "")                         # soft hyphens in some names
    return next((c for c, (yes, no) in NAME_RULE.items()
                 if re.search(yes, name) and not (no and re.search(no, name))), "")

# The directory has no page for Energieinformatik. Another directory lists it only in Aachen, Bottrop, Juelich
# and Ulm, and a web search found no Bavarian Bachelor either (both checked 2026-12-06) -> 0.
NONE_FOUND = {"Energieinformatik": "https://www.studis-online.de/studium/energieinformatik/"}


def get_page(slug, city):
    saved = RAW_DIR / "cities" / f"{slug}_{city}.html"
    url = f"{BASE}/{slug}/deutschland/bayern/{city}"
    if not saved.exists():
        saved.parent.mkdir(parents=True, exist_ok=True)
        time.sleep(WAIT_SECONDS)
        r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=60)
        r.raise_for_status()
        saved.write_text(r.text, encoding="utf-8")
    return url, unescape(saved.read_text(encoding="utf-8"))


def programmes(html):
    """(programme, university, details) of every entry that is not distance learning."""
    blocks = re.split(r'data-action="click->studiengang-list#clickStudiengang"', html)[1:]
    for b in blocks:
        link = re.search(r'link-param="([^"]+)"', b).group(1)
        text = [re.sub(r"\s+", " ", t).strip() for t in re.sub(r"<[^>]+>", "|", b).split("|")]
        text = [t for t in text if t and not t.endswith('>') and "link-param" not in t]
        if "fernstudium" in link.lower() or any("Fernstudium" in t or t == "Online" for t in text[:12]):
            continue
        yield text[0], text[1], " ".join(text[2:5])


def main():
    if not allowed_by_robots(f"{BASE}/informatik/deutschland/bayern/amberg"):
        raise SystemExit("robots.txt does not allow the city pages")
    rows = []
    for field, slug in FIELDS.items():
        overview = unescape((RAW_DIR / f"{slug}_bavaria.html").read_text(encoding="utf-8"))
        total = int(re.search(r"<title>.*?(\d+) Studieng", overview, re.S).group(1))
        cities = sorted(set(re.findall(rf"/studium/{slug}/deutschland/bayern/([a-z0-9-]+)\"", overview)))
        found = {}
        for city in cities:
            url, html = get_page(slug, city)
            m = re.search(r"<title>.*?(\d+) Studieng", html, re.S)
            listed = list(programmes(html))
            if m and int(m.group(1)) > len({(p, u) for p, u, _ in listed}):
                print(f"  NOTE {slug}/{city}: page says {m.group(1)}, only {len(listed)} shown")
            for p, u, d in listed:
                found.setdefault((p, u), (url, d))
        print(f"  {field}: directory total {total}, found {len(found)}")
        for (p, u), (url, d) in found.items():
            status = "private" if re.search(PRIVATE, u) else "public"
            if any((field, u, p) == c[:3] for c in CLOSED):
                status = "closed"
            rows.append({"candidate": field, "university": u, "programme": p, "status": status, "source_url": url})
    rows += [{"candidate": f, "university": u, "programme": p, "status": "public", "source_url": src}
             for f, u, p, src in ADDED]
    df = pd.DataFrame(rows)
    df["counted_as"] = df["programme"].map(counted_as).where(df["status"] == "public", "")
    df = df.rename(columns={"candidate": "directory_field"})
    # a programme can be on two directory pages (e.g. Cyber Security also under Informatik): count it once
    df.loc[(df["counted_as"] != "") & df.duplicated(["university", "programme"]), "counted_as"] = ""
    df = df.sort_values(["directory_field", "status", "university", "programme"])
    df.to_csv(OUT_FILE, index=False, encoding="utf-8")
    print(df.groupby(["directory_field", "status"]).size().unstack(fill_value=0).to_string())

    counts = df[df["counted_as"] != ""].groupby("counted_as").size().rename_axis("candidate")
    counts = counts.reset_index(name="public_programmes")
    counts["source"] = "competition_public.csv"
    none = pd.DataFrame([{"candidate": c, "public_programmes": 0, "source": url} for c, url in NONE_FOUND.items()])
    pd.concat([counts, none]).to_csv(OUT_FILE.with_name("competition_public_counts.csv"), index=False, encoding="utf-8")


if __name__ == "__main__":
    main()
