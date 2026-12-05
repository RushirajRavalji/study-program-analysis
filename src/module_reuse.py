"""Step 2b (part 3): how much of each candidate programme could EMI already teach?

Run from the project folder (after module_inventory.py and benchmark_modules.py):
    python src/module_reuse.py

Method (simple on purpose, so anyone can check it):
  1. TOPICS below is a fixed list of subject areas, each with keywords (regular expressions).
  2. Every benchmark module and every EMI module gets the topics whose keywords appear in its name.
  3. Broad basics (maths, programming, law, business, statistics) only count if a module has no more
     specific topic: 'Recht fuer IT-Sicherheit' needs a security module.
  4. Each benchmark module is paired with ONE EMI module that shares a topic, and each EMI module may be
     used only ONCE per candidate (a "matching"). So a programme with 6 energy modules needs 6 EMI modules
     about energy - one energy lecture does not "cover" all six. Unpaired benchmark modules = "missing".
  5. Only the core of each benchmark counts: compulsory (and specialisation) modules, without thesis,
     internships, seminars, projects and elective placeholders - every faculty can offer those.
  6. We check Bachelor modules of EMI first (direct reuse), and separately all EMI modules incl. Master
     (shows that the know-how and staff exist).

Limitation: a matching keyword does not prove that two modules have the same content or level.
The output lists the matching EMI modules for every row, so each decision can be checked by hand.

Output (data/processed/):
  module_reuse_detail.csv   one row per benchmark module: topics, status, matching EMI modules
  module_reuse_summary.csv  one row per candidate: share of core modules EMI already covers; "not_covered" = no free EMI module left (the subject may exist at EMI, but not often enough)
"""

import re
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA = PROJECT_DIR / "data" / "processed"

# topic -> keywords (lower case, regular expressions). Order does not matter.
TOPICS = {
    "mathematics":          r"mathemat|analysis|lineare algebra|numerik|numerische|diskrete mathematik|logik",
    "statistics":           r"statisti|wahrscheinlichkeit|stochastik|forecasting",
    "programming":          r"programmier|programmieren|programming|objektorientiert|einführung in die informatik"
                            r"|informatik grundlagen|grundlagen der informatik|informatik 1|informatik 2"
                            r"|informatik für data science|software-development-lab",
    "algorithms":           r"algorithmen",
    "theoretical CS":       r"theoretische informatik",
    "databases":            r"datenbank|databases|datawarehouse|nosql",
    "data engineering":     r"data engineering|big ?data|datawarehouse|data analytics",
    "software engineering": r"software.?engineering|softwaretechnik|software.?entwicklung|software-design"
                            r"|software-architektur|softwareprojekt|modellbasierte entwicklung",
    "web":                  r"web",
    "operating systems":    r"betriebssystem",
    "networks":             r"netzwerk|computernetze|kommunikationssystem|kommunikationstechnik|nachrichtentechnik"
                            r"|protokoll|internet technolog|technik der kommunikation|kommunikation für",
    "distributed / cloud":  r"verteilte|cloud",
    "computer engineering": r"computertechnik|technische informatik|technische grundlagen der informatik|digitaltechnik"
                            r"|grundlagen digitaler systeme|it-systeme|embedded|eingebettete|digitaler systementwurf",
    "IT security":          r"sicherheit|sichere|security|kryptograph|kryptolog|hacking|incident",
    "AI / machine learning": r"machine.?learning|maschinelle[sn]? lernen|deep.?learning|künstliche[nr]? intelligenz"
                            r"|\bki\b|ki-basiert|reinforcement|symbolic ai",
    "computer vision":      r"bildverarbeitung|computer vision|vision",
    "HCI / UX":             r"human.?computer|mensch-computer|benutzeroberfl|interaktion|interaction|screen design",
    "computer graphics / 3D": r"computergra|modellierung und animation|character animation|3d|animation|visual computing",
    "games":                r"game|gaming",
    "visual design":        r"gestaltung|zeichnen|typografie|layout|fotodesign",
    "electrical engineering": r"elektrotechnik|elektronische bauelemente|schaltungstechnik",
    "signal processing":    r"signalverarbeitung",
    "control engineering":  r"regelungstechnik|regelung|mess- und regel|systemtheorie",
    "automation":           r"automatisierung|leittechnik|steuerung|automation",
    "robotics":             r"robot|roboter",
    "sensors / actuators":  r"sensor|aktorik|antriebe",
    "mechanics":            r"technische mechanik|maschinendynamik",
    "production / design engineering": r"konstruktion|produktentwicklung|produktionstechnik|fertigungstechnik|cad",
    "physics":              r"physik",
    "energy systems":       r"energie|energy|netzintegration",
    "simulation / optimisation": r"simulation|operations research|optimization|optimierung",
    "business":             r"bwl|betriebswirtschaft|business|marketing|investition|finanzierung|wirtschaft und recht",
    "law / ethics / society": r"recht|ethik|gesellschaftliche|nachhaltigkeit",
    "medicine / health":    r"medizin|klinisch|health|medical",
    "IoT / cyber-physical": r"internet of things|ubiquitous|cyberphysisch|cyber-physisch|physical computing",
    "quantum computing":    r"quanten",
    "quality management":   r"qualitätssicherung|qualitätsmanagement",
}

