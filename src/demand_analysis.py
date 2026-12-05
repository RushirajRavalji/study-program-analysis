"""Step 3b: student demand per candidate field, from the cleaned Destatis data.

Run from the project folder (after genesis_clean.py):  python src/demand_analysis.py

Question: in which fields does the number of first-year students grow, in Germany and in Bavaria,
and how big is the HAW (university of applied sciences, like OTH) part of it?

Important limits of the data (see also docs):
  - Destatis has NO separate subject for Cybersecurity, Data Science, KI or Games. These programmes are
    counted inside broader subjects (mostly "Informatik"). So every candidate is measured with a PROXY
    subject, and we say how good the proxy is (direct / partial / weak).
  - Only winter semesters (summer adds about 15-20 %). Fine for trends, too low for absolute numbers.
  - Much of the growth comes from international students. A German-taught bachelor at OTH mostly
    recruits German students, so we also show the change for German students only.
  - Some subject codes are new (e.g. Statistik exists only since 2020) - no growth value for them.
  - Bavaria WS 2025/26 is special: the G9 school reform meant almost no Abitur class in 2025.
    So trends end in WS 2024/25, and 2025 is shown separately.

Output (data/processed/):
  demand_by_candidate.csv    one row per candidate x region
  demand_subject_trends.csv  every subject (Germany): size and growth, to look for fields the AIs missed
"""

from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA = PROJECT_DIR / "data" / "processed"

LAST_NORMAL_YEAR = 2024   # WS 2024/25 - last winter before the Bavarian G9 gap
BASE_5Y, BASE_10Y = 2019, 2014

# candidate -> (Destatis subject codes, how well they measure the candidate, why)
PROXIES = {
    "Informatik":        (["SF079"], "direct", "the subject itself"),
    "Medizininformatik": (["SF247"], "direct", "the subject itself"),
    "Robotics":          (["SF380"], "partial", "robotics programmes are mostly counted as Mechatronik"),
    "Energieinformatik": (["SF310", "SF316"], "weak", "no own subject; Regenerative Energien + Elektronische Energietechnik"),
    "Data Science":      (["SF312"], "weak", "no own subject; many Data Science programmes are counted as Informatik or Statistik"),
    "Cybersecurity":     (["SF079"], "weak", "no own subject; counted inside Informatik"),
    "Games":             (["SF079", "SF121"], "weak", "no own subject; counted as Informatik or Medieninformatik"),
}

# The same subjects by name, as used in the HAW / Uni table (Destatis report 21311-13).
SUBJECT_NAMES = {
    "SF079": "Informatik", "SF247": "Medizinische Informatik", "SF380": "Mechatronik",
    "SF310": "Regenerative Energien", "SF316": "Elektronische Energietechnik", "SF312": "Statistik",
    "SF121": "Medieninformatik",
}


def pct_change(new, old):
    return round(100 * (new - old) / old, 1) if old else None


def series(df, codes, region, nationality="total"):
    """First-year students per winter semester for a list of subjects (summed)."""
    part = df[(df["subject_code"].isin(codes)) & (df["region"] == region) & (df["nationality"] == nationality)]
    return part.groupby("ws_year")["first_year_students"].sum()


def haw_share(types, codes):
    """Share of first-years at HAWs (Germany), WS 2025/26, for the given subjects."""
    names = [SUBJECT_NAMES[c] for c in codes]
    t = types[(types["subject"].isin(names)) & (types["ws_year"] == types["ws_year"].max())]
    haw = t.loc[t["university_type"] == "HAW", "first_year_students"].sum()
    total = t.loc[t["university_type"].isin(["HAW", "Uni", "Other"]), "first_year_students"].sum()
    total = total or t.loc[t["university_type"] == "Total", "first_year_students"].sum()
    return round(100 * haw / total, 1) if total else None


