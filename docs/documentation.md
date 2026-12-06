# Documentation: method, results, limitations

Status: 06.12.2026. **Preliminary: the job market (Step 5) is missing**, so the ranking can still change.

## 1. Approach

We asked three AI models which new Bachelor programme EMI should offer (3 separate runs each). Every
field they named in a top 3 became a candidate: Cybersecurity, Robotics, Games, Data Science,
Informatik, Medizininformatik and Energieinformatik. We then scored these 7 candidates with public data
and compared the result with the AI answers.

## 2. Data sources

| Topic | Source | Used for |
|---|---|---|
| AI baseline | GPT-6, Claude Opus 5.5, Gemini (free plan), web search on, 02. and 05.12.2026 | candidates, claims to check |
| Student demand | Destatis GENESIS tables 21311-0012 and 21311-0015; Destatis report table 21311-13 | first-year students per subject, 1998–2025 |
| Places | admission statutes (Zulassungszahlsatzungen) of TH Ingolstadt, OTH Regensburg, TH Nürnberg, OTH Amberg-Weiden | caps on first-year places |
| Real intake | student statistics, annual reports, accreditation reports and press releases of 15 universities | size of similar programmes (not scored, one test) |
| Competition | studieren-studium.com, studis-online.de; 13 programme pages of Bavarian universities, checked by hand | number of programmes, NC (admission limit) |
| Fit with EMI | EMI timetables SS 2026 and WS 2026/27, EMI module handbooks (May 2026); official curriculum of one real programme per candidate | module fit |
| OTH intake | annual report 2024/25, "Daten und Fakten" page, press release of 01.10.2026 | checking AI claims |
| Job market | open (Step 5) | – |

**Rules for collecting data.** We checked each website's robots.txt, named our scripts honestly as a
student project and waited between downloads. Two sources were left out because their robots.txt forbids
automated access: the Bavarian statistics database (statistikdaten.bayern.de) and the accreditation
database. Hochschulkompass was also blocked. From the internal timetables we read only the module lists,
never the pages with lecturer names.

## 3. Scoring

| Criterion (25 % each) | Measured by | Better |
|---|---|---|
| Demand | average of (a) change in German first-years 2019–2024 and (b) share of the hand-checked Bavarian programmes with an NC | higher |
| Jobs | open (Step 5) | higher |
| Competition | public, on-campus Bachelor programmes in Bavaria with the field in their name | fewer |
| Fit | share of core modules that EMI already teaches in a Bachelor; partly covered modules count half | higher |

On each criterion the best candidate gets 100 points and the worst 0; the others are spaced by rank.
Missing values are left out, not guessed. Until Step 5 is done, the other three criteria count one third
each.

## 4. Preliminary results

**There is no clear winner.** Informatik and Games are almost level; Cybersecurity is 5th.

| Rank | Candidate | Demand | Competition | Fit | Total |
|---|---|---|---|---|---|
| 1 | Informatik | 95 | 0 | 100 | 65 |
| 2 | Games | 40 | 83 | 67 | 63 |
| 3 | Energieinformatik | 20 | 100 | 50 | 57 |
| 4 | Robotics | 30 | 42 | 83 | 52 |
| 5 | Cybersecurity | 75 | 42 | 17 | 45 |
| 6 | Data Science | 80 | 17 | 33 | 43 |
| 7 | Medizininformatik | 10 | 67 | 0 | 26 |

**Why this differs from our first version.** At first Cybersecurity was 1st with 66 points. A check of our
own data found three errors, which we corrected without changing the scoring method:

1. The competition numbers mixed public and private providers.
2. The fields were counted differently. Cybersecurity had only real Cyber programmes, while "Informatik"
   included almost everything with IT and Robotics was counted as Mechatronik. Now one rule applies to all:
   the field must be in the programme's name.
3. The automatic keyword matching of modules was too generous (it matched "Incident Response" with
   "Internet Technologies").

- **Demand:** German first-years in Informatik are stable (−1 % in 5 years). Mechatronik (−26 %), the
  energy subjects (−28 %) and Medizinische Informatik (−34 %) are shrinking. The growth in Informatik
  comes from international students.

  ![German first-years per subject](../figures/fig1_demand_german_index.png)

  ![Informatik first-years by origin](../figures/fig2_informatik_origin.png)

- **Places:** among the candidate programmes we checked, only Cybersecurity, Informatik and KI / Data Science
  have an NC anywhere; Robotics, Games and Medizininformatik have none. TH Ingolstadt limits
  Cybersicherheit to 40 first-years. OTH Regensburg limits Informatik (60) and KI und Data Science (52)
  in WS 2026/27; it did not in WS 2025/26.

  ![Admission caps](../figures/fig5_admission_caps.png)

