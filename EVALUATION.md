# Evaluation: Kisan Sawal

All numbers are from **real Param 2 Embedding vectors**, measured on 16 Dec 2026. The romanised test questions were reworded on 17 Dec and measured again (section 4). Nothing here comes from the development stand-in.
Raw output:
- `reports/EVALUATION_DRAFT.md` (written by `scripts/evaluate.py`)
- `reports/field_choice.md` (which text to embed)
- `reports/api_probe.md`
- `config.json` → `not_sure`

**Status:**
- Sections 1–8 are measured with an **automatic rule** that only approximates "right answer" (section 2).
- Section 9, judged by people, is **pending**: the team is marking `reports/manual_review.csv`.
- Read every percentage as a rough signal from small samples, not a proven accuracy.

## 1. What was tested

| Set | Size | Where it comes from | Used for |
|---|---|---|---|
| Test questions, Devanagari and English | 50 (17 mr, 17 hi, 16 en) | Drafted for this project (by the team with an AI coding assistant), written the way farmers ask; **owner review pending** | Hit rates, cut-offs, field choice |
| Same questions, romanised (Latin letters) | 34 (17 mr, 17 hi) | Same drafts, typed the way people text, e.g. "kandyavar karpa rogasathi konti favarni karavi". Reworded on 17 Dec by a team member for correct grammar and everyday farmer words; the earlier wording is kept in `eval/questions_romanised_draft_v1.jsonl` | Hit rates, cut-offs, field choice |
| Off-topic questions | 16 (5 mr, 5 hi, 6 en) | Drafted: cricket, passports and so on | "Not sure" cut-off |
| Held-out KCC records | 450 (150 per answer language) | Real KCC records **kept out of the search index**; questions are as typed by call-centre staff, mostly English | Hit rates, cut-offs |

**Search index:** all 45,000 cleaned KCC records (15,000 per answer language). Each record is embedded as **"crop: question" followed by the answer**, cut to its first 600 characters (section 3 explains why).

## 2. How "right" is decided (automatic rule, not a person)

- **Test questions:** a shown result counts as right if its crop label is one of the expected crops **and** its question or answer contains one of the expected words (for example "बोंडअळी" or "bollworm").
- **Held-out records:** a shown result counts as right if it has the same crop **and** at least 25% word overlap with the real answer.
- **Off-topic questions:** always wrong, whatever is shown.
- **"Hit@3"** means a right result is among the top 3 shown. Test-question rates count only questions that have at least one matching record in the index.

**Limits of this rule (inference):**
- It **misses** right answers that use other words or name the crop differently.
- It **accepts** wrong answers that mention the right pest for a different problem.
- The 25% overlap rule for held-out records is strict, because answers to the same problem are worded very differently.
- So the absolute numbers are uncertain. Comparisons between methods use the same rule on both sides, so they are more trustworthy.

## 3. Which text represents a record

KCC questions are mostly typed in English by call-centre staff, while the answers are in the farmer's language. We tested three ways to represent a record. The rule was written down **before** the run: a challenger replaces the default ("crop: question") only if it finds at least 3 more of the 84 test questions.

**Sample test** (2,000 records, `scripts/compare_fields.py`, ~21 API credits):

| Text embedded | Test questions found (hit@3, of 84) | Marathi, Devanagari | Hindi, Devanagari | Hindi, romanised | Marathi, romanised | English |
|---|---|---|---|---|---|---|
| crop: question (first version) | 56 | 10/17 | 15/17 | 9/17 | 6/17 | 16/16 |
| question only | 53 | 9/17 | 15/17 | 9/17 | 4/17 | 16/16 |
| **crop: question + answer** | **65** | **16/17** | 16/17 | 11/17 | 7/17 | 15/16 |

By the rule, "+ answer" won (it led by 9).

**Check on the full index**, done after the decision: raw cosine top 3, over the 40,422 records that both versions embed, using the saved query vectors (no API calls):

