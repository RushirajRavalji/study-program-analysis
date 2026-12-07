# Documentation: method, results, limitations

Status: 07.12.2026. **Preliminary: the job market (Step 5) is missing**, so the ranking can still change.

## 1. Approach

The task: find an entirely new study programme that is realistic for EMI and likely to attract students.
Reusing approx. 40–80 % of EMI's existing courses is fine.

We asked three AI models which new programme EMI should offer (3 separate runs each). Every field they
named in a top 3 became a candidate. We then scored the candidates with public data and compared the
result with the AI answers.

Six candidates are ranked: Cybersecurity, Robotics, Games, Data Science, Medizininformatik and
Energieinformatik. Informatik is only a comparison, because EMI already has several Informatik programmes
and a general one would not be really new.

## 2. Data sources

| Topic | Source | Used for |
|---|---|---|
| AI baseline | GPT-6, Claude Opus 5.5, Gemini (free plan), web search on, 02. and 05.12.2026 | candidates, claims to check |
| Student demand | Destatis GENESIS tables 21311-0012 and 21311-0015; Destatis report table 21311-13 | first-year students per subject, 1998–2025 |
| Places | admission statutes (Zulassungszahlsatzungen) of TH Ingolstadt, OTH Regensburg, TH Nürnberg, OTH Amberg-Weiden | caps on first-year places |
| Real intake | student statistics, annual reports, accreditation reports and press releases of 15 universities | size of similar programmes (not scored, one test) |
| Competition | studieren-studium.com, studis-online.de; 13 programme pages of Bavarian universities, checked by hand | number of programmes, NC (admission limit) |
| Module reuse | EMI timetables SS 2026 and WS 2026/27, EMI module handbooks (May 2026); official curriculum of one real programme per candidate | reuse check |
| OTH intake | annual report 2024/25, "Daten und Fakten" page, press release of 01.10.2026 | checking AI claims |
| Job market | open (Step 5) | – |

**Rules for collecting data.** We checked each website's robots.txt, named our scripts honestly as a
student project and waited between downloads. Two sources were left out because their robots.txt forbids
automated access: the Bavarian statistics database (statistikdaten.bayern.de) and the accreditation
database. Hochschulkompass was also blocked. From the internal timetables we read only the module lists,
never the pages with lecturer names.

## 3. Scoring

| Criterion (one third each) | Measured by | Better |
|---|---|---|
| Demand | average of (a) change in German first-years 2019–2024 and (b) share of the hand-checked Bavarian programmes with an NC | higher |
| Jobs | open (Step 5) | higher |
| Competition | public, on-campus Bachelor programmes in Bavaria with the field in their name | fewer |

On each criterion the best candidate gets 100 points and the worst 0; the others are spaced by rank.
Missing values are left out, not guessed. Until Step 5 is done, demand and competition count half each.

**Module reuse is a check, not a score.** We measure which share of a similar programme EMI already teaches
(partly covered modules count half). It should be about 40–80 %; up to 5 points outside counts as borderline.

## 4. Preliminary results

**There is no clear winner.** Games, Energieinformatik and Cybersecurity are close together.

| Rank | Candidate | Demand | Competition | Total | Module reuse |
|---|---|---|---|---|---|
| 1 | Games | 50 | 80 | 65 | 79 % |
| 2 | Energieinformatik | 25 | 100 | 63 | 74 % |
| 3 | Cybersecurity | 88 | 30 | 59 | 64 % |
| 4 | Data Science | 100 | 0 | 50 | 65 % |
| 5 | Medizininformatik | 13 | 60 | 36 | 61 % |
| 6 | Robotics | 38 | 30 | 34 | 83 % (borderline) |

**How the method changed.** The ranking changed twice, and we want this to be visible:

1. **06.12.: data errors corrected.** Cybersecurity fell from 1st to 5th. The competition numbers had mixed
   public and private providers and counted the fields differently; now the field must be in the programme's
   name. The automatic keyword matching of modules was too generous (it matched "Incident Response" with
   "Internet Technologies") and was replaced by a module-by-module review.
2. **07.12.: scoring adapted to the official task.** Until then, more reusable modules meant more points.
   The task allows about 40–80 %, so 79 % is not better than 64 %. Module reuse became a check, and
   Informatik left the ranking. Cybersecurity rose from 5th to 3rd.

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

- **Module reuse:** all six candidates are within or close to the allowed range. For Cybersecurity it is about
  64 %: the basics are there, but EMI's Bachelor programmes have one broad module on information security and
  two on cryptography, while Ingolstadt's programme has about seven separate security modules. These would be
  the new part of the programme. We compared the contents in EMI's module handbooks (May 2026). A second
  curriculum (TH Deggendorf) gives about the same result: 60 %.

  ![Module fit](../figures/fig3_module_reuse.png)

### How stable is the ranking?

| Test | First place | Games | Energieinformatik | Cybersecurity |
|---|---|---|---|---|
| Equal weights | Games | 1 | 2 | 3 |
| Demand counts double | Cybersecurity | 3 | 4 | 1 |
| Competition counts double | Energieinformatik | 2 | 1 | 3 |
| Only competition | Energieinformatik | 2 | 1 | 4 |
| Only demand | Data Science | 3 | 5 | 2 |
| Real distances instead of ranks | Cybersecurity | 2 | 3 | 1 |
| All first-years instead of German ones only | Energieinformatik | 2 | 1 | 3 |
| Without NC data | Games | 1 | 3 | 2 |
| Demand = size of real programmes (table above) | Energieinformatik* | 2 | 1 | 4 |
| All public directory entries counted | Cybersecurity | 2 | 3 | 1 |
| No competition value for Energieinformatik | Games | 1 | 6 | 2 |
| No borrowed trend for Games | Energieinformatik | 3 | 1 | 2 |
| No borrowed trend for Games and Cybersecurity | Energieinformatik | 2 | 1 | 2 |
| With Informatik in the ranking | Games | 1 | 2 | 3 |

