"""Turn the raw Destatis downloads into clean tables for the analysis (Step 3).

Run from the project folder (after genesis_download.py):  python src/genesis_clean.py

Input:  data/raw/genesis/*.csv and data/raw/destatis_reports/*.xlsx
Output (data/processed/, committed to git):
  first_year_by_subject.csv      region x winter semester x subject x nationality (GENESIS, 1998-today)
  first_year_by_type_subject.csv university type x subject, WS 2022/23-2025/26 (Destatis reports)
  summer_share_by_type.csv       how many first-year students start in summer, by university type
  summer_share_by_group.csv      the same by subject group (Germany)

All counts are "Studienanfaenger im 1. Hochschulsemester" (students in their very first semester
at any German university). We checked this: GENESIS 21311-0012 Informatik WS 2025/26 = 21,428 =
column "Anfaenger_1HS" in report table 21311-13.
"""

from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
OUT_DIR = PROJECT_DIR / "data" / "processed"

COUNT = "Studierende_Anfaenger_1HS_insgesamt"  # report column: first-year students, all


def to_number(series):
    """Destatis writes '-' for 'nothing' (= 0). Anything else that is not a number becomes empty."""
    return pd.to_numeric(series.replace("-", "0"), errors="coerce")


def winter_label(year):
    """2025 -> 'WS 2025/26'."""
    return f"WS {year}/{(year + 1) % 100:02d}"


# ---------------------------------------------------------------- 1. GENESIS tables

def clean_genesis():
    files = sorted((RAW_DIR / "genesis").glob("*.csv"))
    if not files:
        raise SystemExit("No raw GENESIS files. Run: python src/genesis_download.py")
    raw = pd.concat([pd.read_csv(f, sep=";", dtype=str) for f in files], ignore_index=True)

    # The flat CSV has generic column names (1_variable..., 2_variable...). We give them real names.
    # 1 = region, 2 = nationality, 3 = sex, 4 = subject. An empty code means "Insgesamt" (total).
    df = pd.DataFrame({
        "region": raw["1_variable_attribute_label"],              # Deutschland / Bayern
        "ws_year": raw["time"].str[:4].astype(int),                 # "2025-10P6M" -> 2025
        "subject_code": raw["4_variable_attribute_code"],
        "subject": raw["4_variable_attribute_label"],
        "nationality": raw["2_variable_attribute_code"].map({"NATD": "german", "NATA": "foreign"}).fillna("total"),
        "sex_code": raw["3_variable_attribute_code"],
        "first_year_students": to_number(raw["value"]),
    })

    # We keep only "both sexes" to keep the file small; sex is not part of our question.
    df = df[df["sex_code"].isna()].drop(columns="sex_code")
    df.insert(2, "semester", df["ws_year"].map(winter_label))

    df = df.sort_values(["region", "subject_code", "nationality", "ws_year"])
    check_no_duplicates(df, ["region", "ws_year", "subject_code", "nationality"])
    return df


# ---------------------------------------------------------------- 2. Destatis reports

def university_type(label):
    """The labels change between years ('Fachhochschulen (ohne VerwFH)' vs. the long form,
    'Insgesamt' vs. 'insgesamt'), so we map them to short, stable names."""
    text = str(label).lower()
    if text.startswith("universit"):
        return "Uni"
    if text.startswith("fachhochschulen"):
        return "HAW"  # Fachhochschule = Hochschule fuer angewandte Wissenschaften (like OTH)
    if "insgesamt" in text:
        return "Total"
    return "Other"  # Paedagogische/Theologische/Kunst-/Verwaltungs-Hochschulen


def region_name(label):
    return "Deutschland" if label in ("Zusammen", "Insgesamt", "Deutschland") else label


def read_report_sheet(file, table):
    df = pd.read_excel(file, sheet_name=f"csv-21311-{table}")
    df["ws_year"] = df["Berichtszeitraum"].str[-4:].astype(int)  # "WS2025" or "SJ2025" -> 2025
    if "Hochschulart" in df.columns:
        df["university_type"] = df["Hochschulart"].map(university_type)
    return df


