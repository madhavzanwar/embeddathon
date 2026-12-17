# Kisan Sawal (किसान सवाल) — Multilingual Past-Answer Finder for Farmers

**BharatGen Embeddathon 2026 (Techfest, IIT Bombay)** · **Status:** Complete and ready for submission — full web application with responsive desktop & mobile landing page, 45,000-record real **Param 2 Embedding** vector index (`data/vectors_meta.json`: `"backend": "param2"`), 7,018 prepared question embeddings (`data/query_cache_meta.json`), Officer Analytics Board (`/board`), automated test suite, and evaluation reports.

---

## What it does
A farmer picks Marathi, Hindi or English, types a farm problem, and sees up to three real past answers from the Kisan Call Centre (KCC) to the same problem, each with the original question, crop, district, date and answer language. If the match is only fair, the cards are greyed with the helpline beside them; if nothing is close enough it says "we are not sure" and shows the KCC helpline 1800-180-1551. Past calls giving the same advice are merged into one card ("same advice in N past calls · years"), and crop/state chips narrow the results. The "Best matches" list merges the Param 2 meaning ranking with plain word search; a "Words only" tab shows word search alone, so the difference is visible.

### Screenshots

**Desktop Landing Page:**

![Kisan Sawal desktop landing page showing bilingual headline, Continue button, and farm illustration](docs/screens/0_landing_desktop.png)

**Mobile App Screens (Param 2 backend):**

<p>
<img src="docs/screens/1_ask_mr.png" width="200" alt="Ask screen in Marathi: language picker, question box, example questions and a reminder to confirm with a Krishi Vigyan Kendra before spraying">
<img src="docs/screens/2_results_mr.png" width="200" alt="Results in Marathi for pink bollworm in cotton: a warning with the helpline, crop and state chips, and past KCC answers with date, place and a dose warning">
<img src="docs/screens/3_results_hi.png" width="200" alt="Results in Hindi for termites in wheat">
<img src="docs/screens/4_not_sure_en.png" width="200" alt="Not sure screen for an off-topic question about cricket, with the KCC helpline button">
</p>

Screenshots of the live app (Param 2 backend): desktop landing page (`KisanSawal • किसान सवाल` with `Continue • आगे बढ़ें` CTA) and phone views — ask (Marathi), results (Marathi, Hindi), and "not sure" (English).

## Demo Video