| Text embedded | Test questions (of 84) | Held-out KCC questions (of 450) |
|---|---|---|
| crop: question | 36 | 82 |
| crop: question + answer | **47** | 65 |
| average of both scores (checked afterwards, not used) | 43 | 84 |

**Facts:**
- "+ answer" finds 11 more farmer-style test questions.
- It finds 17 **fewer** held-out questions. Those are English questions typed by KCC staff, which match best on question text.

**Decision:** we use "+ answer", because the app's users type in Marathi and Hindi. We checked the averaging option only after seeing results, so we do not claim it is better.

## 4. Results on the test questions (full app pipeline, 45,000 records)

| Language | Written in | N | Word search hit@1 | Word hit@3 | Meaning (Param 2) hit@1 | Meaning hit@3 | Only meaning found it | Only words found it |
|---|---|---|---|---|---|---|---|---|
| Marathi | Devanagari | 17 | 59% | 82% | 29% | 53% | 1 | 6 |
| Marathi | romanised | 17 | 6% | 12% | 12% | 18% | 2 | 1 |
| Hindi | Devanagari | 17 | 65% | 76% | 59% | 71% | 2 | 3 |
| Hindi | romanised | 17 | 18% | 24% | 6% | 18% | 1 | 2 |
| English | English | 16 | 75% | 88% | 81% | 88% | 1 | 1 |

**Rewording of the romanised questions (17 Dec).** 29 of the 34 romanised questions were reworded: Marathi case endings fixed ("kapsavar", "kandyavar"), and plain farmer words used in Hindi ("dawa batao", "illi") in place of formal ones ("niyantran", "keet", "upchar"). Same index, same vectors for every other question.

| Romanised, meaning hit@3 | Old wording (16 Dec) | New wording (17 Dec) |
|---|---|---|
| Marathi | 18% (3 of 17) | 18% (3 of 17) |
| Hindi | 41% (7 of 17) | 18% (3 of 17) |

- **Fact:** the more natural Hindi wording finds fewer right answers. Word search did not change for Hindi (24%) and rose for Marathi (6% → 12%).
- **Inference, not tested:** formal words like "niyantran" (control) are closer to how KCC records are written than "dawa batao" (tell me the medicine).
- **Decision:** we keep the new wording, because it is closer to how farmers type. Going back to the old wording to get a better score would be choosing the test to fit the result.

**Compared with the first version** (crop: question, 40,422 records), meaning search hit@3 changed like this. The romanised rows use the old wording, because the first version was only measured on it:

| Language and script | First version | Now |
|---|---|---|
| Marathi, Devanagari | 41% | 53% |
| Hindi, Devanagari | 65% | 71% |
| Hindi, romanised (old wording) | 24% | 41% |
| Marathi, romanised (old wording) | 24% | 18% |
| English | 94% | 88% |

With the same wording, that is +4 of 84 questions overall. With the new wording the app finds 41 of 84. The gain in the full app is smaller than in the raw comparison in section 3, because the app also groups same advice and prefers the farmer's language.

**What the tables show (facts):**
- **Marathi in Devanagari:** word search is still better (82% vs 53% hit@3).
- **Hindi:** the two methods are close.
- **English:** both reach 88%.
- **Romanised text:** both are weak. Meaning search does better than word search there.
- On most rows, each method finds questions the other misses.

**Product decision based on this:** the app always shows the word-search list next to the meaning results.

## 5. Results on held-out KCC records

| Answer language | N | Word search hit@3 | Meaning hit@3 (now) | Meaning hit@3 (first version) |
|---|---|---|---|---|
| Marathi | 150 | 31% | 16% | 17% |
| Hindi | 150 | 20% | 27% | 27% |
| English | 150 | 19% | 15% | 19% |

These rates are low for both methods, partly because of the strict 25% overlap rule (section 2). Treat them as a lower bound and use them only to compare.

## 6. Telling farming questions from off-topic ones

| | Typical best-match score (median) |
|---|---|
| Farming test questions | 0.814 |
| Off-topic questions | 0.596 |

