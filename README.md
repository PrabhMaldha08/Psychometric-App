# Psychometric Test App

A Streamlit app for school students, college students and hiring candidates.
## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the link Streamlit prints, usually http://localhost:8501/ .

## Test format

- **Round 1, Reasoning (10):** 4 logical, 3 numerical and 3 verbal questions. The difficulty mix is the same on every paper (4 medium, 6 hard).
- **Round 2, Mixed (10):** 5 situation questions and 5 personality statements (1 per trait), shuffled together.
- **Optional written answer:** analysed with NLP. It never changes any score.

### Different questions for every candidate

- **Question bank (348):** 36 reasoning, 40 situation and 40 personality questions per group.
- **Generated questions:** half of Round 1 is created fresh for each candidate from 30 templates (series, codes, clocks, days, directions, cubes, percentages, profit, ratios, interest, work, trains, ages, synonyms, antonyms, spelling, analogies, odd-one-out). The answer is calculated by the code. Set the share with `GENERATED_SHARE` in `config.py`.
- **Least-used first:** bank questions used least so far are preferred, and questions from the last 3 papers (`RECENT_PAPERS`) are avoided.
- **Shuffled options** for every candidate.

In testing with 100 candidates in a row, two candidates shared about 2 of their 20 questions on average, and back-to-back candidates almost none. Before this change it was about 5 on average, and up to 13.

Each candidate's exact paper is saved with their result, so you can see what they answered.

To review the bank and sample generated questions in Excel: `python export_bank.py`. To add words for verbal questions, edit `engine/wordlists.py`.

## How the result is calculated

| Part | Method |
|---|---|
| Reasoning | Weighted score (medium = 1, hard = 1.5), overall and by section |
| Situation judgement | Points per option (0-3), max 15 |
| Personality | 1-5 per statement, reverse-scored where needed, then Low / Average / High per trait |
| Bands | Fixed % cut-offs (provisional) until a group has 100 real results; after that, percentiles against that group |
| Response quality | Rules (too fast, same letter, same answer, every answer "ideal") plus the ML model |
| Overall index | 0-100 weighted mix (school: 60% reasoning, 40% situations; college: 50/30/20 with best role fit; hiring: 45/30/25 with applied-role fit), graded A+ to D |
| Recommendation (hiring) | Recommended / Consider / Not recommended / Review required, from overall index, role fit and quality checks |
| Role fit | 15 roles in `engine/roles.py`; each requirement met = 1, one step short = 0.5 |
| Best-matching roles | Top 3 roles for college students and hiring candidates |
| Streams (school) | Top 2 of Science (PCM), Science (PCB), Commerce, Humanities, Creative & Design |
| Interview questions | Generated for every role requirement not fully met |
| Report text | Rule-based natural-language generation from `engine/text_library.py` |

## Machine learning (scikit-learn)

- **Response-quality model (IsolationForest):** learns what a normal attempt looks like and flags unusual ones for review.
- **Work-style profiles (KMeans):** groups candidates by personality scores and names each group, e.g. "Dependable Organiser".
- **Outcome model (Logistic Regression, optional):** once you collect real outcomes (e.g. good performance after 6 months), upload `attempt_id,outcome` in Admin. It learns which scores predict success.

**Trained models are included** in `models/`, trained on 600 simulated attempts so the app works straight away. Reports note this. Retrain on real data once you have at least 50 real results (Admin page, "Train models").

To regenerate them:

```bash
python simulate.py --n 300   # simulated attempts, clearly marked, never used for percentiles
python train.py
```

You can also use the buttons on the **Admin** page. The password is set in `config.py` (`ADMIN_PASSWORD`). Change it before use.

Once real results come in, delete the simulated data on the Admin page and retrain.

## NLP (no API)

`engine/nlp.py` analyses the written answer with built-in word lists. It reports tone (with simple negation handling), action words, ownership versus blaming others, learning language and keywords.

## Where to change things

- `config.py`: rounds, question counts, weights, band cut-offs, overall-index weights, grades, recommendation thresholds, admin password
- `engine/roles.py`: the 15 roles, school streams and interview questions (add a role by copying an entry)
- `engine/text_library.py`: every sentence used in reports
- `data/question_bank.json`: the 234 questions

## Files

```
app.py               Streamlit UI (test flow, report, admin)
config.py            settings
simulate.py          simulated candidates for trying the ML models
train.py             trains the ML models
engine/paper.py      random paper + option shuffling
engine/scoring.py    rule-based scoring + quality checks
engine/norms.py      bands and percentiles
engine/ml.py         IsolationForest, KMeans, LogisticRegression
engine/nlp.py        rule-based text analysis
engine/report.py     builds the report (screen + HTML download)
engine/text_library.py  report sentences
engine/roles.py      roles, streams, interview questions
engine/generators.py question templates (auto-generated reasoning)
engine/wordlists.py  words used by the verbal and code templates
export_bank.py       exports the bank + generated samples to Excel
models/              trained ML models
data/question_bank.json question bank
```

Results are stored in `data/results.db` (SQLite), which is created automatically.

