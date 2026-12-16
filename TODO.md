# TODO.md — shared to-do list (owner + teammate). Tick items only when tested.

## Decisions waiting on the owner
- [x] Switch corpus source to the larger KCC archive (done 15 Dec; see DATA.md).
- [ ] Teammate's name for README credits; confirm both registered by 16 Dec 5 pm.

## Waiting for the Param 2 API (key + docs delayed by organisers' glitch)
Checklist: `API_DAY.md`. One resumable command: `python scripts/api_day.py` (rehearsed on the stand-in with `--rehearsal`).
- [x] Runbook built 15 Dec: preflight → probe → length check → field comparison → plan → resumable embedding → smoke → evaluate → calibrate → examples → README call table → submission check.
- [x] Embedding saves progress every 5 batches and on any error; a re-run resumes; a changed corpus or field is refused (fingerprint).
- [ ] Fill the real call in `app/param2.py` (TODO(API-FORMAT)); no guessing. Add a query/document prefix there only if the docs say so.
- [ ] Note the API facts (batch limit, length limit, quota, prefix rules) in NOTES.md. Check the daily quota covers about 51k texts.
- [ ] Corpus size is set by `plan` from measured speed (70% of measured texts/s × budget hours). Target 30–50k.
- [ ] **VERIFY LATER: cross-script matching.** Devanagari and romanised queries must find Latin-typed KCC questions. Unverified until Param 2 runs.
- [x] Field comparison script (`scripts/compare_fields.py`, rule fixed in advance: winner must lead by ≥ 3 hits). [ ] Run on Param 2 (runbook step `compare`).
- [ ] Calibrate the "not sure" cut-off from real scores (`scripts/calibrate.py`).
- [ ] Capture saved example results (`scripts/capture_examples.py`), labelled with date.

## After the API ends (17 Dec 6 pm IST)
- [x] Prepared questions (16 Dec): `scripts/cache_queries.py` embeds about 676 likely questions (130 hand-written in `data/prepared_questions.jsonl`, the eval questions, 450 held-out) with Param 2; after the API ends an exact match (spaces/capitals/end punctuation ignored) still gets a real meaning search, others get word search + prepared-question buttons. Runbook step `prepare` runs right after `smoke`.
- [ ] Owner: review the 130 prepared questions (`data/prepared_questions.jsonl`, DRAFT) and the Marathi/Hindi notice wording in `app/static/app.js` (`sugg`, `codes`). Add questions judges are likely to type.
- [ ] Doubt question: may the demo use Param 2 vectors made before the API ended? (We believe yes: same model, no other model; say it openly in README.)

## USP 1 — per-script honesty report (build first)
- [x] Evaluation split by script: Devanagari / romanised / English, per language.
- [x] Fair word baseline (`app/textutil.py`): drop filler words ("कसे करावे", "कैसे करें", "how to") from BM25 queries — seen in the Marathi screenshot, where an unrelated answer won on filler words.
- [ ] Owner reviews the 50 + 16 draft questions; add real farmer phrasing (FarmerChat India queries are a candidate test source, English only).
- [ ] Report failures verbatim.

## USP 2 — consensus answers (build second)
- [x] Group same advice among close candidates (`app/consensus.py`, rule-based, no model): same answer language + same crop label, advice words after the "for control of …" marker, Jaccard ≥ 0.35, within 0.10 cosine of the best match; exact duplicate answers always join. Card shows "N past calls · years" + expandable list. 15 Dec.
- [x] Recency: small capped bonus (max 0.02, 2015→2023). Date already on every card.
- [x] Dose chip ("has a dose: check the label"), number + unit regex, Latin and Devanagari digits.
- [ ] TUNE ON PARAM 2: `consensus.max_gap_from_top1` (0.10 is a guess; cosine scales differ by model) and how often groups form. With stand-in vectors only 4 of 900 cards grouped (stand-in candidates are word-hash neighbours); we can't know the real rate until the API works.
- [ ] Owner: review the Marathi/Hindi wording of the group line and dose chip.
- [ ] Optional later: banned-pesticide flag, only from the official CIB&RC list (not checked yet).
- [ ] Check on a real phone that "अॅ" renders (headless Chromium showed a dotted circle in "अॅन्ट्राकॉल").

## "Not sure" gap
- [ ] More records (see corpus size above).
- [x] Three tiers (15 Dec): sure / weak (greyed cards + helpline box) / none ("not sure" screen). A small top1–top3 margin demotes sure → weak, never to none.
- [x] `scripts/calibrate.py` picks both cut-offs from labelled queries: draft (crop + expected word in top 3), held-out (same crop + ≥ 25% answer-word overlap), out-of-scope (always wrong). Defaults: sure ≤ 10% wrong, weak band ≤ 50% wrong and ≥ 5 queries. Fixed 15 Dec: in-scope questions with a WRONG top answer used to count as "correct" in calibration.
- [ ] RUN ON PARAM 2: `python scripts/calibrate.py` (writes config.json). Stand-in dry run works (`--standin-dry-run`, writes nothing).
- [ ] Opinion, owner to decide: 10% / 50% are starting values. 100 hand-written queries + 450 held-out is a small sample; say so in EVALUATION.md.
- [x] Crop / state chips on results screens (labels from the 20 nearest candidates; "Others" and number labels left out). Filtered search re-ranks inside that crop/state only.
- [x] Chips NOT offered on the "not sure" screen: a filter only removes candidates, so it can never lift a "not sure" into an answer. Only "clear my filter" is shown there.
- [ ] Owner: review Marathi/Hindi crop and state names in `app/static/labels.js` (46 crops, 24 states; others show the English KCC label).
- [ ] Idea, not built: on "not sure", show word-search matches as a clearly separate "calls with your words (not checked)" list. Needs its own check of how often those are wrong.

## USP 3 — officer board (15 Dec, page `/board`)
- [x] Real call volumes from the 14.2M-row archive (`scripts/aggregate_calls.py` → `data/call_counts.json`): monthly chart on a true time axis (missing months shown as gaps, not zero), top crops, top query types. Places missing from the archive say "no call counts".
- [x] Themes: greedy densest-first grouping of the selection's stored vectors (no extra API calls); cut-off = 0.99 quantile of pairwise cosines in the selection (relative, adapts to the model's scale). Labels = crop + distinctive words (tf × idf, staff words/typos skipped) + one typical question and answer, word for word. Marked "sample, not call volume".
- [ ] RE-CHECK ON PARAM 2: theme quality (stand-in themes mix topics, e.g. "Brinjal: sucking, cabbage, grub"), and whether 0.99 / min 5 suit real vectors.
- [ ] Open Doubt question: is grouping stored Param 2 vectors (a fixed rule, no training) allowed? We believe yes (not a classifier), but ask.
- [ ] Opinion, owner to decide: board UI is English only (for officers).
- [ ] Known data limits shown to users: KCC crop labels are sometimes wrong (a "Bengal Gram" theme showed a sugarcane question); "Others" is the largest crop label.

## Before submission
- [ ] Re-verify KCC licence and schema on data.gov.in.
- [ ] `scripts/check_submission.py` passes; secret scan; private-window test; push and submit by 17 Dec 6 pm IST (deadline unchanged).
