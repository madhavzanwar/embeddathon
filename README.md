# Kisan Sawal (किसान सवाल) — Multilingual Past-Answer Finder for Farmers

**BharatGen Embeddathon 2026 (Techfest, IIT Bombay)** · **Status:** Complete and ready for submission — full web application with responsive desktop & mobile landing page, **50,472-record** real **Param 2 Embedding** vector index (`data/vectors_meta.json`: `"backend": "param2"`, `api_cost: 331.68` credits, running under `250 MB` RAM via `mmap` shards `vectors_000..005.npy`), `7,018` prepared question embeddings (`data/query_cache_meta.json`), 9-language UI (`mr, hi, en, ta, gu, pa, te`, plus `or (Beta)` and `bn (Beta)`), Officer Analytics Board (`/board`), automated test suite, and evaluation reports.

---

## What it does
A farmer picks a supported language, types a farm problem, and sees up to three real past answers from the Kisan Call Centre (KCC) to the same problem, each with the original question, crop, district, date and answer language. If the match is only fair, the cards are greyed with the helpline beside them; if nothing is close enough it says `"we are not sure"` and shows the KCC helpline `1800-180-1551`. Past calls giving the same advice are merged into one card (`"same advice in N past calls · years"`), and crop/state chips narrow the results. The `"Best matches"` list merges the Param 2 meaning ranking with plain word search; a `"Words only"` tab shows word search alone, so the difference is visible.

### Supported Languages
- **Full corpus + pre-cached query tier (`15,000` corpus records each + `7,018` prepared Param 2 query vectors):** Marathi (`mr`), Hindi (`hi`), English (`en`).
- **Full Param 2 corpus tier (`912` verified clean agronomic records each):** Tamil (`ta`), Gujarati (`gu`), Punjabi (`pa`), Telugu (`te`).
- **Beta tier (`912` records each, clearly tagged `(Beta)` in the UI):** Odia (`or`), Bengali (`bn`).
- **Unsupported / excluded (`<1,500` clean non-`Others` agronomic pairs):** Kannada (`kn`: `1,240`), Malayalam (`ml`: `655`), Assamese (`as`: `308`), Urdu (`ur`: `288`).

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
- **Zero-Hallucination Design:** Never generates synthetic agricultural advice; surfaces verbatim cleaned KCC records with year/month badges, dosage warnings, and calibrated `"not sure"` fallback.
- **Low-Memory Serving (`<250 MB` RAM):** Streams `float16` Param 2 vector shards (`vectors_000..005.npy`) and `query_cache_vectors.npy` via read-only `mmap` (`ShardedVectors` in `app/search.py`, `app/main.py`) with lazy Officer Board loading.
- **After-API-End Resilience:** Ships with `7,018` pre-computed Param 2 query vectors (`data/query_cache_*` for `mr`, `hi`, `en`), deterministic rule-based matching to close prepared questions, and multilingual Indic `bm25_ans` word-search fallback protected by `looks_agricultural(q)` across all 9 languages.

## Interactive Multilingual Crop Name Recognition

### 1. Feature overview
As a farmer types a crop name or agricultural question into the search box (in English, Marathi, Hindi, romanised forms, or supported regional scripts), Kisan Sawal automatically recognises the crop live—without pressing Search—and displays its available regional-language equivalents underneath as rounded pill-shaped chips. Clicking or tapping any chip shows its language, script, source dataset record, and draft review status. The farmer's original question is always sent to search unchanged (`POST /api/search`); no automatic translation or extra AI model is used.

### 2. How it works
`Farmer input` → `Alias matching` (`app/static/crop_match.js`, rule-based Unicode/danda normalization, `_CM_TOKEN` covering Indic Unicode blocks `U+0900–U+0D7F` including Telugu and Malayalam plus ZWNJ/ZWJ, word-boundary & longest-phrase lookup, stopword/partial-word guards) → `Canonical crop identification` → `Available language equivalents` (rounded chips rendered from `data/crop_name_aliases.json` via `/api/crop-aliases`) → `Provenance information` (language, script, `kcc*` record ID where available, and review status shown on chip tap).

