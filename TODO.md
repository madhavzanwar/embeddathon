# TODO.md — shared to-do list (owner + teammate). Tick items only when tested.

## Decisions waiting on the owner
- [ ] Switch corpus source to the larger KCC archive (`AnmolNimmala0/kcc-farmer-query-transcripts`, 17.5M rows) — see DATA.md "Alternative sources (15 Dec re-check)".
- [ ] Teammate's name for README credits; confirm both registered by 16 Dec 5 pm.

## Waiting for the Param 2 API (key + docs delayed by organisers' glitch)
- [ ] Fill the real call in `app/param2.py` (TODO(API-FORMAT)); no guessing.
- [ ] Run `scripts/probe_api.py`: speed (texts/s), batch limit, max text length, vector size, rate limits, query-vs-document prefix.
- [ ] From measured speed, set corpus size: time = records ÷ texts-per-second. Target 30–50k if it fits in ~2 h of embedding.
- [ ] **VERIFY LATER: cross-script matching.** Devanagari and romanised queries must find Latin-typed KCC questions. Unverified until Param 2 runs.
- [ ] Compare `embed_text` (crop: question) vs `embed_text_q` (question only) on a 2k sample before embedding everything.
- [ ] Calibrate the "not sure" cut-off from real scores (`scripts/calibrate.py`).
- [ ] Capture saved example results (`scripts/capture_examples.py`), labelled with date.

## USP 1 — per-script honesty report (build first)
- [ ] Evaluation split by script: Devanagari / romanised / English, per language.
- [ ] Fair word baseline: drop filler words ("कसे करावे", "कैसे करें", "how to") from BM25 queries — seen in the Marathi screenshot, where an unrelated answer won on filler words.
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
- [ ] Calibrated cut-off + top1–top3 margin.
- [ ] Greyed "weak match" tier shown with the helpline.
- [ ] Crop / state filter chips so the farmer narrows instead of hitting a dead end.

## USP 3 — officer theme board (only after USP 1–2 are tested and Param 2 numbers are good)
- [ ] Group calls by district + month into themes using Param 2 vectors.

## Before submission
- [ ] Re-verify KCC licence and schema on data.gov.in.
- [ ] `scripts/check_submission.py` passes; secret scan; private-window test; push and submit by 17 Dec 6 pm IST (deadline unchanged).
