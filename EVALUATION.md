# Evaluation: Kisan Sawal

All numbers are from **real Param 2 Embedding vectors**, measured on 16 and 17 Dec 2026. Sections 4–6 describe the app as shipped on 17 Dec (section 10 says what changed). Nothing here comes from the development stand-in.
Raw output:
- `reports/EVALUATION_DRAFT.md` (written by `scripts/evaluate.py`)
- `reports/field_choice.md` (which text to embed)
- `reports/api_probe.md`
- `config.json` → `not_sure`

**Status:**
- Sections 1–8 and 10–11 are measured with an **automatic rule** that only approximates "right answer" (section 2).
- **Most honest single number:** section 11, questions never used for tuning: right answer in the top 3 for 22 of 36 (61%).
- Section 9: no person marked the review sheet in time. An AI assistant (Claude, not part of the product) judged all 475 shown results instead: right answer in the top 3 for 54 of 84 questions (64%) with Best matches, 46 (55%) with words alone. Romanised Marathi and Hindi are the weak spot. Human marks are still pending.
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

## 4. Results on the test questions (the app as shipped on 17 Dec, 45,000 records)

On 17 Dec two changes tested in section 10 were switched on in the app: the question is sent to Param 2 as **"crop: question"** when word rules find exactly one crop name, and the "Best matches" list **merges the meaning and word rankings** (rank fusion). Numbers below are for that app. Word search alone did not change.

| Language | Written in | N | Word search hit@1 | Word hit@3 | Best matches (Param 2 + words) hit@1 | Best matches hit@3 | Only best matches found it | Only words found it |
|---|---|---|---|---|---|---|---|---|
| Marathi | Devanagari | 17 | 59% | 82% | 71% | 88% | 2 | 1 |
| Marathi | romanised | 17 | 6% | 12% | 18% | 35% | 4 | 0 |
| Hindi | Devanagari | 17 | 65% | 76% | 76% | 88% | 2 | 0 |
| Hindi | romanised | 17 | 18% | 24% | 24% | 35% | 3 | 1 |
| English | English | 16 | 75% | 88% | 88% | 94% | 2 | 1 |

**How the app got here** (right answer in the top 3, of 84 test questions):

| Version | Found |
|---|---|
| 16 Dec, records embedded as "crop: question", romanised questions in old wording | 41 |
| 16 Dec, records embedded as "crop: question" + answer (section 3), old wording | 45 |
| Same, romanised questions reworded on 17 Dec (see below) | 41 |
| **17 Dec, shipped: + "crop: question" query wording + rank fusion** | **57** |

**Facts:**
- The shipped app beats word search on every row. Before, word search was ahead for Marathi in Devanagari (82% vs 53%).
- Romanised questions are still the weakest (35%).
- **The shipped combination was not one of the variants fixed before the section 10 run**, which tested each change alone. It was measured after shipping, on the same 84 questions used to choose everything else, so 57 is likely optimistic. The human marks (section 9) are made on this shipped version.

**Rewording of the romanised questions (17 Dec).** 29 of the 34 romanised questions were reworded: Marathi case endings fixed ("kapsavar", "kandyavar"), and plain farmer words used in Hindi ("dawa batao", "illi") in place of formal ones ("niyantran", "keet", "upchar"). With the pipeline of that time, Hindi romanised meaning hit@3 fell from 41% (7 of 17) to 18% (3 of 17); Marathi stayed at 18%. We kept the new wording, because it is closer to how farmers type; going back to the old wording for a better score would be choosing the test to fit the result. The earlier wording is kept in `eval/questions_romanised_draft_v1.jsonl`.

**Product decision:** the app still shows the word-search list next to "Best matches", so a farmer can compare.

## 5. Results on held-out KCC records

| Answer language | N | Word search hit@3 | Best matches hit@3 (shipped, 17 Dec) | Meaning hit@3 (16 Dec) | Meaning hit@3 (first version) |
|---|---|---|---|---|---|
| Marathi | 150 | 31% | 35% | 16% | 17% |
| Hindi | 150 | 20% | 29% | 27% | 27% |
| English | 150 | 19% | 19% | 15% | 19% |

These rates are low for every method, partly because of the strict 25% overlap rule (section 2). Treat them as a lower bound and use them only to compare.

## 6. Telling farming questions from off-topic ones

| | Typical best-match score (median) |
|---|---|
| Farming test questions | 0.880 |
| Off-topic questions | 0.596 |

The highest score among these 16 off-topic questions was 0.734 (0.776 among the fresh ones, section 11). With the shipped app, none of the 84 farming test questions scores below 0.7089. Off-topic questions name no crop, so their scores did not change.

