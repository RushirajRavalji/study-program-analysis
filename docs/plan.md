# Project plan and progress

Project 3 – Data analytics for potential new study programs (faculty EMI, OTH Amberg-Weiden).
Team of 2, about 2–3 hours per day each. **Person A:** Steps 2, 3, 6. **Person B:** Steps 4, 5, 7.
**Together:** Steps 0, 1, 8.

> **Submission deadline: TBD** – fill in the date and move the dates below if needed.

## Timeline

```mermaid
gantt
    title Project 3 - new study program for EMI
    dateFormat YYYY-MM-DD
    axisFormat %d.%m

    section Together
    0 Repo setup                       :done,   s0,  2026-12-02, 1d
    1 LLM baseline                     :done,   s1,  2026-12-02, 1d
    8 Documentation                    :        s8,  2026-12-28, 2027-01-07
    Final review and submission        :milestone, m1, 2027-01-09, 0d

    section Person A
    3a Destatis download and cleaning  :done,   s3a, 2026-12-02, 1d
    2 Module inventory (timetables)    :done,   s2,  2026-12-03, 2026-12-05
    3b Destatis analysis               :done,   s3b, 2026-12-05, 1d
    3c Benchmark programmes (intake)   :done,   s3c, 2026-12-05, 1d
    6 Scoring and comparison with LLMs :crit,   s6,  2026-12-14, 2026-12-18

    section Person B
    4 Competition (Hochschulkompass)   :done,   s4,  2026-12-03, 2026-12-05
    5 Job market                       :done,   s5,  2026-12-06, 2026-12-10
    7 Charts                           :        s7,  2026-12-14, 2026-12-20

    section Break
    Christmas                          :        brk, 2026-12-24, 2026-12-28
```

Dates moved forward on 05.12. (Steps 2 and 4 finished early) and 10.12. (Step 5 finished).

Legend: grey/dark = done, blue outline = in progress, red = critical (everything after it depends on it).

## Progress

| Step | Task | Who | Status | Branch / PR | Notes |
|---|---|---|---|---|---|
| 0 | Repo setup | both | ✅ done | – | Old "Ecommerce" branch deleted |
| 1 | LLM baseline (GPT-6, Claude Opus 5.5, Gemini free; 3 runs each) | both | ✅ done | `baseline` / #3, `baseline-gemini` | All 9 runs rank Cybersecurity first; web search was ON; Gemini added 05.12. |
| 2 | Module inventory from timetable PDFs | A | ✅ done | `step2-modules` | 2a: 254 EMI modules (SS 2026 + WS 2026/27; only the "Fächer" pages are read, no lecturer names). 2b: official module handbooks of 1 benchmark programme per candidate (`data/raw/benchmarks/`), core modules paired 1:1 with EMI modules by topic → `module_reuse_summary.csv`. Keyword matching was too generous → replaced by a module-by-module review (`data/manual/module_review.csv`, `src/module_fit.py`); not confirmed by EMI, but since 07.12. only a check (about 40–80 % reuse is allowed), no points. PDFs stay in `data/raw/` (never commit) |
| 3a | Destatis download + cleaning | A | ✅ done | `destatis` / #4 | Only winter semesters; summer adds ~15–20 % |
| 3b | Destatis analysis: trends per subject, HAW share | A | ✅ done | `step3b-demand` | `src/demand_analysis.py` → `demand_by_candidate.csv`, `demand_subject_trends.csv`. Trends end WS 2024/25 (Bavaria 2025 = G9 gap). Growth in Informatik is international; German first-years flat. Candidates measured via proxy subjects |
| 3c | Benchmark programmes: real intake numbers | A | ✅ done | `step3c-intake` | `src/admission_caps.py` → `admission_caps.csv`, `oth_aw_intake.csv`. Few universities publish first-years per programme (numbers found later for 15 universities: `data/manual/programme_intake.csv`); used the legal admission caps (Zulassungszahlsatzung), each row auto-checked against its PDF. Accreditation database not used (robots.txt forbids it) |
| 4 | Competition: programmes in Bavaria/Germany | B | ✅ done | `step4-competition` | Hochschulkompass blocked in robots.txt → used Plan B (`studieren-studium.com` + verified public Bavarian HAWs); recorded NC & start years in `data/processed/competition_*.csv`. Fixes on `step4-fixes`: studieren-studium.com has no "robotik" page (checked 05.12.), so the Robotics counts use Mechatronik as proxy (field "Robotics (proxy: Mechatronik)"); the 2 hand-checked Robotik programmes (THI, THWS) stay "Robotics"; all hand-checked HAW rows link to the programme page (NC/start year re-checked, THD row removed); pages saved in `data/raw/competition/`, `retrieved_on` column added. `step4-links`: 5 broken links (THD, THI x3, Ansbach) replaced by the real pages and re-checked; Ansbach has no Cyber Security bachelor (closest: Datenschutz und IT-Sicherheit); THI Cybersicherheit is NC. `step8-docs`: added THWS Informationssicherheit; new `src/competition_public.py` counts only public, on-campus programmes with the field in their name (Robotics now = Robotik, no longer Mechatronik) |
| 5 | Job market per field | B | ✅ done | `step5-job-market` | Checked `robots.txt` (`allowed=True`) on `stellenmarkt.de`; collected uniform German job-ad counts for all 7 candidates via `src/job_market.py` → `data/processed/job_market.csv` (Informatik: 706, Robotics: 71, Cybersecurity: 47, Data Science: 45, Games: 22, Medizininformatik: 8, Energieinformatik: 0) |
| 6 | Scoring + verdicts in `baseline/summary.md` | A | 🔄 in progress | `step6-scoring` / #14 | `src/scoring.py` → `scores.csv`, `scores_sensitivity.csv`. Preliminary (without Step 5). 07.12.: adapted to the official task: module reuse is a check instead of points, Informatik is not ranked (not new). Verdicts after Step 5 |
| 7 | Charts | B |✅ done | `step7-charts` / #15 | 5 charts done (`src/charts.py` → `figures/`). Open: job market, final scores (need 5 and 6) |
| 8 | Documentation: code + report (max. 10 pages), incl. semester plan of the recommended programme | both | 🔄 in progress | `step8-docs` / #16 | First version: `README.md`, `docs/documentation.md`; final results after Step 5. Include "Limitations and how we addressed them" |

Status symbols: ✅ done · 🔄 in progress · ⬜ open · ⚠️ blocked

## Risks

| Risk | Effect | Plan B |
|---|---|---|
| Hochschulkompass stays offline | Step 4 delayed | Count programmes on university websites / studieren-studium style portals (check robots.txt) |
| No public intake numbers for benchmark programmes | Step 3c weaker | Happened: used official admission caps (planned intake) + NC yes/no instead, marked clearly |
| Christmas break | Less time | Steps 2–5 planned before 24.12.; documentation after |

## How to update this file

1. Change the status in the **Progress** table (and the `done` / `active` word in the chart).
2. If a task moves, change its dates in the chart (`start, end`).
3. Commit on a small branch and open a PR, like any other change.
