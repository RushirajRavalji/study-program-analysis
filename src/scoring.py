"""Step 6: score the new candidate programmes on the data from Steps 2-5.

Run from the project folder (after the scripts of Steps 2-5):  python src/scoring.py

Three criteria, equal weight (one third each):
  demand       Step 3  Are students interested?
                       a) change of GERMAN first-years 2019 -> 2024 in the proxy subject (Destatis)
                       b) share of the benchmark programmes in Bavaria that have an NC (more applicants than places)
                       demand = average of a) and b) (only the parts that exist for a candidate)
  jobs         Step 5  Do graduates find jobs?  -> read from data/processed/job_market.csv (see JOB_FILE)
  competition  Step 4  How many PUBLIC, on-campus Bachelor programmes in Bavaria already exist? Fewer = better.
                       Only programmes with the field in their name (competition_public.py).

Module reuse is a CHECK, not points (changed 07.12.2026): the official project text says that reusing approx.
40-80 % of existing EMI courses is fine, so 79 % is not better than 64 %. See reuse_check().

Informatik is not ranked (changed 07.12.2026): the task asks for a NEW programme, and EMI already has several
Informatik programmes. It stays in the data as a comparison; robustness.py tests the ranking with it.

Scoring by RANK, not by raw value: the best candidate gets 100, the worst 0, the rest in between
(ties share a rank). Reason: the raw values have very different sizes (e.g. 16 Data Science programmes vs.
3 Games programmes) and one extreme value would squeeze all others together.
A missing value is NOT guessed: that criterion is left out for that candidate, and the column
"criteria_used" shows it.

Sensitivity check: the total is computed again with other weights (one criterion doubled, or left out).
If a candidate wins in (almost) all versions, the result does not depend on our choice of weights.
Ranks also hide distances (3 vs. 4 programmes counts as much as 5 vs. 16). So the column "equal, real distances"
repeats the equal-weight version with min-max scores: best = 100, worst = 0, the rest by their real distance.

Output (data/processed/):
  scores.csv              one row per candidate: raw values, criterion scores, total, rank
  scores_sensitivity.csv  rank of every candidate under every weight version
"""

from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA = PROJECT_DIR / "data" / "processed"

CANDIDATES = ["Cybersecurity", "Robotics", "Games", "Data Science", "Informatik", "Medizininformatik",
              "Energieinformatik"]
# Names used in the Step 4 files -> our candidate names
COMPETITION_NAMES = {"Robotics (proxy: Mechatronik)": "Robotics", "Games Engineering": "Games"}

# Step 5 (teammate) should save this file. Needed columns:
#   candidate  (one of CANDIDATES)
#   jobs_value (a number, HIGHER = better job market, e.g. job ads per 100 first-years)
#   source     (where the number comes from)
JOB_FILE = DATA / "job_market.csv"

WEIGHTS = {"demand": 1 / 3, "jobs": 1 / 3, "competition": 1 / 3}

NOT_NEW = ["Informatik"]                  # shown in the data, but not ranked
REUSE_MIN, REUSE_MAX = 40, 80             # official project text: "approx. 40%-80%"
REUSE_TOLERANCE = 5                       # our reading of "approx."


def reuse_check(pct):
    """Does the share of reusable EMI modules match the official rule?"""
    if REUSE_MIN <= pct <= REUSE_MAX:
        return "ok"
    if REUSE_MIN - REUSE_TOLERANCE <= pct <= REUSE_MAX + REUSE_TOLERANCE:
        return "borderline"
    return "outside"


def rank_score(values, higher_is_better=True):
    """Best value -> 100, worst -> 0, evenly spaced by rank. Missing values stay missing."""
    ranks = values.rank(ascending=higher_is_better, method="average")   # 1 = worst
    n = values.notna().sum()
    return (100 * (ranks - 1) / (n - 1)).round(1) if n > 1 else ranks * 0 + 50


def distance_score(values, higher_is_better=True):
    """Min-max: best value -> 100, worst -> 0, the rest by real distance. Only used as a test."""
    share = 100 * (values - values.min()) / (values.max() - values.min())
    return (share if higher_is_better else 100 - share).round(1)


