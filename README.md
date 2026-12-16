# Kisan Sawal — past-answer finder for farmers (BharatGen Embeddathon 2026)

> **STATUS: OUTLINE / WORK IN PROGRESS.** The Param 2 API format is not implemented yet. Anything below marked TODO is not done. Nothing in this repo may be described as a Param 2 result until `data/vectors_meta.json` says `"backend": "param2"`.

## Timing disclosure
The published rules say building starts on 16 December 2026, 6 pm IST. **This project started on 15 December 2026** (first commits are timestamped 15 December, about 10:30 am IST, see `git log`) because the team WhatsApp group said the organisers allow building from 15 December, 9 am IST. The team later asked the organisers by phone and was told building from 15 December is allowed (**verbal confirmation only; no written record at the time of writing**). Work done before 6 pm on 16 December is: planning, repo skeleton, data cleaning, word search, screens, evaluation harness and a development stand-in. If the organisers say this is not allowed, that work should be discarded. Commit times are real and unedited.

## What it does
A farmer picks Marathi, Hindi or English, types a farm problem, and sees up to three real past answers from the Kisan Call Centre (KCC) to the same problem, each with the original question, crop, district, date and answer language. If the match is only fair, the cards are greyed with the helpline beside them; if nothing is close enough it says "we are not sure" and shows the KCC helpline 1800-180-1551. Past calls giving the same advice are merged into one card ("same advice in N past calls · years"), and crop/state chips narrow the results. A "words only" tab shows plain word search so the difference from meaning search is visible.

## Who it is for / the one thing they can do
Smallholder farmers (or helpers) on a phone: find what the call centre told others with the same problem, or be sent to the helpline. Phone-first, large text, three screens (Ask, Results, Not sure), no microphone.

## Every model call this product makes (TODO: fill counts at the end from `scripts/gen_readme_calls.py`)
Param 2 Embedding is the **only** AI model. No LLM, translation, OCR, voice, re-ranker, language-detection model or other embedding model is used. All calls go through one file, `app/param2.py`, and each attempt is logged (never the key; only counts, lengths, latency, status).

| # | Call | When | Input | Output | Count |
|---|---|---|---|---|---|
| 1 | Param 2 embed (documents) | once, offline, `scripts/embed_corpus.py` | 45,000 cleaned KCC "crop: question" strings (or a balanced first slice if the API is slow) | vectors saved to `data/vectors_*.npy` (shards under 40 MB each) | TODO |
| 2 | Param 2 embed (query) | each search | the user's typed question | 1 vector (compared locally with numpy) | TODO |
| 3 | Param 2 embed (evaluation) | `scripts/evaluate.py` | 84 draft questions, 16 out-of-scope questions, 450 held-out questions | vectors | TODO |
| 4 | Param 2 embed (prepared questions) | once, offline, before the API ends, `scripts/cache_queries.py` | about 676 likely questions: 130 hand-written (mr/hi/en), the eval questions, 450 held-out KCC questions | query vectors saved to `data/query_cache_*`, used only when a live call is impossible | TODO |
| – | Anything else | never | – | – | 0 |

Measured from the call log (`logs/model_calls.jsonl`, written by `app/param2.py`; filled by `scripts/gen_readme_calls.py --write-readme`). Offline calls are counted on the machine that ran them; the live site makes 1 query call per meaning search.

<!-- MODEL-CALLS:START -->
| Purpose (kind) | Outcome | HTTP calls | Texts embedded |
|---|---|---|---|
| document | ok | 329 | 40918 |
| query | ok | 1134 | 1810 |

Total Param 2 calls in this log: 1463 (counted 2026-12-16). Stand-in rows (not a model, excluded): 6756.
<!-- MODEL-CALLS:END -->

Not model calls: BM25 word search, cosine similarity, same-language preference, the "not sure" and "weak" cut-offs (two thresholds on the cosine score, chosen from labelled test queries; not a trained classifier), grouping of same advice (word overlap), looking up a prepared question's saved vector (exact text match) and suggesting prepared questions (shared words), the dose chip (number + unit pattern), crop/state filters, script-based language label of records.

