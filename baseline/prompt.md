# LLM baseline – fixed prompt

This prompt is the **baseline** for the project. It is asked word for word to each model,
before we look at any data, so that the answers are not influenced by our own results.

## Rules for running the baseline

1. Use the prompt below **exactly** as written (copy everything between the two `---` lines).
2. Open a **new, empty chat** for every run. Turn memory / personalization off if possible.
3. **Web search: ON** (the default setting), for all runs. The baseline is "what a normal
   user gets from an LLM today". (We first planned OFF, but the runs on 2026-12-02 used the
   default, so we changed the rule and kept the runs.)
4. Run each model **3 times** (3 separate fresh chats), to see whether its answer is stable.
5. Copy each answer **word for word** into `baseline/raw/<model>_answers.txt`.
   Do not shorten, translate or correct it. The file `baseline/<model>_<date>.md` holds the
   run details (model, date, settings).
6. Write down: model name and version as shown in the app, date, search on/off.
7. If a model still answers with an image, chart or table picture: save it in
   `baseline/images/` as `<model>_run<N>_<k>.png` (e.g. `chatgpt_run1_1.png`) and link it
   in the answer file at the place where it appeared: `![chart 1](images/chatgpt_run1_1.png)`.
   Write any numbers shown in the image as text under the link, so they can be checked.

## Prompt

---

I am a student at OTH Amberg-Weiden (Ostbayerische Technische Hochschule Amberg-Weiden),
a university of applied sciences in Bavaria, Germany.

The faculty "Elektrotechnik, Medien und Informatik" (EMI) wants to attract more new students
by starting ONE new study program. The faculty currently offers:

Bachelor programs:
- Elektro- und Informationstechnik
- Geoinformatik und Landmanagement
- Industrie-4.0-Informatik
- Medieninformatik
- Medienproduktion und Medientechnik
- Künstliche Intelligenz
- KI international (taught in English)
- Ingenieurpädagogik
- Digital Design

Master programs:
- AI for Industrial Applications
- Künstliche Intelligenz
- IT und Automation
- Medientechnik und Medienproduktion
- Educational Technology

Question: Which new study program should the faculty start to attract the most new students,
and why does it fit this faculty?

Please answer in text only (no images or charts), in this exact structure:

1. Give your **top 3** suggestions, ranked (1 = best).
2. For each suggestion, give:
   a. Name of the program and degree (Bachelor or Master)
   b. Main reasons why it would attract many students
   c. Estimated number of first-year students per year at OTH Amberg-Weiden
   d. How many universities in Bavaria and in Germany already offer a similar program
   e. Job market demand for graduates (with numbers if possible)
   f. Which existing courses or strengths of the faculty it could reuse
   g. The sources for every number you give (or write "no source" if you have none)
3. Finally, say how confident you are in your ranking (low / medium / high) and why.

---