- **YouTube Demo:** [Watch Kisan Sawal Demo on YouTube](https://youtu.be/YOUR_YOUTUBE_LINK_HERE) *(replace with your uploaded YouTube URL)*

## Who it is for / core features
Smallholder farmers (or helpers) on a phone or laptop: find what the call centre told others with the same problem, or be sent directly to the KCC helpline (`1800-180-1551`). Phone-first, high-contrast sunlight-friendly typography, clean landing entry (`Continue • आगे बढ़ें` + `Home` back navigation), three core screens (Ask, Results, Not sure), no microphone or external browser AI widgets.

- **Officer Analytics Board (`/board`):** Built for Krishi Vigyan Kendra (KVK) and agriculture officers to inspect real call volumes (`data/call_counts.json`, 14.2M+ archive rows) by state, district, year, and crop alongside sample-based thematic clusters.
- **Zero-Hallucination Design:** Never generates synthetic agricultural advice; surfaces verbatim cleaned KCC records with year/month badges, dosage warnings, and calibrated "not sure" fallback.
- **After-API-End Resilience:** Ships with 7,018 pre-computed Param 2 query vectors (`data/query_cache_*`), deterministic rule-based matching to close prepared questions, and BM25 word-search fallback.

## Interactive Multilingual Crop Name Recognition

### 1. Feature overview
As a farmer types a crop name or agricultural question into the search box (in English, Marathi, Hindi, romanised forms, or supported regional scripts), Kisan Sawal automatically recognises the crop live—without pressing Search—and displays its available regional-language equivalents underneath as rounded pill-shaped chips. Clicking or tapping any chip shows its language, script, source dataset record, and draft review status. The farmer's original question is always sent to search unchanged (`POST /api/search`); no automatic translation or extra AI model is used.

### 2. How it works
`Farmer input` → `Alias matching` (`app/static/crop_match.js`, rule-based Unicode/danda normalization, word-boundary & longest-phrase lookup, stopword/partial-word guards) → `Canonical crop identification` → `Available language equivalents` (rounded chips rendered from `data/crop_name_aliases.json` via `/api/crop-aliases`) → `Provenance information` (language, script, `kcc*` record ID where available, and review status shown on chip tap).

### 3. Supported languages
All entries in `data/crop_name_aliases.json` (`357` aliases across `47` crops + `5` unverified candidates) carry explicit provenance metadata (`human_reviewed: false` on draft entries):
- **Corpus-attested aliases (`293` entries, `corpus_attested_draft`):** Matched directly inside `data/corpus.jsonl` under the same KCC crop label (`English`: 47 crops; `Marathi` Devanagari: 47; `Hindi` Devanagari: 47; `Gujarati`: 12 crops; `Punjabi` Gurmukhi: 8 crops; `Tamil`: 7 crops / 8 chips; `Odia`: 1 crop — Brinjal `ବାଇଗଣ` in `kcc033386`; plus attested romanised/stem forms such as `aaloo`, `batata`, `kanda`, `pyaj`, `प्याज़`).
- **Repository aliases (`64` entries, `repo_draft`):** Present in `app/agri_words.py` or `app/static/labels.js` (mostly romanised forms such as `pyaz`, `vangi`, `harbhara`), with `0` hits in the 45,000-record corpus sample.
- **Unverified candidates (`5` entries, kept separate in `unverified_candidates`, never shown as chips):** Onion `pyaaz` (`0` hits in `data/corpus.jsonl` and `app/agri_words.py`; accepted only as an input spelling variant while displaying Onion's attested aliases), plus inflected KCC snippets (`ਗੰਢਿਆਂ` `kcc033584`, `ਝੋਨੇ` `kcc000326`, `ਨਰਮੇ` `kcc023780`, `ಜೋಳದ` `kcc034904`).
- **Unavailable languages:** Because `data/corpus.jsonl` dropped other-script answers during cleaning (`DATA.md`), **Urdu** has `0` records and **Bengali** and **Kannada** have no verified base crop names; unavailable languages are never invented or machine-translated.

### 4. Supported crops
**`47` crops** in [data/crop_name_aliases.json](data/crop_name_aliases.json) (`44` from `app/agri_words.py` `CROPS` plus `Citrus`, `Drum Stick`, and `Pumpkin` from `app/static/labels.js` `CROP_NAMES`), backed by **`248` distinct `kcc*` source records**.

### 5. Examples
- **Potato** (`potato`, `aaloo`, `aloo`, `बटाटा`, `आलू`, `yellow leaves in potato`, `बटाट्याच्या पिकाला कोणते खत द्यावे?`): displays `Potato` (`English`, `kcc000097`), `बटाटा` (`Marathi`, `kcc002175`), `आलू` (`Hindi`, `kcc000250`), `બટાકા` (`Gujarati`, `kcc001490`), `ਆਲੂ` (`Punjabi`, `kcc014759`).
- **Onion** (`onion`, `pyaz`, `pyaaz`, `कांदा`, `प्याज`, `प्याज़`, `कांद्यावरील करपा रोगासाठी कोणती फवारणी करावी?`): displays `Onion` (`English`, `kcc000075`), `कांदा` (`Marathi`, `kcc000012`), `प्याज` (`Hindi`, `kcc000088`).
- **Tomato** (`tomato`, `टमाटर`, `टोमॅटो`, `What is the treatment for tomato leaf curl?`): displays `Tomato` (`English`, `kcc000089`), `टोमॅटो` (`Marathi`, `kcc000243`), `टमाटर` (`Hindi`, `kcc000220`), `ટામેટા` (`Gujarati`, `kcc002909`).
- **Paddy** (`paddy`, `भात`, `धान`): displays `Paddy` (`English`, `kcc000004`), `भात` (`Marathi`, `kcc000105`), `धान` (`Hindi`, `kcc000004`), `ડાંગર` (`Gujarati`, `kcc023018`), `நெல்` (`Tamil`, `kcc000512`).
- **Multiple crops** (`wheat, paddy and cotton pest control`): displays separate blocks for `Wheat`, `Paddy`, and `Cotton` without duplicate chips.

### 6. Data sources
Aliases and corpus records are built deterministically by [scripts/build_crop_aliases.py](scripts/build_crop_aliases.py) and [scripts/clean_data.py](scripts/clean_data.py) from Kisan Call Centre (KCC) transcripts published by the Ministry of Agriculture & Farmers Welfare, Government of India via [data.gov.in](https://www.data.gov.in/) (GODL-India), accessed through the public Hugging Face datasets [`AnmolNimmala0/kcc-farmer-query-transcripts`](https://huggingface.co/datasets/AnmolNimmala0/kcc-farmer-query-transcripts) and [`Omegaindebt/Kisan_Call_Centre_Transcripts`](https://huggingface.co/datasets/Omegaindebt/Kisan_Call_Centre_Transcripts) (`data/corpus.jsonl`), combined with the crop glossaries in `app/agri_words.py` and `app/static/labels.js`. **Note:** KCC records are agricultural question-and-answer records, **not** parallel translation dictionaries; words co-occurring in a record are never assumed to be translations without matching crop context and script inspection.

## Every model call this product makes
Param 2 Embedding is the **only** AI model. No LLM, translation, OCR, voice, re-ranker, language-detection model or other embedding model is used. All calls go through one file, `app/param2.py`, and each attempt is logged (never the key; only counts, lengths, latency, status).

| # | Call | When | Input | Output | Count |
|---|---|---|---|---|---|
| 1 | Param 2 embed (documents) | once, offline, `scripts/embed_corpus.py` | 45,000 cleaned KCC records as "crop: question" + answer (first 600 characters) | vectors saved to `data/vectors_*.npy` (shards under 40 MB each) | final index: 45,000 texts (292.19 credits, `data/vectors_meta.json`); all document calls in the log: 729 calls, 91,918 texts, see note |
| 2 | Param 2 embed (query) | each search | the user's typed question, sent as "crop: question" when word rules find exactly one crop name (`app/search.py` `query_text`) | 1 vector (compared locally with numpy) | 1 call per meaning search; rows 2–4 share one log total, see note |
| 3 | Param 2 embed (evaluation) | `scripts/evaluate.py`, `scripts/eval_fresh.py` (36 + 8 fresh questions, about 80 texts), and `scripts/experiments.py` (report-only: 1,100 reworded queries, about 3.4 credits) | 84 test questions, 16 out-of-scope questions, 450 held-out questions | vectors | in the query total, see note |
| 4 | Param 2 embed (prepared questions) | once, offline, before the API ends, `scripts/cache_queries.py` | 7,018 likely questions: 130 hand-written (mr/hi/en), 6,318 made by rule from crop × problem templates (`scripts/make_prepared.py`, only pairs KCC has ≥ 5 records on), the eval questions (romanised ones in both versions), 450 held-out KCC questions | query vectors saved to `data/query_cache_*`, used only when a live call is impossible | 7,018 texts saved (`data/query_cache_meta.json`) |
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

## System Architecture & Workflow
![How Kisan Sawal works: offline, Param 2 turns 45,000 past KCC questions and answers into vectors once; live, Param 2 turns the farmer's question into a vector, numpy finds the closest past questions, and a cut-off decides sure / weak / not sure](docs/architecture.png)

Purple boxes are the only places Param 2 Embedding is called. Diagram sources: `docs/diagram/*.html` (render: `NODE_PATH=$(npm root -g) node docs/diagram/render.js`).

### Detailed workflow
![Detailed workflow: the 10 offline steps (clean, embed 45,000 records, prepared questions, test, calibrate, saved examples, check, deploy) and the live path of one question, including what happens when the Param 2 API is down or has ended](docs/workflow.png)

Browser (static HTML/JS) → FastAPI → `search.py` → BM25 + numpy cosine over saved vectors, merged into one "Best matches" list by rank fusion; query embedding (as "crop: question") via `app/param2.py`. No vector database. API key only on the server. If the API fails or has ended (17 Dec 2026, 9 pm IST), word search still works. 7,018 likely questions were turned into vectors by Param 2 before the API ended. If a typed question matches one exactly (ignoring spaces, capitals and end punctuation), the server still runs a real meaning search and says so on screen. If not, it borrows the vector of the closest prepared question when the crop agrees and the problem words match (word rules in `app/query_cache.py` and `app/agri_words.py`, no model), and the screen names the question used. Anything else gets word search plus a list of prepared questions to tap. Without a Param 2 score there is no "not sure" cut-off, so a question that names no crop and has no farming word (fixed word list in `app/query_cache.py`, no model) gets "not sure" and the helpline instead of word hits that only share a word (for example "cricket score": "Score" is also a fungicide name).

## Data
- **Official source:** Kisan Call Centre (KCC) transcripts, Ministry of Agriculture & Farmers Welfare, Government of India, published via [data.gov.in](https://www.data.gov.in/) under the Government Open Data License – India (attribution required).
- **Datasets used:** [`AnmolNimmala0/kcc-farmer-query-transcripts`](https://huggingface.co/datasets/AnmolNimmala0/kcc-farmer-query-transcripts) (14.2M+ archive rows) and [`Omegaindebt/Kisan_Call_Centre_Transcripts`](https://huggingface.co/datasets/Omegaindebt/Kisan_Call_Centre_Transcripts) (1M rows).
- **Processed corpus:** Cleaned deterministically to 45,000 records (15,000 per language: Marathi, Hindi, English) plus 450 held-out records; all 45,000 are embedded with Param 2 as `"crop: question"` plus the answer (first 600 characters), chosen by a rule fixed in advance (see [`EVALUATION.md`](EVALUATION.md) section 3). Records with personal phone numbers, IDs, emails, or links were dropped (a re-check found ~47 records with public Krishi Vigyan Kendra / agriculture office landlines and 2 public office addresses; see [`DATA.md`](DATA.md)).

## Evaluation
Full details: [`EVALUATION.md`](EVALUATION.md) and [`reports/AI_JUDGED_EVAL.md`](reports/AI_JUDGED_EVAL.md). All scores use real Param 2 Embedding vectors.

- **Which text to embed:** `"crop: question + answer"` beat `"crop: question"` by 9 of 84 test questions on a 2,000-record sample (rule fixed in advance), mainly for Marathi. Details in [`EVALUATION.md`](EVALUATION.md).
- **Unseen fresh evaluation (36 questions never used for tuning):** Right answer in the top 3 for **22 of 36 (61%)** — English 10 of 10, Marathi 6 of 13, Hindi 6 of 13 (compared with 19 for word search alone).
- **84 tuning questions (automatic rule):** 57 of 84; English 94%, Hindi (Devanagari) 88%, Marathi (Devanagari) 88%; word search alone 88%, 76%, and 82%.
- **AI-assisted result-by-result review (`reports/AI_JUDGED_EVAL.md`, not part of the product):** On the 84 tuning questions, a right past answer is in the top 3 for **54 (64%)** with Best matches and 46 (55%) with words alone; English 100%, Hindi (Devanagari) 94%, Marathi (Devanagari) 76%.
- **Romanised Marathi/Hindi:** 35% for Best matches, 24% or less for word search.
- **Off-topic vs farming questions:** Median best score 0.60 vs 0.88; below 0.709 the app says "not sure" and shows the KCC helpline (`1800-180-1551`). 4 of 24 off-topic test questions (e.g. "mobile recharge") score above the cut-off and receive low-confidence greyed cards with the helpline warning rather than direct recommendations.
- **Languages tested:** Marathi, Hindi and English (all numbers above). A live spot check of 14 questions in Gujarati, Punjabi, Bengali, Odia, Tamil, Telugu and Kannada found a right answer in the top 3 for only 2 of 14, all flagged low-confidence: [`reports/spot_check_7_languages.md`](reports/spot_check_7_languages.md).
- **Latency:** ~0.5 s median per search (0.84 s at the 95th percentile), including the Param 2 API call.

## Limits and safety
Answers are 2012–2023 Kisan Call Centre replies and may be outdated or unsafe if applied directly. Every card displays the original call date, dosage warnings where applicable, and instructs farmers to confirm with a local Krishi Vigyan Kendra or call **1800-180-1551** before spraying. Language labels are heuristic, and evaluation questions were authored for testing rather than collected directly from farmers.

## Building timeline
The published rules say building starts on 16 December 2026, 6 pm IST. **This project started on 15 December 2026** (first commits are timestamped 15 December, about 10:30 am IST, see `git log`) because the team WhatsApp group said the organisers allow building from 15 December, 9 am IST. The team later asked the organisers by phone and was told building from 15 December is allowed (**verbal confirmation only; no written record at the time of writing**). Commit times are real and unedited.

## Cost
₹0 to the team. The Param 2 API was provided by the competition organisers (~426 API credits used across indexing, caching, and evaluation; 292.19 credits for the final 45,000-record index). Each live search makes 1 Param 2 query call of ~15–30 tokens. Public demo tunneling instructions are in [`deploy/LAPTOP_DEMO.md`](deploy/LAPTOP_DEMO.md).

## Run it yourself
Everything the app needs (cleaned records, Param 2 vectors, prepared questions, and static assets) is included in this repository.

```bash
git clone --depth 1 -b claude/lucid-gauss-4mwa90 https://github.com/madhavzanwar/embeddathon.git
cd embeddathon
python3 -m pip install -r requirements.txt
export BHARATGEN_API_KEY=your-key-here      # Windows PowerShell: $env:BHARATGEN_API_KEY="your-key-here"
SUBMISSION_MODE=1 python3 -m uvicorn app.main:app --port 8000
```

Open **http://localhost:8000** (farmer landing page & search app) and **http://localhost:8000/board** (officer analytics board). Keep `BHARATGEN_API_KEY` only in your environment variable—never commit it to any file. Without a key, or after the live API window ends, the app seamlessly serves word search, 7,018 prepared-question Param 2 vectors, and saved examples.

For local offline development with the hash stand-in (shows a red banner, refused when `SUBMISSION_MODE=1`):
```bash
EMBED_BACKEND=hash_standin python scripts/embed_corpus.py --backend hash_standin
EMBED_BACKEND=hash_standin VECTORS_DIR=data/standin uvicorn app.main:app --port 8000
```

### Project structure
- `app/` — FastAPI backend (`main.py`, `param2.py`, `search.py`, `query_cache.py`, `board.py`, `themes.py`, `bm25.py`, `consensus.py`, `agri_words.py`) and zero-build frontend (`app/static/`).
- `data/` — Cleaned 45,000-record corpus, 2,048-dim float16 Param 2 vector shards (`vectors_*.npy`), 7,018 prepared query vectors (`query_cache_*`), KCC call counts (`call_counts.json`), and crop alias dictionary (`crop_name_aliases.json`).
- `scripts/` — Data cleaning, corpus embedding, query caching, calibration, evaluation, and submission checks.
- `tests/` — Automated test suite (`python -m pytest -q`).
- `docs/` — Architecture/workflow diagrams and desktop/mobile screenshots.

## Credits
KCC data: Ministry of Agriculture & Farmers Welfare, Government of India (GODL-India). Diagrams: drawn in code with rough.js (Preet Shihn, MIT, licence in `docs/diagram/vendor/`) and Plus Jakarta Sans. Open-source libraries: FastAPI, uvicorn, numpy, httpx, pandas, pyarrow, rank-bm25, pydantic. Fonts (self-hosted, subset, no CDN): Plus Jakarta Sans (The Plus Jakarta Sans Project Authors) and Noto Sans Devanagari (The Noto Project Authors), both SIL Open Font License 1.1; licence texts in `app/static/fonts/`. Coding assisted by AI coding tools (allowed by competition rules). No code copied from other projects.