The highest off-topic score was 0.734. With the 17 Dec wording, 3 of the 84 farming test questions score below 0.7089.

### Cut-offs in the app (interim, 16 Dec)

The "not sure" decision uses **two thresholds on the best cosine score**. It is not a trained classifier.

| Tier | Rule | What the farmer sees | Share of questions (test / prepared / held-out / off-topic) |
|---|---|---|---|
| Sure | score ≥ 0.9387 | Up to 3 past answers | 0% / 0% / 0% / 0% |
| Weak | 0.7089 ≤ score < 0.9387 | Answers greyed, with a warning | 96% / 97% / 97% / 7% |
| Not sure | score < 0.7089 | No answers; KCC helpline 1800-180-1551 | 4% / 3% / 3% / 93% |

The shares come from the saved vectors of each set (17 Dec wording): 84 test questions, 130 prepared, 450 held-out, and 15 of the 16 off-topic questions.

**How the cut-offs were chosen:**
- **Sure (0.9387):** `scripts/calibrate.py` picked the lowest score at which at most 10% of answers are wrong by the automatic rule. No test question reaches it.
- **Weak (0.7089):** the automatic step had set 0.860, which put 78% of the 550 calibration questions under "not sure". The owner chose an interim fix instead: the lowest score that keeps almost every farming test question while letting at most 10% of off-topic questions through (1 of 16 did).
- **Consequence (fact):** today every farming question that is answered is in the "weak" tier, with a warning. We think that is the honest label, given section 4.
- **Plan:** replace both cut-offs with ones computed from human judgements (section 9, `scripts/calibrate_human.py`).

## 7. Speed, cost and model behaviour

| Item | Measured |
|---|---|
| One meaning search, including the Param 2 call | median 445 ms, 95th percentile 520 ms (first run); median 766 ms, 95th percentile 2,245 ms (second run, later the same day). The difference is mostly the API's response time on the day. |
| Param 2 call alone, one query | median 551 ms, worst 969 ms over 10 calls |
| Vector size | 2,048 numbers, returned already normalised |
| Same text sent twice | cosine 1.000 (stable) |
| Query vs document mode, same text | cosine 1.000 (no difference found) |
| Same meaning, English vs Indian language | 0.853 and 0.830, vs 0.413 and 0.432 for unrelated text |
| Longest text tested | 4,000 characters, OK |
| API credits for the current index | 292.19 for 45,000 records (question + answer) |
| API credits used in total by 17 Dec | about 413 by our call log: the first index (74.09), field test, two evaluation runs, prepared questions, saved examples, the section 10 experiments (about 3.4), re-embedding the reworded questions (about 7). The portal's budget was raised to unlimited during the day. |
| Cost to us in rupees | ₹0: the organisers provide the API; hosting is on a free tier |

## 8. Failures worth knowing about

- **Marathi in Devanagari:** onion blight ("कांद्यावर करपा रोगासाठी कोणती फवारणी करावी"), pigeon pea pod borer, chickpea pod borer, sugarcane fertiliser, pomegranate oily spot, banana leaf blight, turmeric rhizome rot and brinjal shoot and fruit borer find no right result in the meaning top 3.
- **Hindi in Devanagari:** wheat yellow rust, chickpea pod borer, mustard aphid, onion thrips and maize fall armyworm find no right result in the meaning top 3.
- **Romanised Marathi and Hindi:** most questions find nothing right, for example "harbharyala ghate ali lagli ahe kay karave".
- **English:** "Pod borer attack in gram what to spray" and "Fruit fly control in mango or pomegranate" miss.
- **Fixed by the new field:** the Marathi pink bollworm question used to rank "red leaves on cotton" first. It now gets three pink bollworm records.
- The full list of misses is in `reports/EVALUATION_DRAFT.md` section 5.

## 9. Judged by people (pending)

Status: `reports/manual_review.csv` (regenerated for the current index) has the top 3 word-search and top 3 meaning results for each of the 84 test questions. The team marks every row 0 (wrong), 1 (partly right) or 2 (right). Then:

```bash
python3 scripts/calibrate_human.py --write
```

That command writes `reports/HUMAN_EVAL.md` (hit rates as judged by people) and sets the cut-offs from those judgements. It uses saved vectors and makes no API calls. This section will be replaced with those results.

The CSV was made before the 17 Dec rewording, so its romanised rows hold the old wording. Their vectors are kept (`eval/questions_romanised_draft_v1.jsonl`, saved as source `eval_old`, never suggested to farmers) so the marks still line up with the scores.

## 10. Experiments run but not shipped (17 Dec)

Two ideas to find better answers were tested on 17 Dec with `scripts/experiments.py`. The numbers below use the reworded romanised questions (section 4). Full table: [`reports/experiments.md`](reports/experiments.md). **The app does not use either one.** A team member was already marking the current results by hand (section 9), and changing the ranking would have made those marks out of date.

The rule was written down before the run: a change counts only if it finds at least 3 more of the 84 test questions, at least 3 points more of the held-out questions, and lets no more off-topic questions through.

| Variant | Test questions (of 84) | Held-out (of 450) | Off-topic above the weak cut-off (of 16) | Meets the rule |
|---|---|---|---|---|
| Current app (meaning search) | 41 | 86 (19.1%) | 1 | – |
| A. Rank fusion of meaning and word lists (no extra model calls) | 51 (+10) | 115 (25.6%) | 1 (unchanged) | yes |
| B1. Query sent as "crop: question" (crop found by word rules) | 58 (+17) | 109 (24.2%) | 1 | yes |
| B2. Query prefixed with "FARMER ASKED ABOUT" | 23 (−18) | 47 (10.4%) | 7 | no |

**Facts:**
- **B1** is the biggest gain. It mirrors how records were embedded ("crop: question" + answer). Of the questions it changed, 18 test questions improved and 1 got worse (sign test p < 0.001).
- **Rank fusion** gains on both sets: held-out 45 better and 16 worse (p < 0.001); test questions 11 better and 1 worse (p = 0.01). With the old romanised wording the test gain was smaller (10 vs 5, p = 0.30).
- **B2** makes results much worse and lets 7 of 16 off-topic questions through.

**Cautions:**
- The automatic "right answer" rule checks the crop, and B1 pushes results toward the crop it names. Part of B1's gain on this measure is therefore built in.
- B1 raises the typical score from 0.814 to 0.880, so the cut-offs would have to be set again.
- The 84 test questions have been used several times now (section 11).
- Combining A and B1 was not tested.

**Opinion:** B1, followed by rank fusion, is the first thing to adopt after the competition, once there are new marks by people and a fresh test set.

## 11. Limits of this evaluation

- **Small samples.** There are 17 questions per language and script, so one question moves a rate by about 6 points.
- **Test questions were drafted by us**, not collected from farmers, and are not yet reviewed by a native speaker. Real farmer questions are messier: spelling mistakes, mixed languages, local crop names.
- **The same 84 questions were used to choose the text field and the cut-offs, and to report results.** There was no separate untouched test set, so the numbers are likely a little optimistic.
- **The automatic "right answer" rule is a proxy** (section 2). Human judgements (section 9) will replace it.
- **Only problems KCC has answered before can be found.**
- **Romanised input works poorly.** Farmers who type Marathi or Hindi in English letters will mostly get "weak" or poor results.
- **No farmer has used the app yet.** These are offline tests, not a field study.

## 12. Reproduce

```bash
python3 scripts/compare_fields.py --batch 128
```
```bash
python3 scripts/evaluate.py --vectors-dir data
```
```bash
python3 scripts/calibrate.py
```
```bash
python3 scripts/experiments.py
```
```bash
python3 scripts/calibrate_human.py
```

The first three embed text through Param 2, and every call is logged in `logs/model_calls.jsonl`. `calibrate_human.py` uses only saved vectors.