### Cut-offs in the app (interim, 16 Dec)

The "not sure" decision uses **two thresholds on the best cosine score**. It is not a trained classifier.

| Tier | Rule | What the farmer sees | Share of questions (test / prepared / held-out / off-topic) |
|---|---|---|---|
| Sure | score ≥ 0.9387 | Up to 3 past answers | 1% / 0% / 0% / 0% |
| Weak | 0.7089 ≤ score < 0.9387 | Answers greyed, with a warning | 99% / 99% / 97% / 7% |
| Not sure | score < 0.7089 | No answers; KCC helpline 1800-180-1551 | 0% / 1% / 3% / 93% |

The shares come from the saved vectors of each set (shipped app, 17 Dec): 84 test questions, 130 prepared, 450 held-out, and 15 of the 16 off-topic questions.

**How the cut-offs were chosen:**
- **Sure (0.9387):** `scripts/calibrate.py` picked the lowest score at which at most 10% of answers are wrong by the automatic rule (16 Dec). One test question reaches it in the shipped app.
- **Weak (0.7089):** the automatic step had set 0.860, which put 78% of the 550 calibration questions under "not sure". The owner chose an interim fix instead: the lowest score that keeps almost every farming test question while letting at most 10% of off-topic questions through (1 of 16 did).
- **Consequence (fact):** almost every farming question that is answered is in the "weak" tier, with a warning. We think that is the honest label, given section 4.
- **Plan:** replace both cut-offs with ones computed from human judgements (section 9, `scripts/calibrate_human.py`).

## 7. Speed, cost and model behaviour

| Item | Measured |
|---|---|
| One search, including the Param 2 call | 16 Dec: median 445 ms, 95th percentile 520 ms (first run); median 766 ms, 95th percentile 2,245 ms (second run). 17 Dec, shipped app (whole search: Param 2 call, cosine, word search, fusion), 10 searches: median 473 ms, 95th percentile 838 ms. Most of the variation is the API's response time. |
| Param 2 call alone, one query | median 551 ms, worst 969 ms over 10 calls |
| Vector size | 2,048 numbers, returned already normalised |
| Same text sent twice | cosine 1.000 (stable) |
| Query vs document mode, same text | cosine 1.000 (no difference found) |
| Same meaning, English vs Indian language | 0.853 and 0.830, vs 0.413 and 0.432 for unrelated text |
| Longest text tested | 4,000 characters, OK |
| API credits for the current index | 292.19 for 45,000 records (question + answer) |
| API credits used in total by 17 Dec | about 426 by our call log: the first index (74.09), field test, two evaluation runs, prepared questions, saved examples, the section 10 experiments (about 3.4), re-embedding the reworded questions (about 7) and the prepared questions in the "crop: question" wording. The portal's budget was raised to unlimited during the day. |
| Cost to us in rupees | ₹0: the organisers provide the API; the demo runs on the owner's laptop with a free Cloudflare tunnel |

## 8. Failures worth knowing about (app as shipped, 17 Dec)

Questions where no right answer is in the "Best matches" top 3 (automatic rule):
- **Marathi in Devanagari (2 of 17):** chickpea pod borer ("हरभऱ्याला घाटे अळी लागली आहे काय करावे") and tomato leaf curl.
- **Hindi in Devanagari (2 of 17):** chickpea pod borer and maize fall armyworm.
- **English (1 of 16):** "Fruit fly control in mango or pomegranate" (only 5 matching records exist).
- **Romanised Marathi and Hindi (22 of 34):** most still miss, for example "harbharyala ghate ali lagli ahe kay karave" and "aloo me jhulsa rog ki dawa batao". Typing in Latin letters is the app's weakest case.
- **Fresh questions (section 11):** wrong problem on the right crop is the usual miss (tomato blight → capsicum fertiliser; wheat rust → wheat wilt); a few go to the wrong crop (groundnut white grub → mango).
- **Off-topic questions that get past "not sure":** "मोबाईल रिचार्ज कसा करायचा" (mobile recharge), "पनीर की सब्जी कैसे बनाएं" (paneer recipe), "मेरे फोन की स्क्रीन टूट गई है" (broken phone screen) and one of the original 16 (section 6). They see greyed answers with a warning and the helpline.
- **Fixed since 16 Dec:** the Marathi pink bollworm question used to rank "red leaves on cotton" first; it now gets pink bollworm records. Marathi onion blight, pigeon pea pod borer, sugarcane fertiliser, pomegranate oily spot, wheat yellow rust (Hindi), mustard aphid and onion thrips (Hindi) are now found.
- The full list of misses is in `reports/EVALUATION_DRAFT.md` section 5 and `reports/fresh_eval.md`.

