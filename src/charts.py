"""Step 7: charts for the report, made from the processed data of Steps 2-4.

Run from the project folder (after the scripts of Steps 2-4):  python src/charts.py

Output: figures/*.png (150 dpi, for the report and slides)
  fig1_demand_german_index.png   German first-years per proxy subject, 2014 = 100 (Step 3b)
  fig2_informatik_origin.png     Informatik first-years: German vs. international (Step 3b)
  fig3_module_reuse.png          share of a benchmark programme EMI can already teach (Step 2)
  fig4_competition_bavaria.png   public Bachelor programmes that already exist in Bavaria (Step 4)
  fig5_admission_caps.png        official first-year caps of capped programmes, WS 2026/27 (Step 3c)

Design rules (so the charts are readable and colour-blind safe):
  - colours: a tested palette in a fixed order (checked with a colour-blindness validator);
    one colour if a chart shows only one thing
  - every line has its name written next to it, so colour is never the only way to tell lines apart
  - the title says the main message; a source line is at the bottom of every chart
  - one y-axis per chart, light grid, no 3D, no pie charts
"""

import textwrap
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")                     # write files, no window

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA = PROJECT_DIR / "data" / "processed"
FIG_DIR = PROJECT_DIR / "figures"

# Colour-blind-tested categorical palette, always used in this order.
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT,
    "axes.edgecolor": GRID, "axes.labelcolor": TEXT_2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": TEXT_2, "ytick.color": TEXT_2, "axes.axisbelow": True,
})


def finish(fig, ax, title, subtitle, source, name):
    """Title (the message), subtitle (what is shown), source line, then save.
    All three start at the left edge of the image; long source text is wrapped so nothing is cut off."""
    height = fig.get_size_inches()[1]
    source = "\n".join(textwrap.wrap(source, 140))
    fig.text(0.02, 1 - 0.25 / height, title, fontsize=13, fontweight="bold", va="top")
    fig.text(0.02, 1 - 0.55 / height, subtitle, fontsize=10, color=TEXT_2, va="top")
    fig.text(0.02, 0.1 / height, source, fontsize=8, color=TEXT_2, va="bottom", linespacing=1.4)
    bottom = (0.25 + 0.17 * source.count("\n")) / height
    fig.tight_layout(rect=(0, bottom, 1, 1 - 0.85 / height))
    FIG_DIR.mkdir(exist_ok=True)
    fig.savefig(FIG_DIR / name, dpi=150, facecolor="white")
    plt.close(fig)
    print(f"  saved figures/{name}")


def first_years(df, codes, nationality, region="Deutschland"):
    part = df[df["subject_code"].isin(codes) & (df["region"] == region) & (df["nationality"] == nationality)]
    return part.groupby("ws_year")["first_year_students"].sum()


def fig1_demand_index(df):
    series = [  # (label, subject codes, colour)
        ("Informatik (also Cyber, Games, Data Science)", ["SF079"], BLUE),
        ("Mechatronik (Robotics proxy)", ["SF380"], ORANGE),
        ("Medizinische Informatik", ["SF247"], AQUA),
        ("Energy subjects (Energieinformatik proxy)", ["SF310", "SF316"], YELLOW),
    ]
    fig, ax = plt.subplots(figsize=(9, 5))
    for label, codes, colour in series:
        s = first_years(df, codes, "german").loc[2014:2024]
        idx = 100 * s / s.loc[2014]
        ax.plot(idx.index, idx.values, color=colour, linewidth=2)
        ax.plot(idx.index[-1], idx.values[-1], "o", color=colour, markersize=6)
        ax.annotate(f"{label}: {idx.values[-1]:.0f}", (idx.index[-1], idx.values[-1]),
                    xytext=(8, 0), textcoords="offset points", va="center", fontsize=9, color=TEXT)
    ax.axhline(100, color=TEXT_2, linewidth=1, linestyle=(0, (3, 3)))
    ax.set_xlim(2014, 2030.5)
    ax.set_xticks(range(2014, 2025, 2))
    ax.set_ylabel("Index (WS 2014/15 = 100)")
    ax.spines["bottom"].set_visible(False)
    ax.grid(axis="x", visible=False)
    finish(fig, ax, "German first-years: only Informatik is stable, the other fields shrink",
           "German first-year students in Germany per subject, winter semester, index 2014 = 100",
           "Source: Destatis GENESIS 21311-0012/0015 (own calculation, src/demand_analysis.py). "
           "Ends WS 2024/25 (Bavarian G9 gap in 2025).",
           "fig1_demand_german_index.png")


