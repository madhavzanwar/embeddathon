# Kisan Sawal — past-answer finder for farmers (BharatGen Embeddathon 2026)

> **Status (17 Dec 2026):** working app on real Param 2 Embedding vectors (`data/vectors_meta.json`: `"backend": "param2"`, 45,000 records). Evaluated with automatic checks; judgement by people is still pending (`EVALUATION.md` section 9).

## Timing disclosure
The published rules say building starts on 16 December 2026, 6 pm IST. **This project started on 15 December 2026** (first commits are timestamped 15 December, about 10:30 am IST, see `git log`) because the team WhatsApp group said the organisers allow building from 15 December, 9 am IST. The team later asked the organisers by phone and was told building from 15 December is allowed (**verbal confirmation only; no written record at the time of writing**). Work done before 6 pm on 16 December is: planning, repo skeleton, data cleaning, word search, screens, evaluation harness and a development stand-in. If the organisers say this is not allowed, that work should be discarded. Commit times are real and unedited.

## What it does
A farmer picks Marathi, Hindi or English, types a farm problem, and sees up to three real past answers from the Kisan Call Centre (KCC) to the same problem, each with the original question, crop, district, date and answer language. If the match is only fair, the cards are greyed with the helpline beside them; if nothing is close enough it says "we are not sure" and shows the KCC helpline 1800-180-1551. Past calls giving the same advice are merged into one card ("same advice in N past calls · years"), and crop/state chips narrow the results. The "Best matches" list merges the Param 2 meaning ranking with plain word search; a "Words only" tab shows word search alone, so the difference is visible.

<p>
<img src="docs/screens/1_ask_mr.png" width="200" alt="Ask screen in Marathi: language picker, question box, example questions and a reminder to confirm with a Krishi Vigyan Kendra before spraying">
<img src="docs/screens/2_results_mr.png" width="200" alt="Results in Marathi for pink bollworm in cotton: a warning with the helpline, crop and state chips, and past KCC answers with date, place and a dose warning">
<img src="docs/screens/3_results_hi.png" width="200" alt="Results in Hindi for termites in wheat">
<img src="docs/screens/4_not_sure_en.png" width="200" alt="Not sure screen for an off-topic question about cricket, with the KCC helpline button">
</p>

Screenshots of the live app (Param 2 backend, 17 Dec), phone size: ask (Marathi), results (Marathi, Hindi), "not sure" (English).

**Demo video (5 min, silent with on-screen captions):** [docs/demo/kisan_sawal_demo.mp4](docs/demo/kisan_sawal_demo.mp4). A browser recording of the live app (Param 2 backend, 17 Dec): the problem; Marathi, Hindi and English questions with crop-name chips, warnings, full answers, filters and the Words only tab; an off-topic question getting "not sure"; the officer board; the same app simulated after the API end (prepared and similar questions); the architecture, the rules kept and the measured numbers. Recorded with `scripts/demo/record_demo.js`; one 13-second stretch where the board was still loading was cut out.

## Who it is for / the one thing they can do
Smallholder farmers (or helpers) on a phone: find what the call centre told others with the same problem, or be sent to the helpline. Phone-first, large text, three screens (Ask, Results, Not sure), no microphone.

## Interactive Multilingual Crop Name Recognition

### 1. Feature overview
As a farmer types a crop name or agricultural question into the search box (in English, Marathi, Hindi, romanised forms, or supported regional scripts), Kisan Sawal automatically recognises the crop live—without pressing Search—and displays its available regional-language equivalents underneath as rounded pill-shaped chips. Clicking or tapping any chip shows its language, script, source dataset record, and draft review status. The farmer's original question is always sent to search unchanged (`POST /api/search`); no automatic translation or extra AI model is used.

### 2. How it works
`Farmer input` → `Alias matching` (`app/static/crop_match.js`, rule-based Unicode/danda normalization, word-boundary & longest-phrase lookup, stopword/partial-word guards) → `Canonical crop identification` → `Available language equivalents` (rounded chips rendered from `data/crop_name_aliases.json` via `/api/crop-aliases`) → `Provenance information` (language, script, `kcc*` record ID where available, and draft status shown on chip tap).

