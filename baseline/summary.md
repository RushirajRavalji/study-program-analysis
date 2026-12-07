# LLM baseline – summary

Models: ChatGPT GPT-6 (Go plan), Claude Opus 5.5 and Gemini (free plan) – details in
`chatgpt_2026-12-02.md`, `claude_2026-12-02.md` and `gemini_2026-12-05.md`.
Raw answers: `raw/chatgpt_answers.txt`, `raw/claude_answers.txt`, `raw/gemini_answers.txt`
(3 runs each; ChatGPT and Claude collected 2026-12-02, Gemini 2026-12-05). Prompt: `prompt.md`.

**Note on settings:** web search was ON in all 9 runs (all models search and cite web
pages). So this baseline is "LLM with web search, default settings", i.e. what a normal
user gets today.

**Note on Gemini:** added later as a third model, to test whether the result holds for a
third company. One Gemini run had to be repeated because it was not independent (see
`gemini_2026-12-05.md`).

## 1. Top 3 per model and run

| Model | Run | Rank 1 | Rank 2 | Rank 3 | Confidence |
|---|---|---|---|---|---|
| ChatGPT | 1 | Cybersecurity & Industrial IT Security (B.Sc.) | Data Science & Business Analytics (B.Sc.) | Robotics & Autonomous Systems (B.Eng.) | Medium |
| ChatGPT | 2 | Cybersecurity & IT Security (B.Sc.) | Industrial Data Science & Analytics (B.Sc.) | Embedded Systems & Intelligent Robotics (B.Eng.) | Medium |
| ChatGPT | 3 | Cybersecurity & Digital Security (B.Sc.) | Robotics & Autonomous Systems (B.Eng.) | Applied Data Science & Intelligent Systems (B.Sc.) | High (rank 1), Medium (rest) |
| Claude | 1 | Cybersecurity (B.Sc./B.Eng.) | Informatik, general (B.Sc.) | Game Engineering (B.Sc.) | Medium-low |
| Claude | 2 | Cybersecurity, OT focus (B.Sc.) | Informatik, general (B.Sc.) | Game & XR Engineering (B.Sc.) | Medium |
| Claude | 3 | Cybersecurity (B.Sc.) | Medizininformatik (B.Sc.) | Games Engineering (B.Sc.) | Medium |
| Gemini | 1 | Cybersecurity / IT-Sicherheit (B.Sc.) | Energieinformatik / Smart Energy (B.Sc.) | Interactive Media & Game Engineering (B.Sc.) | Medium-high |
| Gemini | 2 | Cyber Security & Industrial IT-Sicherheit (B.Sc.) | Robotics & Autonomous Systems (B.Eng.) | Game Engineering & Interactive Media (B.Sc.) | Medium |
| Gemini | 3 | Cyber Security (B.Sc.) | Angewandte Informatik (B.Sc.) | Robotik und Autonome Systeme (B.Eng.) | Medium-high |

**How often each field appears in the top 3 (9 runs):**

