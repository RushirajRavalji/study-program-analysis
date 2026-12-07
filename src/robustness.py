"""Step 6b: does the ranking survive other reasonable choices?

Run from the project folder (after scoring.py):  python src/robustness.py

Every test changes ONE thing in the data and computes the total again (equal weights, rank scores).
Weight tests are in scores_sensitivity.csv.

Output: data/processed/robustness.csv   rank of every candidate per test
"""

import pandas as pd

from scoring import DATA, NOT_NEW, PROJECT_DIR, criterion_scores, rank_score, raw_values, total

TREND, NC, COMP = "german_change_5y_pct", "nc_share_pct", "bavaria_public_programmes"


def real_programme_size():
    """Size of a programme compared with Informatik at the SAME university (median per candidate).
    Same location and reputation, so the difference comes from the field. Only 1-4 universities per candidate!"""
    df = pd.read_csv(PROJECT_DIR / "data" / "manual" / "programme_intake.csv", sep=";")
    return (df["value"] / df["informatik_same_university"]).groupby(df["candidate"]).median()


def variants(raw):
    yield "base", raw
    demand = pd.read_csv(DATA / "demand_by_candidate.csv")
    demand = demand[demand["region"] == "Deutschland"].set_index("candidate")
    yield "all first-years, not only German", raw.assign(**{TREND: demand["change_5y_pct"].where(raw[TREND].notna())})
    yield "without NC data", raw.assign(**{NC: float("nan")})
    yield "demand = real programme size", raw.assign(**{TREND: real_programme_size(), NC: float("nan")})
    loose = pd.read_csv(DATA / "competition_public.csv").query("status == 'public'").groupby("directory_field").size()
    yield "competition = all public directory entries", raw.assign(**{COMP: loose.reindex(raw.index).fillna(0)})
    no_energy = raw.copy()
    no_energy.loc["Energieinformatik", COMP] = float("nan")
    yield "no competition value for Energieinformatik", no_energy
    no_games = raw.copy()
    no_games.loc["Games", TREND] = float("nan")
    yield "no borrowed trend for Games", no_games
    yield "no borrowed trend for Cybersecurity, Games", raw.assign(
        **{TREND: raw[TREND].drop(["Cybersecurity", "Games"])})


def ranking(data, module_points=False):
    scores = criterion_scores(data).dropna(axis=1, how="all")
    if module_points:                     # old method (until 07.12.2026): more reusable modules = more points
        scores["fit"] = rank_score(data["module_fit_pct"])
    return total(scores, {c: 1 for c in scores}).rank(ascending=False, method="min").astype("Int64")


if __name__ == "__main__":
    everything = raw_values()
    new = everything.drop(index=NOT_NEW)
    ranks = {name: ranking(data) for name, data in variants(new)}
    ranks["with Informatik in the ranking"] = ranking(everything)
    ranks["old method: points for module reuse"] = ranking(new, module_points=True)
    ranks["old method, with Informatik"] = ranking(everything, module_points=True)
    out = pd.DataFrame(ranks).T[list(everything.index)].rename_axis("test")
    out.to_csv(DATA / "robustness.csv", encoding="utf-8")
    print(out.to_string())
    print("\n  programme size compared with Informatik at the same university:")
    print(real_programme_size().round(2).to_string())
