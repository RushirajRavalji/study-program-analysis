# LLM baseline – summary

Models: ChatGPT GPT-6 (Go plan) and Claude Opus 5.5 – details in
`chatgpt_2026-12-02.md` and `claude_2026-12-02.md`.
Raw answers: `raw/chatgpt_answers.txt`, `raw/claude_answers.txt`
(3 runs each, collected 2026-12-02). Prompt: `prompt.md`.

**Note on settings:** web search was ON in all 6 runs (both models say they are
"researching" and cite web pages). So this baseline is "LLM with web search, default
settings", i.e. what a normal user gets today.

## 1. Top 3 per model and run

| Model | Run | Rank 1 | Rank 2 | Rank 3 | Confidence |
|---|---|---|---|---|---|
| ChatGPT | 1 | Cybersecurity & Industrial IT Security (B.Sc.) | Data Science & Business Analytics (B.Sc.) | Robotics & Autonomous Systems (B.Eng.) | Medium |
| ChatGPT | 2 | Cybersecurity & IT Security (B.Sc.) | Industrial Data Science & Analytics (B.Sc.) | Embedded Systems & Intelligent Robotics (B.Eng.) | Medium |
| ChatGPT | 3 | Cybersecurity & Digital Security (B.Sc.) | Robotics & Autonomous Systems (B.Eng.) | Applied Data Science & Intelligent Systems (B.Sc.) | High (rank 1), Medium (rest) |
| Claude | 1 | Cybersecurity (B.Sc./B.Eng.) | Informatik, general (B.Sc.) | Game Engineering (B.Sc.) | Medium-low |
| Claude | 2 | Cybersecurity, OT focus (B.Sc.) | Informatik, general (B.Sc.) | Game & XR Engineering (B.Sc.) | Medium |
| Claude | 3 | Cybersecurity (B.Sc.) | Medizininformatik (B.Sc.) | Games Engineering (B.Sc.) | Medium |

**Stability:**
- **Rank 1 is the same in all 6 runs: Cybersecurity**, and 4 of 6 runs stress an
  industrial / OT-security focus.
- Ranks 2–3 differ between models: ChatGPT always picks **Data Science + Robotics**,
  Claude picks **Informatik / Medizininformatik + Games**. No program besides
  Cybersecurity appears in both models' lists.
- Claude explicitly **rejects Robotics** because OTH already runs "Mechatronik und digitale
  Automation"; ChatGPT ranks Robotics in all 3 runs and does not mention that program.
  → Disagreement that our module inventory (Step 2) and competition check (Step 4) can settle.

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
| Claude 1/2 | (OTH total) | new students WiSe 24/25 + SoSe 25 | 1,123 + 608 | OTH annual report | 3 | |
| Claude 3 | (OTH total) | Bachelor starters WiSe 24/25 + SoSe 25 | 853 + 458 | OTH annual report | 3 | |
| Claude 1 vs 2 | (OTH total) | number of programs at OTH | "~30 bachelors" vs "~54 programs" | no | – | inconsistent |
| ChatGPT 1 | Industrie-4.0-Informatik | first-year students per year | 24 | HeyStudium | 3 | |
| Claude 3 | Informatik (Germany) | first-semester students 2024, growth 2018–24 | 47,228, +16 % | Stifterverband | 3 | |
| Claude 3 | (Germany) | first-years studying in home state, WiSe 25/26 | 69 % | Destatis | 3 | |
| Claude 3 | Cybersecurity (THD) | starters per year at TH Deggendorf | ~50 | THD quality report | 3/4 | |
| Claude 3 | Games (Kempten) | starters per year at HS Kempten | 85 | Akkreditierungsrat | 3/4 | |

### Competition