# Broad basics. They only count for a module that has no more specific topic, so that e.g.
# "Recht fuer IT-Sicherheit" must be paired with a security module, not with any law/ethics module.
GENERAL_TOPICS = {"mathematics", "statistics", "programming", "law / ethics / society", "business"}

# Modules every faculty can offer, so they say nothing about fit: not counted.
GENERIC = r"bachelorarbeit|bachelorseminar|praktikum$|praxis|praktisches studiensemester|seminar|projekt" \
          r"|wahlpflicht|gründertum|teamkompetenz|ge-lab"


def topics_of(name):
    low = name.lower()
    return [topic for topic, pattern in TOPICS.items() if re.search(pattern, low)]


def matching_topics(topics):
    """The topics used for pairing: the specific ones if there are any, otherwise the general ones."""
    specific = [t for t in topics if t not in GENERAL_TOPICS]
    return specific or topics


def emi_modules():
    """EMI modules with their topics and level (Bachelor / Master)."""
    m = pd.read_csv(DATA / "modules.csv")
    m["topics"] = m["module_name"].map(topics_of)
    return m



def match(bench_topics, emi_pool):
    """Pair benchmark modules with EMI modules (each EMI module used at most once).

    bench_topics: list of topic lists (one per benchmark module)
    emi_pool:     DataFrame of EMI modules with a 'topics' column
    Returns a list with the paired EMI module name (or None) for every benchmark module.

    Standard "augmenting path" matching: if an EMI module is already taken, we try to move the
    module that took it to another free EMI module. This finds the largest possible number of pairs.
    """
    emi_names = emi_pool["module_name"].tolist()
    emi_topics = [set(t) for t in emi_pool["topics"]]
    options = [[j for j, et in enumerate(emi_topics) if et & set(bt)] for bt in bench_topics]
    owner = {}                                     # EMI index -> benchmark index

    def try_assign(i, seen):
        for j in options[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owner or try_assign(owner[j], seen):
                owner[j] = i
                return True
        return False

    for i in range(len(bench_topics)):
        try_assign(i, set())
    paired = [None] * len(bench_topics)
    for j, i in owner.items():
        paired[i] = emi_names[j]
    return paired


def build_detail():
    bench = pd.read_csv(DATA / "benchmark_modules.csv")
    core = bench[(bench["module_type"] != "elective") & ~bench["module_name"].str.lower().str.contains(GENERIC)].copy()
    core["topics"] = core["module_name"].map(topics_of)
    emi = emi_modules()
    emi = emi[emi["topics"].map(len) > 0]
    emi_bachelor = emi[emi["levels"].str.contains("Bachelor")]

    parts = []
    for cand, g in core.groupby("candidate", sort=False):
        g = g.copy()
        needed = g["topics"].map(matching_topics).tolist()
        g["emi_match_bachelor"] = match(needed, emi_bachelor)
        g["emi_match_any_level"] = match(needed, emi)
        parts.append(g)
    detail = pd.concat(parts)
    detail["topics"] = detail["topics"].map("; ".join)
    return detail[["candidate", "benchmark_university", "benchmark_programme", "module_name", "module_type",
                   "topics", "emi_match_bachelor", "emi_match_any_level"]]


def build_summary(detail):
    rows = []
    for cand, g in detail.groupby("candidate"):
        n = len(g)
        hit_b = g["emi_match_bachelor"].notna().sum()
        hit_a = g["emi_match_any_level"].notna().sum()
        rows.append({
            "candidate": cand,
            "benchmark": f"{g['benchmark_programme'].iloc[0]}, {g['benchmark_university'].iloc[0]}",
            "core_modules": n,
            "matched_bachelor": hit_b, "reuse_pct_bachelor": round(100 * hit_b / n),
            "matched_any_level": hit_a, "reuse_pct_any_level": round(100 * hit_a / n),
            "not_covered": "; ".join(g.loc[g["emi_match_any_level"].isna(), "module_name"]),
        })
    return pd.DataFrame(rows).sort_values("reuse_pct_bachelor", ascending=False)


if __name__ == "__main__":
    detail = build_detail()
    no_topic = detail.loc[detail["topics"] == "", "module_name"].tolist()
    if no_topic:
        print("  WARNING: benchmark modules without any topic (add keywords to TOPICS):", no_topic)
    summary = build_summary(detail)
    detail.to_csv(DATA / "module_reuse_detail.csv", index=False, encoding="utf-8")
    summary.to_csv(DATA / "module_reuse_summary.csv", index=False, encoding="utf-8")
    print(summary[["candidate", "core_modules", "reuse_pct_bachelor", "reuse_pct_any_level"]].to_string(index=False))
