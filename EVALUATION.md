# Evaluation: Kisan Sawal

All numbers are from **real Param 2 Embedding vectors**, measured on 16 Dec 2026. Nothing here comes from the development stand-in.
Raw output: `reports/EVALUATION_DRAFT.md` (written by `scripts/evaluate.py`), `reports/api_probe.md`, and `config.json` → `not_sure`.

**Status:**
- Sections 1–7 are measured with an **automatic rule** that only approximates "right answer" (section 2).
- Section 8, judged by people, is **pending**: the team is marking `reports/manual_review.csv`.
- Read every percentage below as a rough signal from small samples, not a proven accuracy.

## 1. What was tested

| Set | Size | Where it comes from | Used for |
|---|---|---|---|
| Test questions, Devanagari and English | 50 (17 mr, 17 hi, 16 en) | Drafted for this project (by the team with an AI coding assistant), written the way farmers ask; **owner review pending** | Hit rates, cut-offs |
| Same questions, romanised (Latin letters) | 34 (17 mr, 17 hi) | Same drafts, typed the way people text, e.g. "kanda pikavar karpa rog" | Hit rates, cut-offs |
| Off-topic questions | 16 (5 mr, 5 hi, 6 en) | Drafted: cricket, passports and so on | "Not sure" cut-off |
| Held-out KCC records | 450 (150 per answer language) | Real KCC records **kept out of the search index**; questions are as typed by call-centre staff, mostly English | Hit rates, cut-offs |

**Search index:** the first 40,422 of 45,000 cleaned KCC records, balanced across the three answer languages. The API credit budget covered only these. Each record is embedded as "crop: question".

## 2. How "right" is decided (automatic rule, not a person)

- **Test questions:** a shown result counts as right if its crop label is one of the expected crops **and** its question or answer contains one of the expected words (for example "बोंडअळी" or "bollworm").
- **Held-out records:** a shown result counts as right if it has the same crop **and** at least 25% word overlap with the real answer.
- **Off-topic questions:** always wrong, whatever is shown.
- **"Hit@3"** means a right result is among the top 3 shown. Test-question rates count only questions that have at least one matching record in the index.

**Limits of this rule (inference):**
- It **misses** right answers that use other words or name the crop differently.
- It **accepts** wrong answers that mention the right pest for a different problem.
- The 25% overlap rule for held-out records is strict, because answers to the same problem are worded very differently.
- So the absolute numbers are uncertain. The comparison between word search and meaning search uses the same rule for both, so it is more trustworthy.

## 3. Results on the test questions

| Language | Written in | N | Word search hit@1 | Word hit@3 | Meaning (Param 2) hit@1 | Meaning hit@3 | Only meaning found it | Only words found it |
|---|---|---|---|---|---|---|---|---|
| Marathi | Devanagari | 17 | 59% | 82% | 35% | 41% | 1 | 8 |
| Marathi | romanised | 17 | 6% | 6% | 12% | 24% | 3 | 0 |
| Hindi | Devanagari | 17 | 53% | 65% | 41% | 65% | 4 | 4 |
| Hindi | romanised | 17 | 18% | 24% | 12% | 24% | 1 | 1 |
| English | English | 16 | 75% | 88% | 75% | 94% | 1 | 0 |

**What the table shows (facts):**
- **English:** meaning search is as good as word search or slightly better.
- **Hindi in Devanagari:** they tie at hit@3, and each finds 4 questions the other misses.
- **Marathi in Devanagari:** word search is much better (82% vs 41% hit@3).
- **Romanised text:** both methods are poor. Meaning search is somewhat better for Marathi (24% vs 6%).

**Likely reasons (inference, not tested):**
- Most KCC questions in the index are typed in English by call-centre staff, so a Marathi question has to match English text across languages.
- Word search gets help from Marathi words inside the answers.

**Product decision based on this:** the app always shows the word-search list next to the meaning results, so a farmer gets whichever method works better for their question.

## 4. Results on held-out KCC records

| Answer language | N | Word search hit@3 | Meaning hit@3 |
|---|---|---|---|
| Marathi | 150 | 32% | 17% |
| Hindi | 150 | 18% | 27% |
| English | 150 | 19% | 19% |

These rates are low for both methods. A large part of that is the strict 25% overlap rule (section 2), so treat them as a lower bound and use them only to compare the two methods.

## 5. Telling farming questions from off-topic ones

| | Typical best-match score (median) |
|---|---|
| Farming test questions | 0.846 |
| Off-topic questions | 0.626 |

Param 2 separates the two groups clearly. The highest off-topic score was 0.732, and only 1% of farming test questions scored below 0.73.

### Cut-offs in the app (interim, 16 Dec)