- **Newest national figure:** first-years in all Informatik subjects fell by 4 % to 46,000 in the study year
  2026, while Elektrotechnik grew
  ([Destatis, 27.11.2026](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/11/PD26_413_21.html)).

- **Real programmes compared with Informatik at the same university.** This is the fairest comparison we
  found, because location and reputation are the same. All numbers and sources:
  `data/manual/programme_intake.csv`.

  | Field | Programme | Field | Informatik | Measure |
  |---|---|---|---|---|
  | Cybersecurity | Ruhr-Universität Bochum | 183 | 154 | first-years 2025 |
  | Cybersecurity | TH Deggendorf | 50 | 46 | first-years (reports 2022 / 2026) |
  | Cybersecurity | TH Ingolstadt | 40 | 44 | places 2026 |
  | Cybersecurity | Universität Erlangen-Nürnberg | 114 | 768 | all students 2025 |
  | Games | HS Kempten | 309 | 237 | all students 2019 |
  | Games | HS Flensburg (new) | 20 | 70 | places 2025 |
  | Data Science | Universität Erlangen-Nürnberg | 145 | 768 | all students 2025 |
  | Data Science | OTH Regensburg | 52 | 60 | places 2026 |
  | Robotics (Mechatronik) | TH Deggendorf | 40–60 | 46 | first-years (reports 2025 / 2026) |
  | Medizininformatik | TH Deggendorf | 20–25 | 46 | first-years (reports 2021 / 2026) |
  | Medizininformatik | OTH Regensburg | 199 | 365 | all students 2016 |

  - **Cybersecurity attracts students.** At three of four universities it is about as big as Informatik, and
    HS Bonn-Rhein-Sieg reports a record 163 new Bachelor students in 2025. New programmes start smaller:
    31 students in Mainz, 30 places in Kiel. It is not growing everywhere: since 2021 the number of Bachelor
    students fell by 15 % in Bochum and 14 % in Erlangen.
  - **Games was strong but shows warning signs.** Kempten had more Games than Informatik students every year
    from 2016 to 2019. Since then TU München has closed its Bachelor, and Würzburg dropped its NC in
    WS 2025/26. We found no newer student numbers.
  - **Data Science is growing:** +59 % Bachelor students in Erlangen since 2021; in all of Bavaria from 11
    students (2016) to 750 (2025)
    ([Bavarian statistics office](https://www.statistik.bayern.de/presse/mitteilungen/2026/pm155/index.html)).

- **Competition:** Bavaria has 5 public Cybersecurity Bachelors, 5 for Robotics, 3 for Games, 16 for Data
  Science and 25 for Informatik. We found none for Energieinformatik. A second directory confirms the
  Cybersecurity and Robotics lists (FAU's IT-Sicherheit programme is only in the first).

  ![Competition in Bavaria](../figures/fig4_competition_bavaria.png)

- **Fit:** EMI already teaches about 64 % of a Cybersecurity curriculum. The basics are there, but EMI's
  Bachelor programmes have one broad module on information security and two on cryptography. Ingolstadt's
  programme has about seven separate security modules. We compared the contents in EMI's module handbooks
  (May 2026). A second curriculum (TH Deggendorf) gives about the same result: 60 %.

  ![Module fit](../figures/fig3_module_reuse.png)

### How stable is the ranking?

| Test | First place | Cybersecurity's rank |
|---|---|---|
| Equal weights | Informatik | 5 |
| Demand counts double | Informatik | 4 |
| Competition counts double | Games | 5 |
| Fit counts double | Informatik | 6 |
| Without demand | Games and Energieinformatik (tie) | 6 |
| Without competition | Informatik | 5 |
| Without fit | Games | 3 |
| Real distances instead of ranks | Games | 5 |
| All first-years instead of German ones only | Informatik | 5 |
| Without NC data | Games | 5 |
| Demand = size of real programmes (table above) | Robotics and Energieinformatik (tie)* | 5 |
| Old keyword matching for the fit | Games | 5 |
| "Partly" modules counted as fully covered | Informatik | 6 |
| "Partly" modules counted as missing | Games | 5 |
| All public directory entries counted | Informatik | 4 |
| No competition value for Energieinformatik | Games | 4 |
| No borrowed trend for Games | Informatik | 5 |
| What if Cybersecurity's fit were 80 %? | Informatik | 2 |

\* Energieinformatik has no demand value in this test, so it is judged on competition and fit only. Robotics
rests on one Mechatronik programme.

**Solid results:** Cybersecurity is never first, and Medizininformatik is last in almost every test.
**Not solid:** who is first. Informatik and Games swap places depending on the test. The job market can also
change the order. Tests: `scores_sensitivity.csv`, `robustness.csv`.

## 5. Comparison with the AI answers (so far)

| AI answer | Our data |
|---|---|
| Cybersecurity first in 9 of 9 runs | Not confirmed: 5th of 7, and never first in our tests |
| High demand, argued mostly from the job market | Partly right: real Cybersecurity programmes do attract students. But the Informatik family as a whole stopped growing (−4 % in 2026) |
| 30–80 first-years for Cybersecurity at OTH, without a source | Similar programmes have 30–50 (Kiel, Mainz, Ingolstadt, Deggendorf). 80 looks too high for a new programme; only big locations reach 160 or more |
| EMI can reuse its modules for Cybersecurity | True for the basics, not for most security modules |
| 2–4 Energieinformatik programmes in Bavaria (Gemini) | We found none |
| OTH first-years: 1,731 / 1,013 / 984 | 1,731 and 1,013 are correct but cover different periods. 984 could not be confirmed: the OTH page showed 974 on 06.12.2026 |

The remaining claims are checked in `baseline/summary.md` once Step 5 is done.

## 6. Limitations and how we addressed them

| Limitation | Effect | What we did |
|---|---|---|
| The national statistics have no subject for Cybersecurity, Games or Data Science | Their demand is measured through related subjects. Cybersecurity and Informatik share the same trend | Marked each proxy as direct, partial or weak; added NC data as a second signal |
| Destatis counts everyone in their first semester at a German university, including Master students from abroad | Part of the international growth in Informatik may be Master students, not Bachelor students | Used German students for the demand score |
| OTH has many international students (2,433 of 4,667, WS 2026/27) | A score based on German students may miss part of OTH's market | Tested with all students: Informatik stays first, Cybersecurity stays 5th |
| Only winter semesters | Absolute numbers are 15–20 % too low | Used trends, not totals |
| G9 school reform: hardly any Abitur class in Bavaria in 2025 | The numbers for 2025 are misleading | Trends end in WS 2024/25 |
| Few universities publish numbers per programme; ours come from different years and mix first-years, places and all students | Real intake is unknown for most programmes | Compared each programme only with Informatik at the same university; not used in the score. A cap is a planned number, and an NC depends on the places offered as well as on demand |
| TH Ingolstadt changed its caps on 16.11.2026 (text not online) and lists Cybersicherheit without an NC for WS 2027/28 | Its NC may be temporary | Noted in `admission_caps.csv` |
| The NC share rests on 1–4 programmes per field | One programme can change the score | Tested without the NC data: Games first, Informatik second, Cybersecurity 5th |
| Competition counts come mainly from one website; 6 of the 70 Informatik entries could not be read | Counts may be incomplete | One name rule for all fields; missing programmes added by hand; Cybersecurity and Robotics checked against a second directory |
| Energieinformatik has 0 competitors in our data | This can be a gap in the market or a sign that nobody wants it; its first-years fall by 28 % | Checked a second directory and a web search. Without this value Games is first |
| Games demand is measured through Informatik and Medieninformatik | It may be too high | Tested without this trend: Games drops to 3rd |
| The AI model Claude reviewed the module fit, with one curriculum per candidate. Only the security modules were also compared by content; the rest by name. Claude is also one of the models we compare | A similar name does not prove the same content or level, and the review is not independent | Every decision is listed in `data/manual/module_review.csv`; **EMI still has to confirm it** |
| The fit criterion rewards fields close to what EMI already has | A general Informatik Bachelor scores best but may take students from EMI's existing programmes | Not scored; to be discussed with EMI |
| Fit looks at modules only | Staff, labs and overlap with other faculties (e.g. Mechatronik) are not scored | To be discussed with EMI |
| Ranks hide distances | A small lead counts as much as a large one | Raw values are in `scores.csv` |
| Equal weights are our choice | Other weights change the order | Sensitivity test above |
| Candidates come from the AI answers | A field the AIs missed would not be scored | Searched all Destatis subjects with at least 500 first-years: no strong extra candidate for EMI |

## 7. Still open

1. EMI checks the module list (`data/manual/module_review.csv`).
2. Job-market data (Step 5), then final scores.
3. Verdict for each AI claim in `baseline/summary.md`.
4. Charts for the job market and the final scores.
5. Final recommendation.