| Field | ChatGPT | Claude | Gemini | Total |
|---|---|---|---|---|
| Cybersecurity | 3 (all #1) | 3 (all #1) | 3 (all #1) | **9** |
| Robotics / Autonomous Systems | 3 | 0 | 2 | 5 |
| Games / Interactive Media | 0 | 3 | 2 | 5 |
| Data Science | 3 | 0 | 0 | 3 |
| Informatik, general / Angewandte Informatik | 0 | 2 | 1 | 3 |
| Medizininformatik | 0 | 1 | 0 | 1 |
| Energieinformatik | 0 | 0 | 1 | 1 |

**Stability:**
- **Rank 1 is the same in all 9 runs from 3 companies: Cybersecurity.** 6 of 9 runs stress
  an industrial / OT-security focus.
- Ranks 2–3 depend on the model and change from run to run. Gemini sits between the
  other two: it picks Robotics (like ChatGPT) and Games (like Claude), plus two ideas
  nobody else had (Energieinformatik once, Angewandte Informatik once).
- **Robotics disagreement:** Claude rejects Robotics because OTH already runs "Mechatronik
  und digitale Automation". ChatGPT ranks Robotics in all 3 runs and never mentions that
  program. Gemini (run 3) knows the program exists and suggests sharing modules with it.
  → Our module inventory (Step 2) and competition check (Step 4) can settle this.

## 2. Claims to check with real data

"Checked in step": 2 = module reuse (timetables), 3 = student demand (Destatis),
4 = competition (other universities), 5 = job market. "Verdict" is filled in Step 6.

### Student numbers (the key question – every model's own estimate has NO source)

| Model / run | Program | Claim | Number given | Source given? | Step | Verdict |
|---|---|---|---|---|---|---|
| ChatGPT 1/2/3 | Cybersecurity | first-year students at OTH per year | 30–45 / 30–40 / 35–55 | no | 3 | |
| ChatGPT 1/2/3 | Data Science | first-year students at OTH per year | 25–40 / 25–35 / 25–45 | no | 3 | |
| ChatGPT 1/3 | Robotics | first-year students at OTH per year | 20–35 / 30–50 | no | 3 | |
| Claude 1/2/3 | Cybersecurity | first-year students at OTH per year | 50–80 / 35–50 / 40–60 | no | 3 | |
| Claude 1/2 | Informatik | first-year students at OTH per year | 60–100 / 50–80 | no | 3 | |
| Claude 1/2/3 | Games | first-year students at OTH per year | 30–50 / 30–45 / 50–80 | no | 3 | |
| Claude 3 | Medizininformatik | first-year students at OTH per year | 30–45 | no | 3 | |
| Gemini 1/2/3 | Cybersecurity | first-year students at OTH per year | 45–65 / 35–55 / 35–55 | no (run 2: OTH average per program; run 3 says "no source") | 3 | |
| Gemini 1 | Energieinformatik | first-year students at OTH per year | 30–45 | no | 3 | |
| Gemini 1/2 | Games | first-year students at OTH per year | 35–50 / 30–40 | no | 3 | |
| Gemini 2/3 | Robotics | first-year students at OTH per year | 30–45 / 25–40 | no | 3 | |
| Gemini 3 | Angewandte Informatik | first-year students at OTH per year | 45–70 gross, 25–40 net new | no | 3 | |
| Claude 1/2 | (OTH total) | new students WiSe 24/25 + SoSe 25 | 1,123 + 608 | OTH annual report | 3 | correct |
| Claude 3 | (OTH total) | Bachelor starters WiSe 24/25 + SoSe 25 | 853 + 458 | OTH annual report | 3 | correct |
| Gemini 2 | (OTH total) | first-year students 2024/25, programs | 1,731 (= Claude's 1,123 + 608), 54 programs | OTH annual report 2024/25 | 3 | correct (whole study year, winter + summer) |
| Gemini 1 | (OTH total) | first-year students, programs | 984 (349 in Amberg), 51 programs | OTH "Daten und Fakten" | 3 | 51 correct; 984 not confirmed: [page](https://www.oth-aw.de/hochschule/ueber-uns/profil/daten-und-fakten/) showed 974 (342 in Amberg) on 06.12.2026, data of 01.12.2026; 984 may be an older version |
| Gemini 3 | (OTH total) | new students WS 2026/27 | 1,013 (331 in Amberg) | OTH press release | 3 | correct ([01.10.2026](https://www.oth-aw.de/hochschule/aktuelles/pressemeldungen/ueber-1000-neue-einschreibungen-zum-wintersemester/)), but includes 74 who joined a higher semester |
| Claude 1 vs 2 | (OTH total) | number of programs at OTH | "~30 bachelors" vs "~54 programs" | no | – | inconsistent |
| ChatGPT 1 | Industrie-4.0-Informatik | first-year students per year | 24 | HeyStudium | 3 | |
| Claude 3 | Informatik (Germany) | first-semester students 2024, growth 2018–24 | 47,228, +16 % | Stifterverband | 3 | |
| Gemini 3 | Informatik (Germany) | first-year students WS 2025/26 | 47,468+ | CHE | 3 | |
| Claude 3 | (Germany) | first-years studying in home state, WiSe 25/26 | 69 % | Destatis | 3 | |
| Claude 3 | Cybersecurity (THD) | starters per year at TH Deggendorf | ~50 | THD quality report | 3/4 | correct ([report of 24.02.2022](https://www.th-deg.de/Hochschule/qualitaetsmanagement/2022-02-24_Qualit%C3%A4tsbericht_B-CY_unterzeichnet.pdf)) |
| Claude 3 | Games (Kempten) | starters per year at HS Kempten | 85 | Akkreditierungsrat | 3/4 | |

### Competition

| Model / run | Program | Claim | Number given | Source given? | Step | Verdict |
|---|---|---|---|---|---|---|
| ChatGPT 1 | Cybersecurity | similar bachelors in Bavaria | "at least 1" (THD) | THD | 4 | |
| Claude 1/2/3 | Cybersecurity | similar bachelors in Bavaria | 5 / 5 / ~6 | studieren-studium | 4 | 5 correct (public, on campus) |
| Gemini 1/2/3 | Cybersecurity | similar programs in Bavaria | 6–8 / 5–7 / 5–17 | MyGermanUniversity, studieren-studium, EduRank | 4 | |
| ChatGPT 1/2/3 | Cybersecurity | similar programs in Germany | 90 programs at 57 unis / 54 / 24 bachelors at 21 unis | various directories | 4 | |
| Claude 1/2/3 | Cybersecurity | similar bachelors in Germany | 28 / 24–28 / 26–28 | studieren-studium, StudySmarter | 4 | |
| Gemini 1/2/3 | Cybersecurity | similar programs in Germany | 35–45 unis (21 bachelors) / 24–37 bachelors at 21–32 unis / 42–57 unis (55–90 programs) | cyber-security-jobs.de, MyGermanUniversity, StudySmarter | 4 | |
| Claude 1/2/3, Gemini 1 | Cybersecurity | no program in the Oberpfalz | – | studieren-studium | 4 | |
| ChatGPT 1 | Data Science | programs in Bavaria / Germany | 24 at 14 unis / 170 at 105 unis | StudySmarter, univillage | 4 | |
| ChatGPT 1/3 | Robotics | similar programs in Bavaria / Germany | ≥2 or ≥4 / 28 at 20 unis | Global Admissions, baiosphere | 4 | |
| Gemini 2/3 | Robotics | similar programs in Bavaria / Germany | 8–10 or ~9 / 67 programs at 46–48 unis or 25–35 unis | MyGermanUniversity, EduRank | 4 | |
| Claude 2 | Informatik | bachelors in Bavaria / Germany | ~70 / 302 at 176 unis | studieren-studium, myStipendium | 4 | Bavaria: 70 listed is correct, but only 25 are public general Informatik programmes |
| Gemini 3 | Angewandte Informatik | bachelors in Bavaria / Germany | 19 / 681 at 193 unis | studieren-studium, StudySmarter | 4 | |
| Claude 2/3 | Games | bachelors in Bavaria | ~7 (4 public) | studieren-studium | 4 | 7 listed, correct; 3 of them public, one of those (TUM) closed. With Würzburg, which the directory misses: 3 public today |
| Gemini 1/2 | Games | programs in Bavaria / Germany | 7–9 or ~7 / 17–30+ or 25–35 | studieren-studium, StudyCheck | 4 | |
| Gemini 1 | Games | TU München stopped its Games Engineering bachelor from WS 2025/26 | – | TUM | 4 | correct: no new students |
| Claude 3 | Medizininformatik | bachelors in Bavaria / Germany | 6–7 / 25 | studieren-studium | 4 | Germany: correct (25); Bavaria: 5 listed (4 real Medizininformatik), not 6–7 |
| Gemini 1 | Energieinformatik | programs in Bavaria / Germany | 2–4 / 9–15 programs at 5–10 unis | MyGermanUniversity | 4 | Bavaria: not confirmed, we found none |

### Job market

| Model / run | Program | Claim | Number given | Source given? | Step | Verdict |
|---|---|---|---|---|---|---|
| ChatGPT 1/3, Claude 1 | Cybersecurity | online job ads needing cyber skills | 117k (2019) → 251k (2022) → 203k (2024) | IW Köln | 5 | |
| Claude 2 | Cybersecurity | open cyber positions Q3 2025 | ~8,500 (+3 %) | Index via Computer Weekly | 5 | |
| Claude 3 | Cybersecurity | German cyber workforce | 464,782 (2021) → 439,243 (2024) | ISC2 | 5 | |
| Gemini 1 / 3 | Cybersecurity | salary: entry level / median | €50–65k / €70–90.75k | MS in Germany / Jobriver | 5 | |
| Claude 1/2/3, ChatGPT 2, Gemini 1/2/3 | IT overall | unfilled IT positions (Bitkom) | 149k (2023), 109k (2025), 79k (2026); Gemini 2 quotes 109k, Gemini 1/3 quote 79k | Bitkom | 5 | |
| Gemini 1/3 | IT overall | companies with hiring difficulties | 97 % | Bitkom | 5 | |
| ChatGPT 2 | IT overall | advertised ICT jobs at Bundesagentur 2025 | ~13,000 | BA statistics | 5 | |
| Gemini 3 | IT overall | ICT specialists employed in Germany | 1.52 million | Bundesagentur für Arbeit | 5 | |
| ChatGPT 1 | Data Science | Data Scientist postings, 90 days | 2,016 | Get U Hired | 5 | |
| ChatGPT 1 | Robotics | unfilled engineering vacancies 2025 | >76,000 | Make it in Germany | 5 | |
| Gemini 3 | Robotics | unfilled skilled positions / bottleneck occupations | 383,000 / 157 | KOFA, BA via ADVERGY | 5 | |
| Claude 1/2/3 | Games | employees at German game companies | 12,659 → 12,235 (−3 %) | game association | 5 | |
| Gemini 1 | Games | junior salary in games industry | €32–38k | Designer in Action / StepStone | 5 | |

### Module reuse

| Model / run | Program | Claim | Source given? | Step | Verdict |
|---|---|---|---|---|---|
| all runs | Cybersecurity | EMI already teaches information security, networks, industrial communication | OTH / DAAD pages | 2 | correct for these basics; most security modules would be new (64 % reusable, within the allowed 40–80 %) |
| ChatGPT all | Data Science | EMI already teaches data analytics, ML, databases | OTH pages | 2 | |
| Claude all, Gemini 1/2 | Games | Medieninformatik, Medienproduktion, Digital Design, KI give most modules | partly | 2 | |
| Claude 3 | Medizininformatik | could share modules with Medizintechnik (other faculty) | BIBB | 2 (EMI only) | |
| Gemini 1 | Energieinformatik | KI B.Sc. has a "Smart Energy & Smart Home" focus; EIT has Automatisierung und Energietechnik | OTH pages | 2 | |
| Gemini 3 | Angewandte Informatik | "80 %+ curriculum overlap" with existing informatics programs | no | 2 | plausible: 84 % (not yet confirmed by EMI) |
| Gemini 2/3 | Robotics | Regelungstechnik, sensors, drives, "Smart Robotics & Smart Media" focus, aia institute | OTH pages | 2 | |

## 3. First observations

1. **All three models agree on rank 1 (Cybersecurity), in every one of the 9 runs.** The
   baseline answer is very stable at the top, across companies.
2. **Ranks 2–3 are unstable.** They depend on the model (ChatGPT: data/robotics;
   Claude: Informatik/games/health; Gemini: a mix, plus energy) and change from run to run.
3. **None of the 9 runs has a data source for the most important number:** how many
   students the new program would attract. All intake estimates are self-made. Gemini
   is the only model that says so openly ("no source for the 35–55 projection") and
   shows how it guessed (OTH average ≈ 32 first-years per program). This is exactly the gap
   our Destatis analysis (Step 3) fills.
4. **Same fact, different numbers:** competition counts for Cybersecurity in Germany
   range from 21 to 90, and OTH's own intake appears as 984, 1,013 and 1,731 (= 1,123 + 608).
   The numbers differ mainly because they count different things (one semester vs. a whole
   year, one campus vs. all, which year). We need clear definitions in Steps 3 and 4.
5. **The models reason more from the job market than from student demand.** Job-market
   figures are well sourced, but (as the models admit) they do not show what school leavers
   want to study.
6. **IT demand is falling** (Bitkom 149k → 109k → 79k). Gemini mixes old and new figures
   between runs (109k in run 2, 79k in runs 1 and 3); ChatGPT mostly quotes older, higher
   figures. Worth checking the trend in Step 5.
7. **Only Gemini mentions the G9 school reform in Bavaria** as a risk for intake. Our Destatis
   data confirms the dip (Bavaria Informatik first-years −18 % in WS 2025/26).
8. **Germany-wide Informatik first-years:** Claude (47,228) and Gemini (47,468) quote ~47k,
   while Destatis subject "Informatik" alone gives 21,428 (WS 2025/26). The ~47k probably
   counts the whole Informatik study area (incl. Wirtschafts-, Medien-, Technische Informatik),
   and maybe the whole year incl. summer. To check in Step 3.