### 3. Supported languages
All entries in `data/crop_name_aliases.json` (`357` aliases across `47` crops + `5` unverified candidates, anchored in the `kcc000000`–`kcc044999` baseline records) carry explicit provenance metadata (`human_reviewed: false` on draft entries):
- **Corpus-attested aliases (`293` entries, `corpus_attested_draft`):** Matched inside `kcc000000`–`kcc044999` under the same KCC crop label (`English`: 47 crops; `Marathi` Devanagari: 47; `Hindi` Devanagari: 47; `Gujarati`: 12 crops; `Punjabi` Gurmukhi: 8 crops; `Tamil`: 7 crops / 8 chips; `Odia`: 1 crop — Brinjal `ବାଇଗଣ` in `kcc033386`; plus attested romanised/stem forms such as `aaloo`, `batata`, `kanda`, `pyaj`, `प्याज़`).
- **Repository aliases (`64` entries, `repo_draft`):** Present in `app/agri_words.py` or `app/static/labels.js` (mostly romanised forms such as `pyaz`, `vangi`, `harbhara`), with `0` hits in the `kcc000000`–`kcc044999` sample.
- **Unverified candidates (`5` entries, kept separate in `unverified_candidates`, never shown as chips):** Onion `pyaaz` (`0` hits in `data/corpus.jsonl` and `app/agri_words.py`; accepted only as an input spelling variant while displaying Onion's attested aliases), plus inflected KCC snippets (`ਗੰਢਿਆਂ` `kcc033584`, `ਝੋਨੇ` `kcc000326`, `ਨਰਮੇ` `kcc023780`, `ಜೋಳದ` `kcc034904`).
- **Chip vs search glossary scope:** Because `data/crop_name_aliases.json` remains anchored in `kcc000000`–`kcc044999`, it contains no `te`, `bn`, `kn`, or `ur` display chips yet. Meanwhile, search-side crop matching and UI filter labels (`app/agri_words.py` `OTHER_FORMS` / `MULTI_CROPS`, `app/static/labels.js` `CROP_NAMES`) cover all 9 supported languages (`mr, hi, en, ta, gu, pa, te, or, bn`, flagged `DRAFT` pending native review), while unsupported languages (`kn`, `ml`, `as`, `ur`) are never invented or machine-translated.

### 4. Supported crops
**`47` crops** in [data/crop_name_aliases.json](data/crop_name_aliases.json) (`44` from `app/agri_words.py` `CROPS` plus `Citrus`, `Drum Stick`, and `Pumpkin` from `app/static/labels.js` `CROP_NAMES`), backed by **`248` distinct `kcc*` alias source records** anchored in `kcc000000`–`kcc044999`.

### 5. Examples
- **Potato** (`potato`, `aaloo`, `aloo`, `बटाटा`, `आलू`, `yellow leaves in potato`, `बटाट्याच्या पिकाला कोणते खत द्यावे?`): displays `Potato` (`English`, `kcc000097`), `बटाटा` (`Marathi`, `kcc002175`), `आलू` (`Hindi`, `kcc000250`), `બટાકા` (`Gujarati`, `kcc001490`), `ਆਲੂ` (`Punjabi`, `kcc014759`).
- **Onion** (`onion`, `pyaz`, `pyaaz`, `कांदा`, `प्याज`, `प्याज़`, `कांद्यावरील करपा रोगासाठी कोणती फवारणी करावी?`): displays `Onion` (`English`, `kcc000075`), `कांदा` (`Marathi`, `kcc000012`), `प्याज` (`Hindi`, `kcc000088`).
- **Tomato** (`tomato`, `टमाटर`, `टोमॅटो`, `What is the treatment for tomato leaf curl?`): displays `Tomato` (`English`, `kcc000089`), `टोमॅटो` (`Marathi`, `kcc000243`), `टमाटर` (`Hindi`, `kcc000220`), `ટામેટા` (`Gujarati`, `kcc002909`).
- **Paddy** (`paddy`, `भात`, `धान`): displays `Paddy` (`English`, `kcc000004`), `भात` (`Marathi`, `kcc000105`), `धान` (`Hindi`, `kcc000004`), `ડાંગર` (`Gujarati`, `kcc023018`), `நெல்` (`Tamil`, `kcc000512`).
- **Multiple crops** (`wheat, paddy and cotton pest control`): displays separate blocks for `Wheat`, `Paddy`, and `Cotton` without duplicate chips.

### 6. Data sources
Aliases and corpus records are built deterministically by [scripts/build_crop_aliases.py](scripts/build_crop_aliases.py) and [scripts/clean_data.py](scripts/clean_data.py) from Kisan Call Centre (KCC) transcripts published by the Ministry of Agriculture & Farmers Welfare, Government of India via [data.gov.in](https://www.data.gov.in/) (`cef25fe2-9231-4128-8aec-2c948fedd43f`, GODL-India), accessed through the public Hugging Face mirrors [`AnmolNimmala0/kcc-farmer-query-transcripts`](https://huggingface.co/datasets/AnmolNimmala0/kcc-farmer-query-transcripts) and [`Omegaindebt/Kisan_Call_Centre_Transcripts`](https://huggingface.co/datasets/Omegaindebt/Kisan_Call_Centre_Transcripts) (`data/corpus.jsonl`), combined with the crop glossaries in `app/agri_words.py` and `app/static/labels.js`. **Note:** KCC records are agricultural question-and-answer records, **not** parallel translation dictionaries; words co-occurring in a record are never assumed to be translations without matching crop context and script inspection.

## Every model call this product makes
Param 2 Embedding is the **only** AI model. No LLM, translation, OCR, voice, re-ranker, language-detection model or other embedding model is used. All calls go through one file, `app/param2.py`, and each attempt is logged (never the key; only counts, lengths, latency, status).

| # | Call | When | Input | Output | Count |
|---|---|---|---|---|---|
| 1 | Param 2 embed (documents) | offline, before `17 Dec 2026, 21:00 IST` cutoff (`scripts/embed_corpus.py` + incremental multilingual indexing) | `50,472` cleaned KCC records (`45,000` `mr/hi/en` + `5,472` `ta/gu/pa/te/or/bn`) as `"crop: question"` + answer (first 600 chars) | vectors saved to `data/vectors_000..005.npy` (shards under 40 MB each, `float16`, `2,048` dim) | final index: `50,472` texts (`331.68` credits = `292.19` initial `45k` + `39.49` incremental `5,472`, `data/vectors_meta.json`); initial log `729` ok calls (`91,918` texts) + expansion log `92` ok calls (`8,496` texts), see note |
| 2 | Param 2 embed (query) | each live search (when API active) | the user's typed question, sent as `"crop: question"` when word rules find exactly one crop name (`app/search.py` `query_text`) | 1 vector (compared locally with numpy) | 1 call per live meaning search; initial query calls counted in log below |
| 3 | Param 2 embed (evaluation) | `scripts/evaluate.py`, `scripts/eval_fresh.py`, `scripts/experiments.py`, plus Phase 5 multilingual field ablation (`reports/multilingual_field_choice.md`) | `84` `mr/hi/en` tuning + `16` OOS + `450` held-out + `36` fresh + `1,100` reworded; plus `944 × 3` doc texts + `134` native + `180` held-out + `12` native OOS across `ta/gu/pa/te/or/bn` | vectors | initial eval in `4,189`-call log below; Phase 5 ablation in expansion log (`92` doc calls / `7` query calls) |
| 4 | Param 2 embed (prepared questions) | once, offline, before the API ended (`scripts/cache_queries.py`) | `7,018` likely `mr/hi/en` questions: `130` hand-written, `6,318` rule-generated from crop × problem templates (`scripts/make_prepared.py`), `105` eval/oos, `450` held-out KCC questions | query vectors saved to `data/query_cache_*`, used only when a live call is impossible | `7,018` texts saved (`data/query_cache_meta.json`) |
| – | Anything else | never | – | – | 0 |

Notes on cumulative model-call logs:
- The table inside `<!-- MODEL-CALLS:START -->` .. `<!-- MODEL-CALLS:END -->` below preserves the complete initial build log (`4,189` Param 2 calls: `426.05` credits = `387.58` documents + `38.47` queries, plus ~`0.12` pre-logging test credits; `91,918` document texts include the replaced `40,422`-record question-only index and `3 × 2,000` `reports/field_choice.md` comparison).
- The incremental multilingual expansion logged in `logs/model_calls.jsonl` (with all real Param 2 calls executed on `17 Dec` before the `21:00 IST` cutoff) adds **`106` Param 2 calls**: `92` `document ok` (`8,496` texts = `5,472` multilingual corpus docs + `2,832` Phase 5 ablation docs across `944 × 3` fields + `192` probe/sample texts), `7` `document ApiUnavailable` (`672` retried texts), and `7` `query ok` (`329` Phase 5 evaluation queries) — totaling **`57.74` credits** (`57.21` docs + `0.53` queries), alongside `hash_standin` and post-cutoff/`no_key` (`api_ended` / `no_key`) non-model log rows.
- **Cumulative total across both phases:** **`4,295` Param 2 API calls** (`~483.79` credits total; **`331.68` credits** for the final shipped `50,472`-record vector index in `data/vectors_meta.json`).

<!-- MODEL-CALLS:START -->
| Purpose (kind) | Outcome | HTTP calls | Texts embedded |
|---|---|---|---|
| document | ApiUnavailable | 1 | 128 |
| document | ok | 729 | 91918 |
| query | ApiUnavailable | 122 | 2235 |
| query | ok | 3337 | 22780 |

Total Param 2 calls in this log: 4189 (counted 2026-12-17). Stand-in rows (not a model, excluded): 7412.
<!-- MODEL-CALLS:END -->

Not model calls: BM25 word search (`bm25` / `bm25_ans`), cosine similarity, putting the crop name in front of the question (`split_words`), merging meaning and word rankings (reciprocal rank fusion, `1/(60 + rank)`), same-language preference, `"not sure"` and `"weak"` cosine thresholds, grouping of same advice (word overlap), `looks_agricultural(q)` off-topic guard, prepared-question lookup and matching (`app/query_cache.py`), dose chip detection, crop/state filters, and rule-based script/language detection (`scripts/clean_data.py`).

## System Architecture & Workflow
![How Kisan Sawal works: offline, Param 2 turns past KCC questions and answers into vectors once; live, Param 2 turns the farmer's question into a vector, numpy finds the closest past questions, and a cut-off decides sure / weak / not sure](docs/architecture.png)

Purple boxes are the only places Param 2 Embedding is called. Diagram sources: `docs/diagram/*.html` (render: `NODE_PATH=$(npm root -g) node docs/diagram/render.js`).

### Detailed workflow & Honest Post-Cutoff Behaviour
![Detailed workflow: offline preparation and live search path, including fallback when the Param 2 API is down or has ended](docs/workflow.png)

Browser (static HTML/JS) → FastAPI → `app/search.py` → Indic `BM25` + `numpy` cosine over `mmap`-sharded `float16` Param 2 vectors (`vectors_000..005.npy`, `<250 MB` RAM), merged into `"Best matches"` via reciprocal rank fusion (`1 / (60 + rank)`). No vector database; API key stays strictly server-side.

- **Pre-cutoff / Live API search:** Each corpus record is embedded as `"crop: question + answer"` (first `600` chars, `embed_text_qa`), and each query is sent as `"crop: question"` when `split_words(q)` finds one crop name (`app/param2.py`).
- **After the `17 Dec 2026, 21:00 IST` API cutoff (`_api_ended() == True`):**
  - **Marathi (`mr`), Hindi (`hi`), English (`en`):** `data/query_cache_*` (`7,018` Param 2 vectors generated before the `18 Dec` expansion) serves exact prepared matches and rule-based closest prepared questions (`app/query_cache.py`, `app/agri_words.py`, displaying the matched prepared question on screen). Other queries receive word search plus prepared suggestions.
  - **Tamil (`ta`), Gujarati (`gu`), Punjabi (`pa`), Telugu (`te`), Odia (`or`, Beta), Bengali (`bn`, Beta):** Because `data/query_cache_*` predates the `18 Dec` expansion and new Param 2 query embeddings cannot be generated after the cutoff, queries in these 6 languages automatically fall back to our extended Indic `bm25_ans` word search (fixed via `_is_indic()` `U+0900–U+0D7F` in `app/search.py` and `TOKEN` preserving Indic combining vowel signs `U+0900–U+0DFF` plus multilingual `STOPWORDS` in `app/textutil.py`).
  - **Off-topic / OOS safety gate:** Whenever no Param 2 score is available, rule-based Indic `looks_agricultural(q)` (`app/query_cache.py`, `app/agri_words.py`) checks for a recognized crop or farming term across all 9 languages; non-agricultural queries (e.g., `"cricket score"`, mobile recharge, recipes) immediately return `"not sure"` and the KCC helpline (`1800-180-1551`) instead of stray keyword hits.

## Data
- **Official source:** Kisan Call Centre (KCC) transcripts, Ministry of Agriculture & Farmers Welfare, Government of India, published via [data.gov.in](https://www.data.gov.in/) (Resource ID `cef25fe2-9231-4128-8aec-2c948fedd43f`, GODL-India; attribution required).
- **Datasets used:** [`AnmolNimmala0/kcc-farmer-query-transcripts`](https://huggingface.co/datasets/AnmolNimmala0/kcc-farmer-query-transcripts) (`14,248,464` rows) and [`Omegaindebt/Kisan_Call_Centre_Transcripts`](https://huggingface.co/datasets/Omegaindebt/Kisan_Call_Centre_Transcripts) (`1,000,000` rows). `judicialmind/KCC-Pairs` is excluded (CC BY-NC-SA 4.0); `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark` is never used in the product or claimed as native validation.
- **Processed corpus (`50,472` records) & audit (`reports/multilingual_data_audit.md`, `DATA.md`):**
  - Full `15,248,464`-row audit yielded `4,431,913` quality+PII-passed rows, `52,714` exact `Anmol ∩ Omega` overlaps, `902,836` unique Q–A pairs (`100%` Latin-script `QueryText`), and `131,520` unique non-`Others` agronomic pairs under full production cleaning across the 7 audited regional languages (`ta` `70,453`, `gu` `40,828`, `pa` `11,056`, `te` `3,310`, `or` `2,863`, `bn` `1,770`, `kn` `1,240`).
  - Final `data/corpus.jsonl` (**`50,472` records**): `15,000` each for `mr`, `hi`, `en` (`kcc000000`–`kcc044999`) + **`912`** each for `ta`, `gu`, `pa`, `te`, `or` *(Beta)*, `bn` *(Beta)* (`kcc045000`–`kcc050471`, preserving `orig_call_id`, `source_dataset`, `source_file`, `row_index`), plus `450` held-out records in `data/heldout.jsonl` (`mr/hi/en`) and `800` held-out records in `data/heldout_multilingual.jsonl` (`150` each `ta/gu/pa/te`, `100` each `or/bn`). All `50,472` records are embedded with Param 2 as `"crop: question + answer"` (first `600` chars).

## Evaluation
Full details: [`EVALUATION.md`](EVALUATION.md), [`reports/AI_JUDGED_EVAL.md`](reports/AI_JUDGED_EVAL.md), [`reports/multilingual_field_choice.md`](reports/multilingual_field_choice.md), and [`reports/multilingual_eval.md`](reports/multilingual_eval.md).

### 1. Marathi, Hindi & English Baseline + Non-Regression (`50,472`-record index)
- **Non-regression (`mr/hi/en`, `84` tuning queries via saved Param 2 query vectors):** **`57/84` (`67.9%`) Hit@3** (`45/84` = `53.6%` Hit@1: Marathi `20/34`, Hindi `21/34`, English `16/16`) — zero regression relative to the `45,000`-record baseline (`57/84`; English `94%`, Hindi Dev `88%`, Marathi Dev `88%`, romanised `35%` vs `<=24%` word search).
- **Unseen fresh evaluation (`36` questions never used for tuning, `45k` Param 2 live):** **`22/36` (`61%`)** Hit@3 (English `10/10`, Marathi `6/13`, Hindi `6/13`; vs `19/36` word search).
- **AI-assisted result-by-result review (`reports/AI_JUDGED_EVAL.md`, not part of the product):** **`54/84` (`64%`)** Hit@3 with Best matches vs `46/84` (`55%`) words alone (English `100%`, Hindi Dev `94%`, Marathi Dev `76%`).
- **Off-topic vs farming (`45k` Param 2 live):** Median best score `0.60` vs `0.88`; below `0.709` returns `"not sure"` + helpline (`4/24` off-topic queries scored above `0.709` into the greyed low-confidence tier).
- **Latency:** `~0.5 s` median (`0.84 s` p95) including the Param 2 API call.

### 2. Multilingual Expansion (`ta, gu, pa, te, or, bn`)
- **Pre-cutoff Param 2 field-strategy ablation (`reports/multilingual_field_choice.md`, `944` records, `134` native questions, `180` held-out, `12` native OOS):**
  - `embed_text_qa` (`"crop: question + answer"`): **`61.2%` (`82/134`)** Native Recall@3 (`41.0%` Recall@1, `+0.3064` OOS separation margin), beating English-question-only `embed_text` (**`44.0%`**, `59/134`) by `+17.2` points (`embed_text_a`: `67.2%` / `90/134`; `embed_text_qa` led Gujarati `19/23`, Telugu `13/24` = `54.2%`, and Held-Out Recall@3 `10.0%` vs `7.2%`). Retained `embed_text_qa` so all `50,472` vectors share one aligned Param 2 space.
- **Post-cutoff offline multilingual fallback (`reports/multilingual_eval.md`, `bm25_ans` + `looks_agricultural`):**
  - **`140` native-script `DRAFT` agricultural questions (`eval/questions_multilingual_draft.jsonl`):** **`140/140`** answerable in the `50,472` index (`0` false `"not sure"`), **`139/140` (`99.3%`)** top-1 answer-language accuracy, Recall@1 `37/140` (`26.4%`), Recall@3 `58/140` (`41.4%`; `ta` `12/25`, `gu` `12/25`, `pa` `11/25`, `te` `2/25`, `or` `12/20`, `bn` `9/20`). Plain uncached BM25 scores `8.0%` (`2/25`) on Telugu due to agglutinative suffixation (`వరిలో`, `మిరపలో`), whereas live **Param 2 `embed_text_qa`** achieved **`54.2%` (`13/24`)** (`+46.2` percentage points).
  - **Out-of-scope rejection (`eval/oos_multilingual_draft.jsonl`):** **`12/12` (`100%`)** native off-topic queries across `ta, gu, pa, te, or, bn` returned `not_sure: true` with helpline `1800-180-1551`.
  - **`800` unseen held-out KCC questions (`data/heldout_multilingual.jsonl`):** Word-search Crop@3 **`72.7%–82.0%`** (`ta` `74.0%`, `gu` `72.7%`, `pa` `72.7%`, `te` `80.7%`, `or` `82.0%`, `bn` `82.0%`).
- **Draft / pending-native-review disclaimer:** All `140` multilingual test questions, `12` OOS questions, UI translations (`app/static/app.js`, `labels.js`), and keyword lists (`app/agri_words.py`, `app/query_cache.py`) remain `DRAFT` pending review by native speakers; neither `Indic-KCC-Agri-Advisory-Benchmark` nor any translation API is used or claimed as native validation. *(Earlier 17 Dec 14-question cross-script check on the pre-expansion 45k corpus (`2/14`, all weak-tier) is archived in [`reports/spot_check_7_languages.md`](reports/spot_check_7_languages.md).)*

## Limits and safety
Answers are 2015–2023 Kisan Call Centre replies (2009–2024 raw) and may be outdated or unsafe if applied directly. Every card displays the original call date, dosage warnings where applicable, and instructs farmers to confirm with a local Krishi Vigyan Kendra or call **1800-180-1551** before spraying. Language labels are heuristic, and evaluation questions/glossaries marked `DRAFT` were authored for testing rather than collected directly from farmers or yet reviewed by native speakers.

## Building timeline
The published rules say building starts on 16 December 2026, 6 pm IST. **This project started on 15 December 2026** (first commits are timestamped 15 December, about 10:30 am IST, see `git log`) because the team WhatsApp group said the organisers allow building from 15 December, 9 am IST. The team later asked the organisers by phone and was told building from 15 December is allowed (**verbal confirmation only; no written record at the time of writing**). Commit times are real and unedited.

## Cost
₹0 to the team. The Param 2 API was provided by the competition organisers (`~483.79` total API credits across initial + multilingual indexing, caching, ablation, and evaluation; **`331.68` credits** for the final `50,472`-record index = `292.19` initial `45,000` + `39.49` incremental `5,472`). Each live search makes 1 Param 2 query call of ~15–30 tokens. Public demo tunneling instructions are in [`deploy/LAPTOP_DEMO.md`](deploy/LAPTOP_DEMO.md).

## Run it yourself
Everything the app needs (cleaned `50,472`-record corpus, Param 2 vectors, `7,018` prepared questions, and static assets) is included in this repository.

```bash
git clone --depth 1 -b claude/lucid-gauss-4mwa90 https://github.com/madhavzanwar/embeddathon.git
cd embeddathon
python3 -m pip install -r requirements.txt
export BHARATGEN_API_KEY=your-key-here      # Windows PowerShell: $env:BHARATGEN_API_KEY="your-key-here"
SUBMISSION_MODE=1 python3 -m uvicorn app.main:app --port 8000
```

Open **http://localhost:8000** (farmer landing page & search app) and **http://localhost:8000/board** (officer analytics board). Keep `BHARATGEN_API_KEY` only in your environment variable—never commit it to any file. Without a key, or after the live API window ends, the app seamlessly serves `7,018` prepared-question Param 2 vectors (`mr/hi/en`), Indic `bm25_ans` word search protected by `looks_agricultural(q)`, and saved examples under `250 MB` RAM.

For local offline development with the hash stand-in (shows a red banner, refused when `SUBMISSION_MODE=1`):
```bash
EMBED_BACKEND=hash_standin python scripts/embed_corpus.py --backend hash_standin
EMBED_BACKEND=hash_standin VECTORS_DIR=data/standin uvicorn app.main:app --port 8000
```

### Project structure
- `app/` — FastAPI backend (`main.py`, `param2.py`, `search.py`, `query_cache.py`, `board.py`, `themes.py`, `bm25.py`, `consensus.py`, `agri_words.py`, `textutil.py`) and zero-build frontend (`app/static/`).
- `data/` — Cleaned `50,472`-record corpus (`corpus.jsonl`), `2,048`-dim `float16` Param 2 vector shards (`vectors_000..005.npy`), `7,018` prepared query vectors (`query_cache_*`), held-out splits (`heldout.jsonl`, `heldout_multilingual.jsonl`), KCC call counts (`call_counts.json`), and crop alias dictionary (`crop_name_aliases.json`).
- `scripts/` — Data cleaning, corpus embedding, query caching, calibration, evaluation, and submission checks.
- `eval/` & `reports/` — Draft evaluation sets (`questions_multilingual_draft.jsonl`, `oos_multilingual_draft.jsonl`, etc.) and audit/evaluation reports (`multilingual_data_audit.md`, `multilingual_field_choice.md`, `multilingual_eval.md`, `AI_JUDGED_EVAL.md`).
- `tests/` — Automated test suite (`python -m pytest -q`).
- `docs/` — Architecture/workflow diagrams and desktop/mobile screenshots.

## Credits
KCC data: Ministry of Agriculture & Farmers Welfare, Government of India (GODL-India). Diagrams: drawn in code with rough.js (Preet Shihn, MIT, licence in `docs/diagram/vendor/`) and Plus Jakarta Sans. Open-source libraries: FastAPI, uvicorn, numpy, httpx, pandas, pyarrow, rank-bm25, pydantic. Fonts (self-hosted, subset, no CDN): Plus Jakarta Sans (The Plus Jakarta Sans Project Authors) and Noto Sans Devanagari (The Noto Project Authors), both SIL Open Font License 1.1; licence texts in `app/static/fonts/`. Coding assisted by AI coding tools (allowed by competition rules). No code copied from other projects.