## 9. Judged by people (pending), and by an AI assistant

Status: `reports/manual_review.csv` (regenerated on 17 Dec for the shipped app, before any marks were made) has the top 3 word-search and top 3 "Best matches" results for each of the 84 test questions (method `meaning` in the CSV). The team marks every row 0 (wrong), 1 (partly right) or 2 (right). Then:

```bash
python3 scripts/calibrate_human.py --write
```

That command writes `reports/HUMAN_EVAL.md` (hit rates as judged by people) and sets the cut-offs from those judgements. It uses saved vectors and makes no API calls. This section will be replaced with those results.

### 9a. Judged by an AI assistant (17 Dec), not by people

No person had time to mark the sheet before the deadline, so at the owner's request Claude (the AI coding assistant used to build the project; **not part of the product**, no Param 2 calls) judged all 475 rows: `reports/ai_review.csv`, summary in `reports/AI_JUDGED_EVAL.md`. Rule: 2 = the past answer addresses the asked problem on the asked crop; 1 = related; 0 = different crop or problem, or no advice. Treat it as one careful reader's opinion, not as ground truth.

| Right answer (2) in the top 3 | Best matches (Param 2 + words) | Words only |
|---|---|---|
| All 84 questions | **54 (64%)** | 46 (55%) |
| English (16) | 100% | 81% |
| Hindi, Devanagari (17) | 94% | 71% |
| Marathi, Devanagari (17) | 76% | 82% |
| Hindi, romanised (17) | 41% | 29% |
| Marathi, romanised (17) | 12% | 12% |

What it shows: in Devanagari and English, meaning search usually finds a right past answer; for Marathi in Devanagari, word search alone did slightly better on these 17 questions. Questions typed in English letters (romanised) mostly fail, Marathi worst: the corpus has almost no romanised Marathi. Counting "partly right" too, Best matches reach 64 of 84 (76%). Rows: 211 right, 59 partly, 205 wrong.

The cut-offs were **not** changed from these judgements (reason in `reports/AI_JUDGED_EVAL.md`). If people mark `reports/manual_review.csv` later, `scripts/calibrate_human.py` turns those into the human results.

The vectors of the romanised questions in their old wording are also kept (`eval/questions_romanised_draft_v1.jsonl`, source `eval_old`, never suggested to farmers), so the 16 Dec numbers can be reproduced.

## 10. Experiments, then shipped (17 Dec)

Two ideas to find better answers were tested on 17 Dec with `scripts/experiments.py`. The numbers below use the reworded romanised questions (section 4). Full table: [`reports/experiments.md`](reports/experiments.md). They were run as report-only, because marking by hand (section 9) was planned on the existing ranking. The marking had not started yet, so the owner then decided to ship both (A and B1) the same day. The table below compares each change alone against the app of that time; section 4 gives the shipped combination (57 of 84).

The rule was written down before the run: a change counts only if it finds at least 3 more of the 84 test questions, at least 3 points more of the held-out questions, and lets no more off-topic questions through.

| Variant | Test questions (of 84) | Held-out (of 450) | Off-topic above the weak cut-off (of 16) | Meets the rule |
|---|---|---|---|---|
| App of that time (meaning search) | 41 | 86 (19.1%) | 1 | – |
| A. Rank fusion of meaning and word lists (no extra model calls) | 51 (+10) | 115 (25.6%) | 1 (unchanged) | yes |
| B1. Query sent as "crop: question" (crop found by word rules) | 58 (+17) | 109 (24.2%) | 1 | yes |
| B2. Query prefixed with "FARMER ASKED ABOUT" | 23 (−18) | 47 (10.4%) | 7 | no |

**Facts:**
- **B1** is the biggest gain. It mirrors how records were embedded ("crop: question" + answer). Of the questions it changed, 18 test questions improved and 1 got worse (sign test p < 0.001).
- **Rank fusion** gains on both sets: held-out 45 better and 16 worse (p < 0.001); test questions 11 better and 1 worse (p = 0.01). With the old romanised wording the test gain was smaller (10 vs 5, p = 0.30).
- **B2** makes results much worse and lets 7 of 16 off-topic questions through.

