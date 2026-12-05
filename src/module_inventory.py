"""Step 2: list which modules (courses) the EMI faculty already teaches.

Run from the project folder:  python src/module_inventory.py

Input:  the EMI timetable PDFs in data/raw/ (Stundenplan_Semestergruppen_*.pdf).
        They are internal and contain lecturer names, so they are NEVER committed (git ignores data/raw/).
Output (data/processed/, safe to commit - no lecturer names, no rooms, no times):
  modules_by_group.csv  one row per module per class group and term (e.g. "EI 3", WS 2026/27)
  modules.csv           one row per module, with the programmes that use it

How the PDF is built: every class group has two pages.
  1. a timetable grid (times, rooms, lecturers)  -> we SKIP this page completely
  2. a "Faecher" list: short code -> full module name -> this is the only page we read
"""

import re
from pathlib import Path

import pandas as pd
import pymupdf

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
OUT_DIR = PROJECT_DIR / "data" / "processed"

# Group prefix in the timetable -> study programme (names as in baseline/prompt.md).
# All mappings confirmed by the team (2026-12-05). "MAI BC" = same Master; "BC" probably a bridge course.
PROGRAMMES = {
    "EI":  ("Elektro- und Informationstechnik", "Bachelor"),
    "GI":  ("Geoinformatik und Landmanagement", "Bachelor"),
    "LM":  ("Geoinformatik und Landmanagement", "Bachelor"),
    "II":  ("Industrie-4.0-Informatik", "Bachelor"),
    "MI":  ("Medieninformatik", "Bachelor"),
    "MT":  ("Medienproduktion und Medientechnik", "Bachelor"),
    "KI":  ("Künstliche Intelligenz", "Bachelor"),
    "IK":  ("KI international", "Bachelor"),
    "IPE": ("Ingenieurpädagogik", "Bachelor"),
    "DD":  ("Digital Design", "Bachelor"),
    "IA":  ("IT und Automation", "Master"),
    "MKI": ("Künstliche Intelligenz", "Master"),
    "MAI": ("AI for Industrial Applications", "Master"),
    "MP":  ("Medientechnik und Medienproduktion", "Master"),
    "EDU": ("Educational Technology", "Master"),
}

# Endings that only say HOW a module is taught. We remove them to get the module itself,
# e.g. "ET2_VL" and "ET2_Pr" both belong to module "ET2".
CODE_SUFFIX = re.compile(r"(_(VL|Pr|Ue|Ü|Sem|Tut|Z|P|V|S|Lab))+$", re.I)
NAME_SUFFIX = re.compile(r"\s*\((Vorlesung|Praktikum|Übung|Zusatzübung|Seminar|Tutorium|Labor)\)\s*$", re.I)
# Timetable entries that are not a module (only a time slot). Checked by hand.
NOT_MODULES = {"BLOCK"}  # "Blockveranstaltung" = block session placeholder
TEACHING_TYPE = {"VL": "lecture", "PR": "lab", "UE": "exercise", "Ü": "exercise", "Z": "extra exercise"}


def term_label(page_text):
    """'Stundenplan Sommersemester 2026' -> 'SS 2026'; 'Wintersemester 2026/27' -> 'WS 2026/27'."""
    m = re.search(r"Stundenplan (Sommer|Winter)semester (\d{4}(?:/\d{2})?)", page_text)
    return ("SS " if m.group(1) == "Sommer" else "WS ") + m.group(2)


def split_group(group):
    """'EI 3' -> ('EI', 3, '');  'GI 4 - LM' -> ('GI', 4, 'LM');  'MAI BC' -> ('MAI', None, 'BC');  'IK6' -> ('IK', 6, '')."""
    m = re.match(r"([A-Z]+)[\s_]*(\d+)?\s*(?:-\s*)?(\w+)?$", group.strip())
    prefix, number, extra = m.group(1), m.group(2), m.group(3) or ""
    return prefix, int(number) if number else None, extra