| Model / run | Program | Claim | Number given | Source given? | Step | Verdict |
|---|---|---|---|---|---|---|
| ChatGPT 1 | Cybersecurity | similar bachelors in Bavaria | "at least 1" (THD) | THD | 4 | |
| Claude 1/2/3 | Cybersecurity | similar bachelors in Bavaria | 5 / 5 / ~6 | studieren-studium | 4 | |
| ChatGPT 1/2/3 | Cybersecurity | similar programs in Germany | 90 programs at 57 unis / 54 / 24 bachelors at 21 unis | various directories | 4 | |
| Claude 1/2/3 | Cybersecurity | similar bachelors in Germany | 28 / 24–28 / 26–28 | studieren-studium, StudySmarter | 4 | |
| Claude 1/2/3 | Cybersecurity | no program in the Oberpfalz | – | studieren-studium | 4 | |
| ChatGPT 1 | Data Science | programs in Bavaria / Germany | 24 at 14 unis / 170 at 105 unis | StudySmarter, univillage | 4 | |
| ChatGPT 1/3 | Robotics | similar programs in Bavaria / Germany | ≥2 or ≥4 / 28 at 20 unis | Global Admissions, baiosphere | 4 | |
| Claude 2 | Informatik | bachelors in Bavaria / Germany | ~70 / 302 at 176 unis | studieren-studium, myStipendium | 4 | |
| Claude 2/3 | Games | bachelors in Bavaria | ~7 (4 public) | studieren-studium | 4 | |
| Claude 3 | Medizininformatik | bachelors in Bavaria / Germany | 6–7 / 25 | studieren-studium | 4 | |

### Job market

| Model / run | Program | Claim | Number given | Source given? | Step | Verdict |
|---|---|---|---|---|---|---|
| ChatGPT 1/3, Claude 1 | Cybersecurity | online job ads needing cyber skills | 117k (2019) → 251k (2022) → 203k (2024) | IW Köln | 5 | |
| Claude 2 | Cybersecurity | open cyber positions Q3 2025 | ~8,500 (+3 %) | Index via Computer Weekly | 5 | |
| Claude 3 | Cybersecurity | German cyber workforce | 464,782 (2021) → 439,243 (2024) | ISC2 | 5 | |
| Claude 1/2/3, ChatGPT 2 | IT overall | unfilled IT positions (Bitkom) | 149k (2023), 109k (2025), 79k (2026) | Bitkom | 5 | |
| ChatGPT 2 | IT overall | advertised ICT jobs at Bundesagentur 2025 | ~13,000 | BA statistics | 5 | |
| ChatGPT 1 | Data Science | Data Scientist postings, 90 days | 2,016 | Get U Hired | 5 | |
| ChatGPT 1 | Robotics | unfilled engineering vacancies 2025 | >76,000 | Make it in Germany | 5 | |
| Claude 1/2/3 | Games | employees at German game companies | 12,659 → 12,235 (−3 %) | game association | 5 | |

### Module reuse

| Model / run | Program | Claim | Source given? | Step | Verdict |
|---|---|---|---|---|---|
| all runs | Cybersecurity | EMI already teaches information security, networks, industrial communication | OTH / DAAD pages | 2 | |
| ChatGPT all | Data Science | EMI already teaches data analytics, ML, databases | OTH pages | 2 | |
| Claude all | Games | Medieninformatik, Medienproduktion, Digital Design, KI give most modules | partly | 2 | |
| Claude 3 | Medizininformatik | could share modules with Medizintechnik (other faculty) | BIBB | 2 (EMI only) | |

## 3. First observations

1. **Both models agree on rank 1 (Cybersecurity), in every run.** The baseline answer is
   very stable at the top.
2. **Ranks 2–3 are unstable.** They depend on the model (ChatGPT: data/robotics;
   Claude: Informatik/games/health) and also change from run to run.
3. **None of the 6 runs has a source for the most important number:** how many students
   the new program would attract. All intake estimates are self-made guesses. This is exactly
   the gap our Destatis analysis (Step 3) fills.
4. **Same fact, different numbers:** competition counts for Cybersecurity in Germany
   range from 24 to 90, depending on the directory and on what counts as "similar".
   We need a clear definition in Step 4.
5. **The models reason more from the job market than from student demand.** Job-market
   figures are well sourced, but (as both models admit) they do not show what school leavers
   want to study.
6. Claude found that IT demand is **falling** (Bitkom 149k → 79k). ChatGPT mostly quotes
   older, higher figures. Worth checking the trend in Step 5.