\* Energieinformatik has no demand value in this test, so it is judged on competition only.

With the old method (points for module reuse), Games is first and Cybersecurity 5th; if Informatik is also
ranked, Informatik is first and Cybersecurity still 5th.

**Solid:** Games is in the top 3 in all 14 tests, Cybersecurity in 12 and Energieinformatik in 11.
Medizininformatik and Robotics are never first.
**Not solid:** who is first. Energieinformatik wins 6 tests, Games 4, Cybersecurity 3 and Data Science 1.
Energieinformatik wins mainly because it has no competitors, although its subject has the second-weakest
student trend. The job market can decide between them. Tests: `scores_sensitivity.csv`, `robustness.csv`.

## 5. Comparison with the AI answers (so far)

| AI answer | Our data |
|---|---|
| Cybersecurity first in 9 of 9 runs | Neither confirmed nor refuted: 3rd of 6, close to the top, and first in 3 of 14 tests |
| High demand, argued mostly from the job market | Partly right: real Cybersecurity programmes do attract students. But the Informatik family as a whole stopped growing (−4 % in 2026) |
| 30–80 first-years for Cybersecurity at OTH, without a source | Similar programmes have 30–50 (Kiel, Mainz, Ingolstadt, Deggendorf). 80 looks too high for a new programme; only big locations reach 160 or more |
| EMI can reuse its modules for Cybersecurity | Right: about 64 % can be reused, within the allowed 40–80 %. Most security modules would be new |
| 2–4 Energieinformatik programmes in Bavaria (Gemini) | We found none |
| OTH first-years: 1,731 / 1,013 / 984 | 1,731 and 1,013 are correct but cover different periods. 984 could not be confirmed: the OTH page showed 974 on 06.12.2026 |

The remaining claims are checked in `baseline/summary.md` once Step 5 is done.

## 6. Limitations and how we addressed them

| Limitation | Effect | What we did |
|---|---|---|
| The national statistics have no subject for Cybersecurity, Games or Data Science | Their demand is measured through related subjects. Cybersecurity simply gets the trend of Informatik | Marked each proxy as direct, partial or weak; added NC data as a second signal |
| Destatis counts everyone in their first semester at a German university, including Master students from abroad | Part of the international growth in Informatik may be Master students, not Bachelor students | Used German students for the demand score |
| OTH has many international students (2,433 of 4,667, WS 2026/27) | A score based on German students may miss part of OTH's market | Tested with all students: Energieinformatik and Games swap places, Cybersecurity stays 3rd |
| Only winter semesters | Absolute numbers are 15–20 % too low | Used trends, not totals |
| G9 school reform: hardly any Abitur class in Bavaria in 2025 | The numbers for 2025 are misleading | Trends end in WS 2024/25 |
| Few universities publish numbers per programme; ours come from different years and mix first-years, places and all students | Real intake is unknown for most programmes | Compared each programme only with Informatik at the same university; not used in the score. A cap is a planned number, and an NC depends on the places offered as well as on demand |
| TH Ingolstadt changed its caps on 16.11.2026 (text not online) and lists Cybersicherheit without an NC for WS 2027/28 | Its NC may be temporary | Noted in `admission_caps.csv` |
| The NC share rests on 1–4 programmes per field | One programme can change the score | Tested without the NC data: Games first, Cybersecurity second. Data Science has no trend value, so its demand score rests on the NC share alone |
| Competition counts come mainly from one website; 6 of the 70 Informatik entries could not be read | Counts may be incomplete | One name rule for all fields; missing programmes added by hand; Cybersecurity and Robotics checked against a second directory |
| Energieinformatik has 0 competitors in our data | This can be a gap in the market or a sign that nobody wants it; its first-years fall by 28 % | Checked a second directory and a web search. Without this value Games is first |
| Games demand is measured through Informatik and Medieninformatik | It may be too high | Tested without this trend: Games drops to 3rd |
| The AI model Claude reviewed the module fit, with one curriculum per candidate. Only the security modules were also compared by content; the rest by name. Claude is also one of the models we compare | A similar name does not prove the same content or level, and the review is not independent | Every decision is listed in `data/manual/module_review.csv`; EMI has not confirmed it, but only the range of about 40–80 % matters, not the exact value |
| A new programme may take students from EMI's existing ones (e.g. Data Science from KI, Games from Medieninformatik) | Fewer additional students than expected | Not scored; to be discussed in the report |
| The reuse check looks at modules only | Staff, labs and overlap with other faculties (e.g. Mechatronik) are not scored | To be discussed with EMI |
| Ranks hide distances | A small lead counts as much as a large one | Raw values are in `scores.csv` |
| Equal weights are our choice | Other weights change the order | Sensitivity test above |
| Candidates come from the AI answers | A field the AIs missed would not be scored | Searched all Destatis subjects with at least 500 first-years: no strong extra candidate for EMI |

## 7. Still open

1. Job-market data (Step 5), then final scores.
2. Design of the recommended programme: semester plan with reused and new modules.
3. Verdict for each AI claim in `baseline/summary.md`.
4. Charts for the job market and the final scores.
5. Final report (at most 10 pages).
