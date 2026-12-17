# TODO.md — shared to-do list (owner + teammate). Tick items only when tested.

> **Working document from planning and building (15–17 Dec 2026), kept as an honest record; parts are out of date.** Current state of the product: `README.md`; results: `EVALUATION.md`.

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

## UI design (UI session, from the 15 Dec inspection at 360×800 and 1280×800)
- [x] 0. Global look: design tokens (warm canvas, white cards, sage tint, earthy green, amber notes, crimson call), self-hosted Plus Jakarta Sans + Noto Sans Devanagari (OFL, no CDN), Devanagari line-height, slimmer stand-in banner (same text).
- [x] 1. Cards: year pill at the top; meta split into place and crop lines; crop/state via `labelFor` (now English in mr/hi); `lang` attribute on answer and question from `answer_lang`; "show more" for answers over ~40 words (full text stays in the page, never cut).
  Done 16 Dec as the "bold sunlight" redesign (owner picked it from three mockups): green date column (year + day/month) on each card; answer first, clamped to 4 lines with a "Read full answer" button that only appears when text is cut (full text always in the page); asked question, language badge, crop · district, state on one meta line; same look on home, not-sure screen, loading and the officer board. **Owner review: new draft strings in `app.js`** — `more`/`less` ("पूर्ण उत्तर वाचा"/"कमी दाखवा", "पूरा जवाब पढ़ें"/"कम दिखाएँ") and short month names `mon` for mr/hi.
- [x] 2. Weak tier: opacity 0.75 removed (meta was 3.8:1, badges 3.7:1); weak cards keep full contrast and get the amber left edge of the "may not match" box. No per-card label added (would be new mr/hi copy; owner can ask for it). Muted text #6F7A6F → #5F6B60 (passes 4.5:1 on all surfaces); text box border #869180 (3.3:1).
- [x] 3. Not-sure screen: header strip with back pill, calm card (sage phone icon, title, text, big call button), the farmer's own question repeated (existing "question asked" label). Still no crop/state chips (deliberate). Not added: a "try other words" button (new mr/hi copy; owner can ask).
- [x] 4. Loading state: results screen opens at once with static placeholder cards (no animation) and the existing "searching" text, announced via `role=status`; `aria-busy`; only the newest request paints (Back or a newer search wins). Open: a network error still lands on the "not sure" screen (safe: call button) with no message; a localised error text would be new mr/hi copy.
- [x] 5. Accessibility: language buttons `aria-pressed` + `lang` (radiogroup role dropped: it needs arrow-key handling and a name we have no string for); tabs `role=tab`/`aria-selected`/roving tabindex/arrow keys, cards `role=tabpanel`; filter rows `role=group` named by their label, chips `aria-pressed`; `lang` on answers (`answer_lang`), on English place names and on the farmer's question; ✕ hidden from screen readers; summary 44px; focus moves to the loading text, then the weak box or first card, the not-sure title, or the ask title on Back. Open: results screen has no heading (would need a new string); questions have no language field, so no `lang` on them.
- [x] 6. Results layout: on phones (≤560px) each filter row is one sideways-scrolling line (cut-off chip shows there is more; chosen chip scrolled into view). First card at 360×800: 379→339px (sure), 523→339px (many chips), 575→529px (weak: the weak box itself is the main message).
- [x] 7. Board on phones: filters static 2×2 grid at ≤640px (still sticky on desktop); no counts → chart, axis, table and bar lists hidden, only the note; month readout under the chart by mouse, tap/drag and keyboard (arrows, PageUp/Down, Home/End), gaps read "no data in archive"; tags never wrap; theme text 17px (16px on phones).
- [x] 8. Branding: own drawn SVG mark (green speech bubble with a sprout, `app/static/logo.svg`), next to the title on both pages (hidden from screen readers, the title says it) and as the tab icon. No AI image, no external file.
- [x] 9. Home / ask screen polish (owner spec, 16 Dec): title, subtitle and language pills in a sage top band; question box and search button in a white card; calm example cards; disclaimer as a cream bar. Only existing elements (no new helpline link, board link or mic: none exist; mic is forbidden). Check 360/390/1024 in mr/hi/en, search box and button above the fold. Done: search button bottom at 430–470px (above the fold even at 360×640); textarea border #869180 (spec #CFD7C3 is 1.4:1, needs 3:1); language pills 40px (spec 36px) for tap size; helpline number never splits across lines.

### UI requests (backend side; the UI must not change answer text)
Full details for the backend side (where in the code, proposed shape, checks): `HANDOVER_BACKEND.md`. (The Dockerfile issue it mentions is fixed in `7c0fecc`.)
- [x] a. (done 16 Dec: also अॉ/आॅ→ऑ, अा→आ; 672 corpus + 7 held-out rows; `answer` and `embed_text` untouched, vectors unaffected; word search now treats both spellings alike. Real phone not checked.) `answer_display`: map "अ" + "ॅ" (U+0905 U+0945) to "ॲ" (U+0972). 669 of 45,000 answers use the two-character form; it shows a dotted circle in FreeSans and also in Noto Sans Devanagari (tested), so a font cannot fix it.
- [x] b. (done 16 Dec: codes are the class names `Prepared`, `Saved`, `ApiEnded`, `ApiUnavailable`, `RateLimited`, `NotConfigured`; Marathi/Hindi text in `app.js` `codes`, DRAFT for owner review.) `/api/search`: add `notice_code` (e.g. `no_vectors`, `api_down`, `saved`) next to `notice`, so the UI can show the notice in Marathi/Hindi (now English only).
- [x] c. (done 16 Dec: "Kisan Call Centre query archive, 2017–2021 (Ministry of Agriculture & Farmers Welfare, GODL-India; copy: Hugging Face …)"; `scripts/aggregate_calls.py` writes it too.) `/api/board` volumes `source`: a public source name instead of the internal path `data/raw/kcc_full (1000 parquet parts)`.

## Before submission
- [ ] Re-verify KCC licence and schema on data.gov.in.
- [ ] `scripts/check_submission.py` passes; secret scan; private-window test; push and submit by 17 Dec 6 pm IST (deadline unchanged).