def raw_values():
    """One row per candidate with the raw numbers from Steps 2-5."""
    demand = pd.read_csv(DATA / "demand_by_candidate.csv")
    demand = demand[demand["region"] == "Deutschland"].set_index("candidate")

    comp = pd.read_csv(DATA / "competition_programs.csv")
    comp["candidate"] = comp["candidate_field"].replace(COMPETITION_NAMES)
    verified = comp[comp["source_type"] == "verified_public_haw"]
    nc_share = verified.groupby("candidate")["nc_restricted"].apply(lambda s: round(100 * (s == "yes").mean()))

    public = pd.read_csv(DATA / "competition_public_counts.csv").set_index("candidate")["public_programmes"]
    fit = pd.read_csv(DATA / "module_fit.csv").set_index("candidate")["fit_pct"]

    df = pd.DataFrame(index=pd.Index(CANDIDATES, name="candidate"))
    df["german_change_5y_pct"] = demand["german_change_5y_pct"]
    df["proxy_quality"] = demand["proxy_quality"]
    df["nc_share_pct"] = nc_share
    df["bavaria_public_programmes"] = public
    df["module_fit_pct"] = fit
    if JOB_FILE.exists():
        jobs = pd.read_csv(JOB_FILE).set_index("candidate")
        df["jobs_value"] = jobs["jobs_value"]
    else:
        df["jobs_value"] = float("nan")
    return df


def criterion_scores(raw, score=rank_score):
    s = pd.DataFrame(index=raw.index)
    trend = score(raw["german_change_5y_pct"])
    nc = score(raw["nc_share_pct"])
    s["demand"] = pd.concat([trend, nc], axis=1).mean(axis=1).round(1)   # mean of the parts that exist
    s["jobs"] = score(raw["jobs_value"])
    s["competition"] = score(raw["bavaria_public_programmes"], higher_is_better=False)
    return s


def total(scores, weights):
    """Weighted mean over the criteria that exist for each candidate (weights re-scaled to 100 %)."""
    w = pd.Series(weights)
    present = scores[w.index].notna()
    weighted = (scores[w.index].fillna(0) * w).sum(axis=1)
    return (weighted / (present * w).sum(axis=1)).round(1)


def weight_versions():
    versions = {"equal": dict(WEIGHTS)}
    for c in WEIGHTS:
        doubled = dict(WEIGHTS)
        doubled[c] *= 2
        versions[f"{c} x2"] = doubled
        versions[f"without {c}"] = {k: v for k, v in WEIGHTS.items() if k != c}
    return versions


if __name__ == "__main__":
    raw = raw_values().drop(index=NOT_NEW)
    raw.insert(raw.columns.get_loc("module_fit_pct") + 1, "reuse_check", raw["module_fit_pct"].map(reuse_check))
    scores = criterion_scores(raw)
    if scores["jobs"].isna().all():
        print(f"  NOTE: {JOB_FILE.name} not found - job market (Step 5) is left out. Result is PRELIMINARY.\n")
        scores = scores.drop(columns="jobs")

    weights = {k: v for k, v in WEIGHTS.items() if k in scores.columns}
    out = raw.join(scores.add_prefix("score_"))
    out["criteria_used"] = scores.notna().sum(axis=1).astype(str) + " of " + str(len(WEIGHTS))
    out["total"] = total(scores, weights)
    out["rank"] = out["total"].rank(ascending=False, method="min").astype(int)
    out = out.sort_values("rank")

    sens = pd.DataFrame({name: total(scores, {k: v for k, v in w.items() if k in scores.columns})
                        .rank(ascending=False, method="min").astype(int)
                         for name, w in weight_versions().items()
                         if name == "equal" or name.split()[0 if name.endswith("x2") else 1] in scores.columns})
    sens["equal, real distances"] = (total(criterion_scores(raw, distance_score), weights)
                                     .rank(ascending=False, method="min").astype(int))
    sens["times_rank_1"] = (sens == 1).sum(axis=1)
    sens = sens.loc[out.index]

    out.to_csv(DATA / "scores.csv", encoding="utf-8")
    sens.to_csv(DATA / "scores_sensitivity.csv", encoding="utf-8")
    print(out[[c for c in out.columns if c.startswith("score_")] + ["reuse_check", "criteria_used", "total", "rank"]].to_string())
    print(f"\n  rank 1 in how many of {sens.shape[1] - 1} versions:")
    print(sens.to_string())
    print("\n  saved scores.csv, scores_sensitivity.csv")