### 3. Supported languages
All entries in `data/crop_name_aliases.json` (`357` aliases across `47` crops + `5` unverified candidates) carry explicit verification statuses (`human_reviewed: false` on all entries until reviewed by our team):
- **Corpus-attested draft aliases (`293` entries, `corpus_attested_draft`):** Matched directly inside `data/corpus.jsonl` under the same KCC crop label (`English`: 47 crops; `Marathi` Devanagari: 47; `Hindi` Devanagari: 47; `Gujarati`: 12 crops; `Punjabi` Gurmukhi: 8 crops; `Tamil`: 7 crops / 8 chips; `Odia`: 1 crop — Brinjal `ବାଇଗଣ` in `kcc033386`; plus attested romanised/stem forms such as `aaloo`, `batata`, `kanda`, `pyaj`, `प्याज़`).
- **Existing developer-draft aliases (`64` entries, `repo_draft`):** Present in `app/agri_words.py` or `app/static/labels.js` (mostly romanised forms such as `pyaz`, `vangi`, `harbhara`), with `0` hits in the 45,000-record corpus sample.
- **Human-reviewed aliases (`0` entries):** None yet; all regional labels remain draft entries pending native-speaker review by our team.
- **Unverified candidates (`5` entries, kept separate in `unverified_candidates`, never shown as chips):** Onion `pyaaz` (`0` hits in `data/corpus.jsonl` and `app/agri_words.py`; accepted only as a pending input spelling variant while displaying Onion's attested aliases), plus inflected KCC snippets (`ਗੰਢਿਆਂ` `kcc033584`, `ਝੋਨੇ` `kcc000326`, `ਨਰਮੇ` `kcc023780`, `ಜೋಳದ` `kcc034904`).
- **Unsupported / unavailable languages:** Because `data/corpus.jsonl` dropped other-script answers during cleaning (`DATA.md`), **Urdu** has `0` records and **Bengali** and **Kannada** have no verified base crop names; unavailable languages are never invented or machine-translated.

### 4. Supported crops
**`47` crops** in [data/crop_name_aliases.json](data/crop_name_aliases.json) (`44` from `app/agri_words.py` `CROPS` plus `Citrus`, `Drum Stick`, and `Pumpkin` from `app/static/labels.js` `CROP_NAMES`), backed by **`248` distinct `kcc*` source records**.

### 5. Examples
- **Potato** (`potato`, `aaloo`, `aloo`, `बटाटा`, `आलू`, `yellow leaves in potato`, `बटाट्याच्या पिकाला कोणते खत द्यावे?`): displays `Potato` (`English`, `kcc000097`), `बटाटा` (`Marathi`, `kcc002175`), `आलू` (`Hindi`, `kcc000250`), `બટાકા` (`Gujarati`, `kcc001490`), `ਆਲੂ` (`Punjabi`, `kcc014759`).
- **Onion** (`onion`, `pyaz`, `pyaaz`, `कांदा`, `प्याज`, `प्याज़`, `कांद्यावरील करपा रोगासाठी कोणती फवारणी करावी?`): displays `Onion` (`English`, `kcc000075`), `कांदा` (`Marathi`, `kcc000012`), `प्याज` (`Hindi`, `kcc000088`).
- **Tomato** (`tomato`, `टमाटर`, `टोमॅटो`, `What is the treatment for tomato leaf curl?`): displays `Tomato` (`English`, `kcc000089`), `टोमॅटो` (`Marathi`, `kcc000243`), `टमाटर` (`Hindi`, `kcc000220`), `ટામેટા` (`Gujarati`, `kcc002909`).
- **Paddy** (`paddy`, `भात`, `धान`): displays `Paddy` (`English`, `kcc000004`), `भात` (`Marathi`, `kcc000105`), `धान` (`Hindi`, `kcc000004`), `ડાંગર` (`Gujarati`, `kcc023018`), `நெல்` (`Tamil`, `kcc000512`).
- **Multiple crops** (`wheat, paddy and cotton pest control`): displays separate blocks for `Wheat`, `Paddy`, and `Cotton` without duplicate chips.

### 6. Data sources
Aliases are generated deterministically by [scripts/build_crop_aliases.py](scripts/build_crop_aliases.py) from Kisan Call Centre (KCC) transcripts published by the Ministry of Agriculture & Farmers Welfare, Government of India via `data.gov.in` (GODL-India) and accessed through the Hugging Face mirrors `AnmolNimmala0/kcc-farmer-query-transcripts` and `Omegaindebt/Kisan_Call_Centre_Transcripts` (`data/corpus.jsonl`), combined with the existing developer-draft lists in `app/agri_words.py` and `app/static/labels.js`. **Note:** KCC records are agricultural question-and-answer records, **not** parallel translation dictionaries; words co-occurring in a record are never assumed to be translations without matching crop context and script inspection.

## Every model call this product makes
Param 2 Embedding is the **only** AI model. No LLM, translation, OCR, voice, re-ranker, language-detection model or other embedding model is used. All calls go through one file, `app/param2.py`, and each attempt is logged (never the key; only counts, lengths, latency, status).

| # | Call | When | Input | Output | Count |
|---|---|---|---|---|---|
| 1 | Param 2 embed (documents) | once, offline, `scripts/embed_corpus.py` | 45,000 cleaned KCC records as "crop: question" + answer (first 600 characters) | vectors saved to `data/vectors_*.npy` (shards under 40 MB each) | final index: 45,000 texts (292.19 credits, `data/vectors_meta.json`); all document calls in the log: 729 calls, 91,918 texts, see note |
| 2 | Param 2 embed (query) | each search | the user's typed question, sent as "crop: question" when word rules find exactly one crop name (`app/search.py` `query_text`) | 1 vector (compared locally with numpy) | 1 call per meaning search; rows 2–4 share one log total, see note |
| 3 | Param 2 embed (evaluation) | `scripts/evaluate.py`, `scripts/eval_fresh.py` (36 + 8 fresh questions, about 80 texts), and `scripts/experiments.py` (17 Dec, report-only: 1,100 reworded queries, about 3.4 credits) | 84 draft questions, 16 out-of-scope questions, 450 held-out questions | vectors | in the query total, see note |
| 4 | Param 2 embed (prepared questions) | once, offline, before the API ends, `scripts/cache_queries.py` | 7,018 likely questions: 130 hand-written (mr/hi/en), 6,318 made by rule from crop × problem templates (`scripts/make_prepared.py`, only pairs KCC has ≥ 5 records on), the eval questions (romanised ones in both the 16 and 17 Dec wording), 450 held-out KCC questions | query vectors saved to `data/query_cache_*`, used only when a live call is impossible | 7,018 texts saved (`data/query_cache_meta.json`) |
| – | Anything else | never | – | – | 0 |

Notes on the counts (facts from the log; the split is not recorded):
- The log records each call's kind (document or query), not which script made it, so search, evaluation and prepared-question calls (rows 2–4) are counted together as `query` in the table below.
- The 91,918 document texts are more than the 45,000 in the index because they also include an earlier index of 40,422 records (question only, replaced) and the field comparison (3 fields × 2,000 records, `reports/field_choice.md`), plus small test runs (about 500 texts).
- `ApiUnavailable` rows are failed attempts (timeouts or server errors) that were retried; they returned no vectors.
- Total spent by the log: 426.05 credits (documents 387.58, queries 38.47). The portal also counts about 0.12 from earlier test calls made before logging.

Measured from the call log (`logs/model_calls.jsonl`, written by `app/param2.py`; filled by `scripts/gen_readme_calls.py --write-readme`). Offline calls are counted on the machine that ran them; the live site makes 1 query call per meaning search.

<!-- MODEL-CALLS:START -->
| Purpose (kind) | Outcome | HTTP calls | Texts embedded |
|---|---|---|---|
| document | ApiUnavailable | 1 | 128 |
| document | ok | 729 | 91918 |
| query | ApiUnavailable | 122 | 2235 |
| query | ok | 3337 | 22780 |

Total Param 2 calls in this log: 4189 (counted 2026-12-17). Stand-in rows (not a model, excluded): 7412.
<!-- MODEL-CALLS:END -->

Not model calls: BM25 word search, cosine similarity, putting the crop name in front of the question (word rules), merging the meaning and word rankings (rank fusion, 1/(60 + rank)), same-language preference, the "not sure" and "weak" cut-offs (two thresholds on the cosine score, chosen from labelled test queries; not a trained classifier), grouping of same advice (word overlap), looking up a prepared question's saved vector (exact text match) and suggesting prepared questions (shared words), the dose chip (number + unit pattern), crop/state filters, script-based language label of records.

## Architecture
![How Kisan Sawal works: offline, Param 2 turns 45,000 past KCC questions and answers into vectors once; live, Param 2 turns the farmer's question into a vector, numpy finds the closest past questions, and a cut-off decides sure / weak / not sure](docs/architecture.png)

Purple boxes are the only places Param 2 Embedding is called. Diagram sources: `docs/diagram/*.html` (render: `NODE_PATH=$(npm root -g) node docs/diagram/render.js`).

### Detailed workflow
![Detailed workflow: the 10 offline steps (clean, embed 45,000 records, prepared questions, test, calibrate, saved examples, check, deploy) and the live path of one question, including what happens when the Param 2 API is down or has ended](docs/workflow.png)

Browser (static HTML/JS) → FastAPI → `search.py` → BM25 + numpy cosine over saved vectors, merged into one "Best matches" list by rank fusion; query embedding (as "crop: question") via `app/param2.py`. No vector database. API key only on the server. If the API fails or has ended (17 Dec 2026, 9 pm IST: the organisers extended it from 6 pm, as reported by the team), word search still works. 7,018 likely questions were turned into vectors by Param 2 before the API ended. If a typed question matches one exactly (ignoring spaces, capitals and end punctuation), the server still runs a real meaning search and says so on screen. If not, it borrows the vector of the closest prepared question when the crop agrees and the problem words match (word rules in `app/query_cache.py` and `app/agri_words.py`, no model), and the screen names the question used. Anything else gets word search plus a list of prepared questions to tap. Without a Param 2 score there is no "not sure" cut-off, so a question that names no crop and has no farming word (fixed word list in `app/query_cache.py`, no model) gets "not sure" and the helpline instead of word hits that only share a word (for example "cricket score": "Score" is also a fungicide name).

## Data
KCC records, Ministry of Agriculture & Farmers Welfare, Government of India, via data.gov.in, Government Open Data License – India (attribution required). Cleaned to 45,000 records (15,000 per language); all 45,000 are embedded with Param 2 as "crop: question" plus the answer (first 600 characters), chosen by a test fixed in advance (see `EVALUATION.md` section 3) (rule-based; records with mobile numbers, ID numbers, emails or links removed; a 16 Dec re-check still found about 47 records with landline numbers of government offices such as Krishi Vigyan Kendras and 2 with office email addresses, all public office contacts; see `DATA.md`). Details and limits: `DATA.md`.

## Evaluation
Full details: [`EVALUATION.md`](EVALUATION.md). Real Param 2 vectors, small samples, automatic "right answer" rule, plus one pass judged by an AI assistant (below); human judgement pending.

- **Which text to embed:** "crop: question + answer" beat "crop: question" by 9 of 84 test questions on a 2,000-record sample (rule fixed in advance), mainly for Marathi; on held-out questions typed by KCC staff it did worse. Details and both sides in `EVALUATION.md`.
- **Most honest number: 36 fresh questions never used for any choice** (committed before their only run): right answer in the top 3 for **22 of 36 (61%)**: English 10 of 10, Marathi 6 of 13, Hindi 6 of 13. The app of 16 Dec got 20, word search alone 19.
- **On the 84 tuning questions** (used to choose the settings, so optimistic): 57 of 84; English 94%, Hindi (Devanagari) 88%, Marathi (Devanagari) 88%; word search alone 88%, 76% and 82%.
- **Judged result by result (by Claude, the AI assistant used to build this; not by people, not part of the product):** of the 84 tuning questions, a right past answer is in the top 3 for 54 (64%) with best matches and 46 (55%) with words alone; English 100%, Hindi (Devanagari) 94%, Marathi (Devanagari) 76%. See `EVALUATION.md` section 9a.
- **Romanised Marathi/Hindi:** the weakest case: 35% for best matches, 24% or less for word search.
- **Off-topic vs farming questions:** median best score 0.60 vs 0.88; below 0.709 the app says "not sure" and shows the KCC helpline. Every other answer is shown with a warning for now (cut-offs to be set from human judgements). Known weakness: 4 of 24 off-topic test questions (for example "mobile recharge") score above the cut-off and get greyed answers instead of "not sure".
- **Speed:** about 0.5 s per search (median of 10 on 17 Dec; 95th percentile 0.84 s), including the Param 2 call; it depends on the API's response time.

## Limits and safety
Answers are 2012–2023 call-centre replies: may be outdated or unsafe. The app shows the date and tells farmers to confirm with a Krishi Vigyan Kendra or the helpline before spraying. Language labels are heuristic. Test questions are written by the developer, not farmers.

## Cost
₹0 to the team. The Param 2 API is provided by the organisers: about 426 API credits used by 17 Dec (292 for the current 45,000-record index), counted from our call log; the portal matched it on 16 Dec. Hosting: the owner's laptop with a free Cloudflare quick tunnel (`deploy/LAPTOP_DEMO.md`); Hugging Face Docker Spaces now need a paid plan, so they are not used. Each live search makes 1 Param 2 call of about 15–30 tokens.

## Run it yourself
Everything the app needs (cleaned records, Param 2 vectors, prepared questions) is in this repository.
```bash
git clone --depth 1 -b claude/lucid-gauss-4mwa90 https://github.com/madhavzanwar/embeddathon.git   # about 470 MB
cd embeddathon
python3 -m pip install -r requirements.txt
export BHARATGEN_API_KEY=your-key-here      # Windows PowerShell: $env:BHARATGEN_API_KEY="your-key-here"
SUBMISSION_MODE=1 python3 -m uvicorn app.main:app --port 8000
```
Open http://localhost:8000 (search) and http://localhost:8000/board (officer board). The key is read only from the
environment variable; never put it in a file in this repository. Without a key, or after 17 Dec 2026 9 pm IST (extended from 6 pm), the
app still runs: word search, prepared questions and saved examples. Public demo link from a laptop: see `deploy/LAPTOP_DEMO.md`.

Development only (stand-in, NOT Param 2; shows a red banner, refused when `SUBMISSION_MODE=1`):
`EMBED_BACKEND=hash_standin python scripts/embed_corpus.py`, then
`EMBED_BACKEND=hash_standin VECTORS_DIR=data/standin uvicorn app.main:app`.

## Credits
KCC data: Government of India (GODL-India). Diagrams: drawn in code with rough.js (Preet Shihn, MIT, licence in `docs/diagram/vendor/`) and the app's Plus Jakarta Sans font (credited in this paragraph). Open-source libraries: FastAPI, uvicorn, numpy, httpx, pandas, pyarrow. Fonts (self-hosted, subset, no CDN): Plus Jakarta Sans (The Plus Jakarta Sans Project Authors) and Noto Sans Devanagari (The Noto Project Authors), both SIL Open Font License 1.1; licence texts in `app/static/fonts/`. Coding assisted by an AI coding tool (allowed by the rules). No code copied from other projects.