def demand_by_candidate(df, types):
    rows = []
    for cand, (codes, quality, why) in PROXIES.items():
        for region in ["Deutschland", "Bayern"]:
            s = series(df, codes, region)
            foreign = series(df, codes, region, "foreign")
            german = series(df, codes, region, "german")
            rows.append({
                "candidate": cand,
                "region": region,
                "proxy_subjects": " + ".join(f"{c} {SUBJECT_NAMES[c]}" for c in codes),
                "proxy_quality": quality,
                "proxy_note": why,
                f"first_years_{BASE_10Y}": s.get(BASE_10Y),
                f"first_years_{BASE_5Y}": s.get(BASE_5Y),
                f"first_years_{LAST_NORMAL_YEAR}": s.get(LAST_NORMAL_YEAR),
                "first_years_2025": s.get(2025),
                "change_5y_pct": pct_change(s.get(LAST_NORMAL_YEAR), s.get(BASE_5Y)),
                "change_10y_pct": pct_change(s.get(LAST_NORMAL_YEAR), s.get(BASE_10Y)),
                "change_2025_pct": pct_change(s.get(2025), s.get(LAST_NORMAL_YEAR)),
                # German students only: closer to the market of a German-taught bachelor at OTH
                "german_change_5y_pct": pct_change(german.get(LAST_NORMAL_YEAR), german.get(BASE_5Y)),
                "german_change_10y_pct": pct_change(german.get(LAST_NORMAL_YEAR), german.get(BASE_10Y)),
                "foreign_share_pct": round(100 * foreign.get(LAST_NORMAL_YEAR, 0) / s.get(LAST_NORMAL_YEAR), 1)
                if s.get(LAST_NORMAL_YEAR) else None,
                "haw_share_2025_pct": haw_share(types, codes) if region == "Deutschland" else None,
            })
    return pd.DataFrame(rows)


def subject_trends(df, min_size=500):
    """Every subject in Germany with at least `min_size` first-years in WS 2024/25, with its growth.
    A subject that did not exist in the base year (0 first-years) gets no growth value."""
    germany = df[df["region"] == "Deutschland"]

    def wide(nationality):
        part = germany[germany["nationality"] == nationality]
        return part.pivot_table(index=["subject_code", "subject"], columns="ws_year",
                                values="first_year_students", aggfunc="sum")

    total, german = wide("total"), wide("german")
    out = pd.DataFrame({
        f"first_years_{LAST_NORMAL_YEAR}": total[LAST_NORMAL_YEAR],
        "first_years_2025": total[2025],
        "change_5y_pct": [pct_change(n, o) for n, o in zip(total[LAST_NORMAL_YEAR], total[BASE_5Y])],
        "change_10y_pct": [pct_change(n, o) for n, o in zip(total[LAST_NORMAL_YEAR], total[BASE_10Y])],
        "german_change_5y_pct": [pct_change(n, o) for n, o in zip(german[LAST_NORMAL_YEAR], german[BASE_5Y])],
        "foreign_share_pct": (100 * (total[LAST_NORMAL_YEAR] - german[LAST_NORMAL_YEAR])
                              / total[LAST_NORMAL_YEAR]).round(1),
    }).reset_index()
    out = out[(out[f"first_years_{LAST_NORMAL_YEAR}"] >= min_size)
              & ~out["subject_code"].isna() & (out["subject_code"] != "")]
    return out.sort_values("change_5y_pct", ascending=False)


if __name__ == "__main__":
    df = pd.read_csv(DATA / "first_year_by_subject.csv")
    types = pd.read_csv(DATA / "first_year_by_type_subject.csv")

    by_cand = demand_by_candidate(df, types)
    trends = subject_trends(df)
    by_cand.to_csv(DATA / "demand_by_candidate.csv", index=False, encoding="utf-8")
    trends.to_csv(DATA / "demand_subject_trends.csv", index=False, encoding="utf-8")

    cols = ["candidate", "region", "proxy_quality", f"first_years_{LAST_NORMAL_YEAR}",
            "change_5y_pct", "german_change_5y_pct", "change_2025_pct", "foreign_share_pct", "haw_share_2025_pct"]
    print(by_cand[cols].to_string(index=False))
    print(f"\n  saved demand_by_candidate.csv ({len(by_cand)} rows), demand_subject_trends.csv ({len(trends)} rows)")