def read_legend(lines):
    """Read the 'Faecher' list: pairs of (code, full name).

    Usually the code and the name are on two lines. Sometimes the PDF puts both on one line
    ("MFI1_Ue_Z Mathematik ..."). A code never contains a space, a name usually does.
    """
    # The header is either two lines ("Name", "Langname") or one line ("Name Langname").
    start = next(i for i, l in enumerate(lines) if l in ("Langname", "Name Langname")) + 1
    pairs, code = [], None
    for line in lines[start:]:
        if line.startswith("Seite"):
            break
        if code is None:
            first, _, rest = line.partition(" ")
            if rest and not rest.isdigit():  # code and name on one line ("PK 2" is a code with a space)
                pairs.append((first, rest.strip()))
            else:
                code = line
        else:
            pairs.append((code, line))
            code = None
    return pairs


def teaching_type(code):
    last = code.rsplit("_", 1)[-1].upper() if "_" in code else ""
    return TEACHING_TYPE.get(last, "")


def read_pdf(path):
    rows = []
    with pymupdf.open(path) as doc:
        for page in doc:
            text = page.get_text()
            lines = [l.strip() for l in text.splitlines() if l.strip()]
            if "Fächer" not in lines:
                continue                   # timetable grid page: contains lecturer names -> skip
            untis = next(i for i, l in enumerate(lines) if l.startswith("Untis"))
            group = lines[untis + 2]       # line after "Untis 20xx" and the print date
            prefix, semester_no, extra = split_group(group)
            programme, level = PROGRAMMES.get(prefix, ("UNKNOWN", ""))
            for code, name in read_legend(lines):
                rows.append({
                    "term": term_label(text),
                    "group": group,
                    "programme": programme,
                    "level": level,
                    "semester_no": semester_no,
                    "group_extra": extra,  # e.g. "LM" / "GI" specialisation, "BC"
                    "code": code,
                    "name": name,
                    "module_code": CODE_SUFFIX.sub("", code),
                    "module_name": NAME_SUFFIX.sub("", name),
                    "teaching_type": teaching_type(code),
                })
    return rows


def build_module_list(df):
    """One row per module: how many groups use it and in which programmes.

    We group by the module NAME, because the same module sometimes has different codes
    in different programmes (e.g. "Computer Vision" = CV and CVI).
    """
    modules = df.groupby("module_name").agg(
        module_codes=("module_code", lambda s: "; ".join(sorted(set(s)))),
        programmes=("programme", lambda s: "; ".join(sorted(set(s)))),
        n_programmes=("programme", "nunique"),
        levels=("level", lambda s: "; ".join(sorted(set(s)))),
        terms=("term", lambda s: "; ".join(sorted(set(s)))),
        n_groups=("group", "nunique"),
    ).reset_index()
    return modules.sort_values(["n_programmes", "module_name"], ascending=[False, True])


if __name__ == "__main__":
    files = sorted(RAW_DIR.glob("Stundenplan_Semestergruppen_*.pdf"))
    if not files:
        raise SystemExit("No timetable PDFs in data/raw/ (Stundenplan_Semestergruppen_*.pdf).")

    rows = []
    for f in files:
        part = read_pdf(f)
        print(f"  {f.name}: {len(part)} module entries")
        rows.extend(part)

    by_group = pd.DataFrame(rows).drop_duplicates()
    by_group = by_group[~by_group["module_code"].isin(NOT_MODULES)]
    unknown = by_group.loc[by_group["programme"] == "UNKNOWN", "group"].unique()
    if len(unknown):
        print("  WARNING: groups without a programme:", list(unknown))

    modules = build_module_list(by_group)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    by_group.to_csv(OUT_DIR / "modules_by_group.csv", index=False, encoding="utf-8")
    modules.to_csv(OUT_DIR / "modules.csv", index=False, encoding="utf-8")
    print(f"  saved modules_by_group.csv: {len(by_group)} rows")
    print(f"  saved modules.csv: {len(modules)} modules")