The "not sure" decision uses **two thresholds on the best cosine score**. It is not a trained classifier.

| Tier | Rule | What the farmer sees | Share of questions (test / prepared / held-out / off-topic) |
|---|---|---|---|
| Sure | score ≥ 0.969 | Up to 3 past answers | 1% / 2% / 0% / 0% |
| Weak | 0.7298 ≤ score < 0.969 | Answers greyed, with a warning | 98% / 96% / 100% / 7% |
| Not sure | score < 0.7298 | No answers; KCC helpline 1800-180-1551 | 1% / 2% / 0% / 93% |

The off-topic column comes from the 15 off-topic questions that have a saved vector; the 7% is 1 of those 15.

**How the cut-offs were chosen:**
- **Sure (0.969):** `scripts/calibrate.py` picked the lowest score at which at most 10% of answers are wrong by the automatic rule. Almost nothing reaches it, because the rule marks many results wrong (section 2).
- **Weak (0.7298):** the automatic step had set 0.925, which put about 88% of the 550 calibration questions under "not sure", including all 8 saved demo examples (6 of them farming questions). The owner chose an interim fix instead: the lowest score that keeps almost every farming test question while letting at most 10% of off-topic questions through (1 of 16 did).
- **Consequence (fact):** today almost every farming question is answered in the "weak" tier, with a warning. We think that is the honest label, given the hit rates in section 3.
- **Plan:** replace both cut-offs with ones computed from human judgements (section 8, `scripts/calibrate_human.py`).

## 6. Speed, cost and model behaviour

| Item | Measured |
|---|---|
| One meaning search, including the Param 2 call | median 445 ms, 95th percentile 520 ms (this server, 84 test questions) |
| Param 2 call alone, one query | median 551 ms, worst 969 ms over 10 calls |
| Vector size | 2,048 numbers, returned already normalised |
| Same text sent twice | cosine 1.000 (stable) |
| Query vs document mode, same text | cosine 1.000 (no difference found) |
| Same meaning, English vs Indian language | 0.853 and 0.830, vs 0.413 and 0.432 for unrelated text |
| Longest text tested | 4,000 characters, OK (longest corpus question: 321) |
| API credits for embedding the corpus | 74.09 for 40,422 records |
| API credits used in total by 16 Dec | 77.49 by our call log (probe, corpus, tests, prepared questions, saved examples) |
| Cost to us in rupees | ₹0: the organisers provide the API; hosting is on a free tier |

## 7. Failures worth knowing about

- **Marathi pink bollworm** ("कापसावरील गुलाबी बोंडअळी नियंत्रण कसे करावे"): meaning search ranks two "red leaves on cotton" records first and the pink bollworm record third. Word search ranks pink bollworm first.
- **English "yellow leaves in paddy, what fertilizer"**: the first meaning result is about papaya fertiliser; the second is right.
- **Romanised Marathi and Hindi**, for example "harbhara la ghate ali lagli ahe kay karave": most questions find nothing right with either method.
- The full list of misses is in `reports/EVALUATION_DRAFT.md` section 5.

## 8. Judged by people (pending)

Status: `reports/manual_review.csv` has 495 rows: the top 3 word-search and top 3 meaning results for each of the 84 test questions. The team marks every row 0 (wrong), 1 (partly right) or 2 (right). Then:

```bash
python3 scripts/calibrate_human.py --write
```

That command writes `reports/HUMAN_EVAL.md` (hit rates as judged by people) and sets the cut-offs from those judgements. It uses the saved vectors and makes no API calls. This section will be replaced with those results.

## 9. Limits of this evaluation

- **Small samples.** There are 17 questions per language and script, so one question moves a rate by about 6 points.
- **Test questions were drafted by us**, not collected from farmers, and are not yet reviewed by a native speaker. Real farmer questions are messier: spelling mistakes, mixed languages, local crop names.
- **The automatic "right answer" rule is a proxy** (section 2). Human judgements (section 8) will replace it.
- **Coverage:** only 40,422 of the 45,000 cleaned records are searchable, and only questions that KCC has answered before can be found at all.
- **Romanised input works poorly.** Farmers who type Marathi or Hindi in English letters will mostly get "weak" or poor results.
- **No farmer has used the app yet.** These are offline tests, not a field study.

## 10. Reproduce

```bash
python3 scripts/evaluate.py --vectors-dir data
```
```bash
python3 scripts/calibrate.py
```
```bash
python3 scripts/calibrate_human.py
```

`evaluate.py` and `calibrate.py` embed the test questions through Param 2 (logged in `logs/model_calls.jsonl`). `calibrate_human.py` uses only saved vectors.
