# Which new study programme should EMI offer?

Student project (AI Project, Project 3) at OTH Amberg-Weiden, faculty Elektrotechnik, Medien und
Informatik (EMI).

**Question:** Which new Bachelor programme would attract students and fit EMI, and does public data
support what AI chatbots recommend?

**Status (06.12.2026):** preliminary. The job-market data (Step 5) is still missing.

**Preliminary answer:** The data does not confirm the AI answer. All 9 AI answers put Cybersecurity first;
in our data it ranks 5th of 7 and is never first in any of our tests. Students do want Cybersecurity, but EMI
would have to build most of the security modules from scratch. Informatik (65 points) and Games (63) are
almost level at the top, so there is no clear winner yet.

- Method, results and limitations: [docs/documentation.md](docs/documentation.md)
- AI answers and their claims: [baseline/summary.md](baseline/summary.md)
- Plan and progress: [docs/plan.md](docs/plan.md)

## Run it

The cleaned data is in `data/processed/`, so the scores and charts work without any download:

```
pip install -r requirements.txt
python src/scoring.py
python src/charts.py
```

To rebuild the data, run the scripts in this order:

| Step | Scripts | Needs |
|---|---|---|
| 2 Modules | `module_inventory.py`, `benchmark_download.py`, `benchmark_modules.py`, `module_reuse.py`, `module_fit.py` | EMI timetable PDFs in `data/raw/` (internal, not in this repo) |
| 3 Demand | `genesis_download.py`, `genesis_clean.py`, `demand_analysis.py`, `admission_caps.py` | free Destatis GENESIS token in `.env` (`GENESIS_TOKEN=...`) |
| 4 Competition | `competition_analysis.py`, `competition_public.py` | – |
| 6 Scores, 7 Charts | `scoring.py`, `robustness.py`, `charts.py` | results of the steps above |

Two tables were made by hand: `data/manual/module_review.csv` (module fit) and
`data/manual/programme_intake.csv` (real first-year numbers).

Never commit `.env` or anything in `data/raw/`.
