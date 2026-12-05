"""Step 2b (part 2): read the module names out of the benchmark PDFs.

Run from the project folder (after benchmark_download.py):  python src/benchmark_modules.py

Every university writes its module handbook differently, so there is one small reader per layout.
We only read module NAMES (and whether a module is compulsory or elective, where the PDF says so).
Lecturer names in the handbooks are never read.

Output: data/processed/benchmark_modules.csv
"""

import re
from pathlib import Path

import pandas as pd
import pymupdf

from benchmark_download import BENCHMARKS, OUT_DIR as PDF_DIR

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUT_FILE = PROJECT_DIR / "data" / "processed" / "benchmark_modules.csv"


def pdf_lines(key):
    """All non-empty text lines of a PDF, in reading order.
    Non-breaking spaces become normal spaces; invisible soft hyphens become '-' ('Mess-' + 'und')."""
    with pymupdf.open(PDF_DIR / f"{key}.pdf") as doc:
        return [l.replace("\xa0", " ").replace("­", "-").strip()
                for page in doc for l in page.get_text().splitlines() if l.strip()]


def clean_name(name):
    """'8_Medizinische Dokumentation (Medical Documentation)' -> 'Medizinische Dokumentation'."""
    name = re.sub(r"^\d+_", "", name)            # leading number like "8_"
    name = re.sub(r"^([A-Z]{1,3}_)+", "", name)  # leading codes like "I_IW_IT_"
    name = re.sub(r"\s*\(.*$", "", name)         # English name in brackets (may be cut off)
    return re.sub(r"\s+", " ", name).strip()


# ---------------------------------------------------------------- one reader per layout

def read_thi_handbook(key):
    """THI module handbooks: the module name is the line just before 'Modulkuerzel'.
    Section headings like 'Allgemeine Pflichtmodule' / 'Wahlpflichtmodule' tell the module type."""
    lines = pdf_lines(key)
    rows, section = [], ""
    for i, line in enumerate(lines):
        low = line.lower()
        if "modul" in low and len(line) < 60 and ("pflicht" in low or "wahl" in low):
            section = "elective" if "wahl" in low else "compulsory"
        if line.startswith("Modulkürzel"):
            rows.append((clean_name(lines[i - 1]), section))
    return rows


def read_othr_handbook(key):
    """OTH Regensburg: name follows 'Modulbezeichnung (ggf. englische Bezeichnung)' and 'Modul-KzBez. oder Nr.'.
    The field 'Modultyp' (a few lines later) has the value 'Pflicht', 'Wahlpflicht' or
    'Schwerpunkt' + 'Pflichtmodul' (compulsory only inside one specialisation track)."""
    lines = pdf_lines(key)
    rows = []
    for i, line in enumerate(lines):
        if line.startswith("Modulbezeichnung (ggf. englische Bezeichnung)") and lines[i + 1].startswith("Modul-KzBez"):
            window = lines[i:i + 30]
            if "Wahlpflicht" in window:
                kind = "elective"
            elif "Schwerpunkt" in window:
                kind = "specialisation"
            elif "Pflicht" in window:
                kind = "compulsory"
            else:
                kind = ""
            rows.append((clean_name(lines[i + 2]), kind))
    return rows


def read_hrw_handbook(key):
    """HS Ruhr West: the line after 'Modulname' (German name; the English one follows 'Modulname englisch').
    Headings 'Pflichtmodule 3. Semester' / 'Wahlmodule' come before each group of modules."""
    lines = pdf_lines(key)
    rows, section = [], ""
    for i, line in enumerate(lines):
        if re.fullmatch(r"Pflichtmodule \d\. Semester", line):
            section = "compulsory"
        elif line == "Wahlmodule":
            section = "elective"
        elif line == "Modulname":
            rows.append((clean_name(lines[i + 1]), section))
    return rows


def read_kempten_toc(key):
    """HS Kempten: the PDF has bookmarks 'GEB1101 Lineare Algebra ...'.
    GEB1xxx = compulsory, GEB2xxx = elective, higher numbers = practical semester / thesis."""
    with pymupdf.open(PDF_DIR / f"{key}.pdf") as doc:
        toc = doc.get_toc()
    rows = []
    for level, title, _ in toc:
        m = re.match(r"GEB(\d)\S*\s+(.+)", title)
        if level == 2 and m:
            kind = {"1": "compulsory", "2": "elective"}.get(m.group(1), "")
            rows.append((clean_name(m.group(2)), kind))
    return rows


TEACHING_FORMS = {"SU", "PR", "Ü", "SU/Ü", "S", "SU/PR", "Ü/PR", "SU/S", "PA", "Lfd."}


def read_thi_spo_table(key):
    """THI study regulation (SPO) annex: a table. A module row is a number ('12') followed by the name.
    Sub-rows ('12.1', '12.2') repeat the name or add 'Praktikum ...' and are skipped.
    All modules in this table are compulsory; electives are only a placeholder row."""
    lines = pdf_lines(key)
    rows = []
    for i in range(len(lines) - 2):
        number, name = lines[i], lines[i + 1]
        if not re.fullmatch(r"\d{1,2}", number) or name in TEACHING_FORMS:
            continue
        if not re.search(r"[a-zäöü]{3}", name):            # codes like "PRJ", numbers
            continue
        if name.startswith(("Seite", "Summe", "LN", "schrP", "Anlage", "Theoretische Studiensemester")):
            continue
        if name.endswith((" der", " des", " und")):        # name is cut over two lines
            name = f"{name} {lines[i + 2]}"
        kind = "elective" if "Wahlpflicht" in name else "compulsory"
        rows.append((clean_name(name), kind))
    return rows


READERS = {
    "cybersecurity_thi": read_thi_handbook,
    "datascience_thi": read_thi_handbook,
    "informatik_othr": read_othr_handbook,
    "medinf_othr": read_othr_handbook,
    "energyinf_hrw": read_hrw_handbook,
    "games_kempten": read_kempten_toc,
    "robotics_thi": read_thi_spo_table,
}


if __name__ == "__main__":
    all_rows = []
    for key, (candidate, university, programme, document, url) in BENCHMARKS.items():
        if not (PDF_DIR / f"{key}.pdf").exists():
            raise SystemExit(f"Missing {key}.pdf - run: python src/benchmark_download.py")
        modules = READERS[key](key)
        for name, kind in modules:
            all_rows.append({
                "candidate": candidate, "benchmark_university": university, "benchmark_programme": programme,
                "module_name": name, "module_type": kind, "document": document, "source_url": url,
            })
        print(f"  {key}: {len(modules)} modules")

    df = pd.DataFrame(all_rows).drop_duplicates(subset=["candidate", "module_name"])
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_FILE, index=False, encoding="utf-8")
    print(f"  saved {OUT_FILE.name}: {len(df)} rows")