def fig2_informatik_origin(df):
    german = first_years(df, ["SF079"], "german").loc[2010:2024]
    foreign = first_years(df, ["SF079"], "foreign").loc[2010:2024]
    fig, ax = plt.subplots(figsize=(9, 5))
    for s, label, colour in [(german, "German students", BLUE), (foreign, "International students", ORANGE)]:
        ax.plot(s.index, s.values, color=colour, linewidth=2)
        ax.plot(s.index[-1], s.values[-1], "o", color=colour, markersize=6)
        ax.annotate(f"{label}: {s.values[-1]:,.0f}", (s.index[-1], s.values[-1]),
                    xytext=(8, 0), textcoords="offset points", va="center", fontsize=9)
    ax.set_ylim(0, None)
    ax.set_xlim(2010, 2028.5)
    ax.set_xticks(range(2010, 2025, 2))
    ax.set_ylabel("First-year students")
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="x", visible=False)
    finish(fig, ax, "The growth in Informatik comes from international students",
           "First-year students in Informatik (SF079), Germany, winter semester",
           "Source: Destatis GENESIS 21311-0012/0015 (own calculation, src/demand_analysis.py).",
           "fig2_informatik_origin.png")


def horizontal_bars(labels, values, title, subtitle, source, name, xlabel, fmt="{:.0f}", xmax=None, band=None):
    """One series -> one colour. Sorted, largest on top, value written at the end of each bar.
    band = (from, to): grey area for an allowed range."""
    fig, ax = plt.subplots(figsize=(9, 0.55 * len(labels) + 1.8))
    y = range(len(labels))[::-1]
    if band:
        ax.axvspan(*band, color=GRID, zorder=0)
    ax.barh(list(y), values, color=BLUE, height=0.6, edgecolor="white", linewidth=2)
    for yi, v in zip(y, values):
        ax.text(v, yi, "  " + fmt.format(v), va="center", fontsize=9, color=TEXT)
    ax.set_yticks(list(y), labels)
    ax.tick_params(axis="y", length=0, labelcolor=TEXT)
    ax.set_xlim(0, xmax or max(values) * 1.15)
    ax.set_xlabel(xlabel)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    finish(fig, ax, title, subtitle, source, name)


def fig3_module_fit():
    r = pd.read_csv(DATA / "module_fit.csv")
    benchmark = pd.read_csv(DATA / "module_reuse_summary.csv").set_index("candidate")["benchmark"]
    labels = [f"{c}  ({benchmark[c].split(',')[1].strip()})" for c in r["candidate"]]
    horizontal_bars(labels, r["fit_pct"].tolist(),
                    "EMI could reuse enough modules for every candidate",
                    "Share of a real programme's core modules EMI already teaches (partly = half). Grey: allowed range, about 40-80 %",
                    "Source: EMI timetables + official module handbooks; own module-by-module review "
                    "(data/manual/module_review.csv), not yet confirmed by EMI.",
                    "fig3_module_reuse.png", "% of core modules", fmt="{:.0f} %", xmax=100, band=(40, 80))


def fig4_competition():
    c = pd.read_csv(DATA / "competition_public_counts.csv").sort_values("public_programmes", ascending=False)
    horizontal_bars(c["candidate"].tolist(), c["public_programmes"].tolist(),
                    "Only Informatik and Data Science are crowded in Bavaria",
                    "Public, on-campus Bachelor programmes in Bavaria with the field in their name",
                    "Source: studieren-studium.com, studis-online.de, university pages, December 2026 "
                    "(src/competition_public.py). Informatik may be slightly too low: 64 of 70 directory entries could be read.",
                    "fig4_competition_bavaria.png", "Bachelor programmes")


def fig5_admission_caps():
    caps = pd.read_csv(DATA / "admission_caps.csv")
    caps = caps[(caps["winter_term"] == "WS 2026/27") & (caps["nc_restricted"] == "yes")]
    caps = caps.sort_values("first_year_cap_winter", ascending=False)
    labels = [f"{p.split(' (')[0]} - {u}" for p, u in zip(caps["programme"], caps["university"])]
    free = pd.read_csv(DATA / "admission_caps.csv")
    free = free[(free["winter_term"] == "WS 2026/27") & (free["nc_restricted"] == "no")]
    free_text = "; ".join(f"{p} ({u})" for p, u in zip(free["programme"], free["university"]))
    horizontal_bars(labels, caps["first_year_cap_winter"].tolist(),
                    "Places are scarce only in the Informatik family - Cyber programmes are small",
                    "Official first-year cap per winter semester 2026/27 (programmes with NC only)",
                    f"Source: Zulassungszahlsatzungen of THI, OTH Regensburg, TH Nürnberg (src/admission_caps.py).\n"
                    f"Admission-free (no cap): {free_text}.",
                    "fig5_admission_caps.png", "First-year places")


if __name__ == "__main__":
    first = pd.read_csv(DATA / "first_year_by_subject.csv")
    fig1_demand_index(first)
    fig2_informatik_origin(first)
    fig3_module_fit()
    fig4_competition()
    fig5_admission_caps()