## Architecture
![How Kisan Sawal works: offline, Param 2 turns 40,422 past KCC questions into vectors once; live, Param 2 turns the farmer's question into a vector, numpy finds the closest past questions, and a cut-off decides sure / weak / not sure](docs/architecture.png)

Purple boxes are the only places Param 2 Embedding is called. Diagram sources: `docs/diagram/*.html` (render: `NODE_PATH=$(npm root -g) node docs/diagram/render.js`).

### Detailed workflow
![Detailed workflow: the 10 offline steps (clean, embed 40,422 records, prepared questions, test, calibrate, saved examples, check, deploy) and the live path of one question, including what happens when the Param 2 API is down or has ended](docs/workflow.png)

Browser (static HTML/JS) → FastAPI → `search.py` → BM25 + numpy cosine over saved vectors; query embedding via `app/param2.py`. No vector database. API key only on the server. If the API fails or has ended (17 Dec 6 pm IST), word search still works. About 676 likely questions were turned into vectors by Param 2 before the API ended: if a typed question matches one of them exactly (ignoring spaces, capitals and end punctuation), the server still runs a real meaning search and says so on screen; any other question gets word search plus a list of prepared questions to tap.

## Data
KCC records, Ministry of Agriculture & Farmers Welfare, Government of India, via data.gov.in, Government Open Data License – India (attribution required). Cleaned to 45,000 records (15,000 per language); the first 40,422 (balanced across the three languages) were embedded with Param 2 within the API credit budget, so search covers those 40,422 (rule-based; phone numbers and records with contact details removed). Details and limits: `DATA.md`.

## Evaluation
Full details: [`EVALUATION.md`](EVALUATION.md). Real Param 2 vectors, small samples, automatic "right answer" rule; human judgement pending.

- **English:** meaning search finds a right answer in the top 3 for 94% of test questions; word search 88%.
- **Hindi (Devanagari):** both 65%. **Marathi (Devanagari):** word search 82%, meaning search 41%, so the app shows both lists side by side.
- **Romanised Marathi/Hindi:** poor for both (24% or less).
- **Off-topic vs farming questions:** median best score 0.63 vs 0.85; below 0.73 the app says "not sure" and shows the KCC helpline.
- **Speed:** about 0.45 s per search, including the Param 2 call.

## Limits and safety
Answers are 2012–2023 call-centre replies: may be outdated or unsafe. The app shows the date and tells farmers to confirm with a Krishi Vigyan Kendra or the helpline before spraying. Language labels are heuristic. Test questions are written by the developer, not farmers.

## Cost
₹0 planned: free hosting tier, API provided by the organisers (TODO: state final hosting).

## Run (development)
```bash
pip install -r requirements-dev.txt
cp .env.example .env            # fill BHARATGEN_API_KEY (never commit)
python scripts/clean_data.py data/raw/kcc_full data/raw/kcc_mirror.parquet --out data --per-lang 15000 --heldout 150
# dev only, NOT Param 2:
EMBED_BACKEND=hash_standin python scripts/embed_corpus.py
EMBED_BACKEND=hash_standin VECTORS_DIR=data/standin uvicorn app.main:app
```
The stand-in shows a red banner and is refused when `SUBMISSION_MODE=1`.

## Credits
KCC data: Government of India (GODL-India). Diagrams: drawn in code with rough.js (Preet Shihn, MIT, licence in `docs/diagram/vendor/`) and the app's Plus Jakarta Sans font (credited in this paragraph). Open-source libraries: FastAPI, uvicorn, numpy, httpx, pandas, pyarrow. Fonts (self-hosted, subset, no CDN): Plus Jakarta Sans (The Plus Jakarta Sans Project Authors) and Noto Sans Devanagari (The Noto Project Authors), both SIL Open Font License 1.1; licence texts in `app/static/fonts/`. Coding assisted by an AI coding tool (allowed by the rules). No code copied from other projects.