**Cautions:**
- The automatic "right answer" rule checks the crop, and B1 pushes results toward the crop it names. Part of B1's gain on this measure is therefore built in.
- B1 raises the typical score from 0.814 to 0.880. The interim cut-offs still separate farming from off-topic questions (section 6); they will be set again from the human marks.
- The 84 test questions have been used several times now (section 12). Section 11 checks the shipped app on fresh questions.
- Combining A and B1 was not in the fixed plan; it was measured only after shipping (section 4). The app also keeps its "same advice" grouping, so the fusion step merges groups with the word list rather than single records.

**After shipping:** on the fresh questions of section 11, the shipped app found 22 of 36 against 20 of 36 for the 16 Dec app. The change did not hurt there, but most of the gain seen on the 84 questions came from tuning on them. **Opinion:** keep it, and treat the 57 of 84 as an upper bound.

## 11. Fresh test set (17 Dec): questions never used for any choice

Because the 84 test questions were used to choose everything above, we wrote **36 new farming questions and 8 new off-topic questions**. They use crop and problem pairs not in the 84, in Marathi, Hindi and English, with 6 romanised. They were committed to git, together with the plan for reporting them (`scripts/eval_fresh.py`, commit `388d7fc`), **before their first run**. They were run once. Nothing in the app was changed because of the result. Full table, question by question: [`reports/fresh_eval.md`](reports/fresh_eval.md).

| Language | Written in | N | App as shipped (17 Dec) | App of 16 Dec | Word search alone |
|---|---|---|---|---|---|
| Marathi | Devanagari | 10 | 5 | 5 | 4 |
| Marathi | romanised | 3 | 1 | 0 | 1 |
| Hindi | Devanagari | 10 | 5 | 4 | 6 |
| Hindi | romanised | 3 | 1 | 1 | 0 |
| English | English | 10 | 10 | 10 | 8 |
| **All** | | **36** | **22 (61%)** | 20 (56%) | 19 (53%) |

**Facts:**
- On questions it was not tuned on, the shipped app finds a right answer in the top 3 for **61%**, against 68% (57 of 84) on the tuning questions.
- The 17 Dec changes gain **2 questions** here (22 vs 20), much less than the 16 they gained on the tuning questions. The large gain in section 4 was mostly an effect of tuning on the same questions. On this sample, the honest estimate of the improvement is "small, possibly none".
- English is strong (10 of 10). Marathi and Hindi in Devanagari find about half. Hindi word search alone does slightly better than the app here (6 vs 5).
- No fresh farming question was sent to "not sure" (0 of 36).
- **3 of the 8 fresh off-topic questions scored above the "weak" cut-off** (0.7089): "मोबाईल रिचार्ज कसा करायचा" (mobile recharge, 0.776), "पनीर की सब्जी कैसे बनाएं" (paneer recipe, 0.727) and "मेरे फोन की स्क्रीन टूट गई है" (broken phone screen, 0.710). They would see greyed answers with a warning instead of "not sure". Together with section 6, that is 4 of 24 off-topic questions (17%), not the 1 of 16 the cut-off was chosen on.
- Typical misses: wrong problem on the right crop (tomato blight → capsicum fertiliser; wheat rust → wheat wilt), and some wrong crop (groundnut white grub → mango).

**Limits:** these questions are written by the same team, not by farmers; 36 questions is a small sample (one question = about 3 points); the automatic rule is still a proxy.

## 12. Limits of this evaluation

- **Small samples.** There are 17 questions per language and script, so one question moves a rate by about 6 points.
- **Test questions were drafted by us**, not collected from farmers, and are not yet reviewed by a native speaker. Real farmer questions are messier: spelling mistakes, mixed languages, local crop names.
- **The same 84 questions were used to choose the text field and the cut-offs, and to report results.** Section 11 adds a small untouched set (36 questions): there, the shipped app scores 61% against 68% on the tuning questions, and the 17 Dec gain shrinks from 16 questions to 2.
- **The automatic "right answer" rule is a proxy** (section 2). Human judgements (section 9) will replace it.
- **Only problems KCC has answered before can be found.**
- **Romanised input works poorly.** Farmers who type Marathi or Hindi in English letters will mostly get "weak" or poor results.
- **No farmer has used the app yet.** These are offline tests, not a field study.

## 13. Reproduce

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
python3 scripts/eval_fresh.py
```
```bash
python3 scripts/calibrate_human.py
```

All but the last call Param 2, and every call is logged in `logs/model_calls.jsonl`. `evaluate.py --use-saved-vectors` reuses the saved query vectors and makes no API calls; `calibrate_human.py` uses only saved vectors. After the API ends (17 Dec 2026, 9 pm IST, extended from 6 pm), only those two can be re-run.