def report_files():
    files = sorted((RAW_DIR / "destatis_reports").glob("*.xlsx"))
    if not files:
        raise SystemExit("No Destatis reports. Run: python src/genesis_download.py")
    return files


def clean_type_subject():
    """Table 21311-13: university type x subject group x study area x subject (one winter semester per file)."""
    parts = []
    for file in report_files():
        t = read_report_sheet(file, "13")
        t = t[t["university_type"].isin(["Uni", "HAW", "Total"])]
        parts.append(pd.DataFrame({
            "ws_year": t["ws_year"],
            "semester": t["ws_year"].map(winter_label),
            "university_type": t["university_type"],
            "subject_group": t["Faechergruppe"],
            "study_area": t["Studienbereich"],
            "subject": t["Studienfach_1"],                       # "Zusammen" = sum of the study area
            "first_year_students": to_number(t[COUNT].astype(str)),
            "first_year_german": to_number(t["Studierende_Anfaenger_1HS_Deutsche_insgesamt"].astype(str)),
            "first_year_foreign": to_number(t["Studierende_Anfaenger_1HS_Auslaender_insgesamt"].astype(str)),
        }))
    df = pd.concat(parts, ignore_index=True)
    check_no_duplicates(df, ["ws_year", "university_type", "subject_group", "study_area", "subject"])
    return df


def summer_share_by_type():
    """Table 21311-02 = winter semester only, 21311-03 = Studienjahr (summer semester + following winter).
    Their difference is the number of students who start in the summer semester."""
    parts = []
    for file in report_files():
        winter = read_report_sheet(file, "02")
        year = read_report_sheet(file, "03")
        for d in (winter, year):
            d["region"] = d["Land"].map(region_name)
        keys = ["ws_year", "university_type", "region"]
        winter = winter[winter["university_type"] != "Other"].groupby(keys)[COUNT].sum()
        year = year[year["university_type"] != "Other"].groupby(keys)[COUNT].sum()
        parts.append(pd.DataFrame({"winter_only": winter, "study_year": year}).reset_index())
    df = pd.concat(parts, ignore_index=True)
    return add_share(df[df["region"].isin(["Deutschland", "Bayern"])])


def summer_share_by_group():
    """Table 21311-04 = Studienjahr by subject group (Germany). Winter numbers come from table 21311-13."""
    parts = []
    for file in report_files():
        year = read_report_sheet(file, "04")
        year = year[year["Studienbereich"] == "Zusammen"].groupby(["ws_year", "Faechergruppe"])[COUNT].sum()
        winter = read_report_sheet(file, "13")
        winter = winter[(winter["university_type"] == "Total") & (winter["Studienbereich"] == "Zusammen")]
        winter = winter.groupby(["ws_year", "Faechergruppe"])[COUNT].sum()
        both = pd.DataFrame({"winter_only": winter, "study_year": year}).dropna().reset_index()
        parts.append(both.rename(columns={"Faechergruppe": "subject_group"}))
    return add_share(pd.concat(parts, ignore_index=True))


def add_share(df):
    df["summer_start"] = df["study_year"] - df["winter_only"]
    df["summer_share_pct"] = (100 * df["summer_start"] / df["study_year"]).round(1)
    df["note"] = "study year = summer semester " + df["ws_year"].astype(str) + " + " + df["ws_year"].map(winter_label)
    return df


# ---------------------------------------------------------------- helpers and main

def check_no_duplicates(df, keys):
    """Safety check: every combination of keys must appear only once."""
    dupes = df.duplicated(subset=keys).sum()
    if dupes:
        raise ValueError(f"{dupes} duplicate rows for {keys} - check the raw files")


def save(df, name):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    df.to_csv(path, index=False, encoding="utf-8")
    print(f"  saved {name}: {len(df)} rows")


if __name__ == "__main__":
    save(clean_genesis(), "first_year_by_subject.csv")
    save(clean_type_subject(), "first_year_by_type_subject.csv")
    save(summer_share_by_type(), "summer_share_by_type.csv")
    save(summer_share_by_group(), "summer_share_by_group.csv")
    print("Done.")
