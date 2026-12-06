"""Step 2c: module fit from the hand review (replaces the keyword match in the score).

Run from the project folder (after module_reuse.py):  python src/module_fit.py

The keyword match in module_reuse.py was too generous (e.g. "Incident Response" = "Internet Technologies").
data/manual/module_review.csv has one decision per core module of each benchmark programme:
  yes = EMI teaches an equivalent Bachelor module, partly = some of it, no = nothing similar.
Modules marked "Zweitfach Mechatronik" / only used by Ingenieurpaedagogik count as "partly" at most.
fit = (yes + half of partly) / all core modules.

The review was made by Claude from module NAMES only (06.12.2026). EMI still has to confirm it.
This script checks that every core module is reviewed once and every EMI module really exists.

Output: data/processed/module_fit.csv
"""

from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA = PROJECT_DIR / "data" / "processed"
REVIEW = PROJECT_DIR / "data" / "manual" / "module_review.csv"
POINTS = {"yes": 1, "partly": 0.5, "no": 0}


def main():
    review = pd.read_csv(REVIEW, sep=";")
    core = pd.read_csv(DATA / "module_reuse_detail.csv")
    modules = pd.read_csv(DATA / "modules.csv")
    bachelor = set(modules.loc[modules["levels"].str.contains("Bachelor"), "module_name"])

    key = ["candidate", "module_name"]
    a, b = set(map(tuple, core[key].values)), set(map(tuple, review[key].values))
    unknown = set(review["emi_module"].dropna()) - bachelor
    twice = review[review["emi_module"].notna() & review.duplicated(["candidate", "emi_module"])]
    empty = review[(review["covered"] == "no") != review["emi_module"].isna()]
    if a != b or review.duplicated(key).any() or unknown or len(twice) or len(empty):
        raise SystemExit(f"Review does not match: missing {a - b}, extra {b - a}, unknown EMI modules {unknown}, "
                         f"used twice {twice[key].values.tolist()}, wrong empty {empty[key].values.tolist()}")

    review["points"] = review["covered"].map(POINTS)
    g = review.groupby("candidate")
    out = pd.DataFrame({"core_modules": g.size(), "fit_pct": (100 * g["points"].mean()).round().astype(int)})
    for value in POINTS:
        out[value] = g["covered"].apply(lambda s: (s == value).sum())
    out["missing"] = review[review["covered"] == "no"].groupby("candidate")["module_name"].apply("; ".join)
    out = out.sort_values("fit_pct", ascending=False)
    out.to_csv(DATA / "module_fit.csv", encoding="utf-8")
    print(out.drop(columns="missing").to_string())


if __name__ == "__main__":
    main()
