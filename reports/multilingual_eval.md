# Multilingual Evaluation Report (`reports/multilingual_eval.md`)

**Evaluation Date:** 18 December 2026  
**Corpus & Vector Index:** `50,472` KCC records (`15,000 mr`, `15,000 hi`, `15,000 en`, plus `912` each for `ta`, `gu`, `pa`, `te`, `or`, `bn`), all indexed with real **Param 2 Embedding** vectors (`data/vectors_000..005.npy`, `2,048` dim, `float16`, field `embed_text_qa` = `"crop: question + answer"` first 600 chars, total index API cost `331.68` credits).

---

## 1. Non-Regression on Marathi, Hindi & English (Saved Param 2 Query Vectors)

Evaluated on the `84` existing tuning queries (`eval/questions_draft.jsonl` + `eval/questions_romanised_draft.jsonl`) using saved Param 2 query vectors (`SUBMISSION_MODE=1`, `data/query_cache_*`) against the `50,472`-record index:

| Language | N | Hit@1 | Hit@3 |
|---|---:|---:|---:|
| Marathi (`mr`, Dev + romanised) | 34 | `14/34` (`41.2%`) | `20/34` (`58.8%`) |
| Hindi (`hi`, Dev + romanised) | 34 | `17/34` (`50.0%`) | `21/34` (`61.8%`) |
| English (`en`) | 16 | `14/16` (`87.5%`) | `16/16` (`100.0%`) |
| **Total (`mr` + `hi` + `en`)** | **84** | **`45/84` (`53.6%`)** | **`57/84` (`67.9%`)** |

Zero regression relative to the `45,000`-record baseline (`57/84` reported in [`EVALUATION.md`](../EVALUATION.md)).

---

## 2. Pre-Cutoff Param 2 Field Strategy Experiment (`ta, gu, pa, te, or, bn`)

Before the 17 Dec 2026 API cutoff, we ran a held-out comparison across `944` stratified multilingual KCC records, `134` answerable native-script draft questions, `180` unseen held-out KCC examples, and `12` native OOS queries using live **Param 2 Embedding** calls ([`reports/multilingual_field_choice.md`](multilingual_field_choice.md)):

| Indexed Field | Native Recall@1 | Native Recall@3 | Held-Out Crop@3 | Held-Out Jaccard>=0.20@3 | OOS Margin |
|---|---:|---:|---:|---:|---:|
| `embed_text` (`crop: question`) | `29.8%` (`40/134`) | `44.0%` (`59/134`) | `52.2%` | `8.9%` | `+0.2799` |
| `embed_text_a` (`crop: answer`) | `47.0%` (`63/134`) | `67.2%` (`90/134`) | `57.8%` | `7.2%` | `+0.3004` |
| `embed_text_qa` (`crop: question + answer`) | `41.0%` (`55/134`) | `61.2%` (`82/134`) | `53.9%` | `10.0%` | `+0.3064` |

Both `embed_text_a` and `embed_text_qa` strongly outperform English-question-only `embed_text` (`+17.2` to `+23.2` points) because KCC questions are typed in English while Indic terminology resides in `KccAns`. We retained `embed_text_qa` so all `50,472` Param 2 vectors share one aligned embedding space.

---

## 3. Post-Cutoff Offline Multilingual Fallback (`bm25_ans` + `looks_agricultural`)

Note: Pre-computed `data/query_cache_*` (`7,018` Param 2 query vectors) was generated before the `18 Dec` expansion covered `mr`/`hi`/`en` only. After the `17 Dec 2026, 21:00 IST` API cutoff (`_api_ended() == True`), live queries in `ta, gu, pa, te, or, bn` automatically use our extended Indic `BM25` word search (`bm25_ans`) protected by the rule-based Indic `looks_agricultural(q)` safety gate (`app/query_cache.py`, `app/agri_words.py`).

### 3.1 `140` Native-Script Draft Agricultural Questions (`eval/questions_multilingual_draft.jsonl`)

| Language | Script | Status Tier | N | Answerable in 50.4k | Recall@1 | Recall@3 | Top-1 Answer-Lang Acc | Not Sure |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Tamil (`ta`) | Tamil | Full | 25 | 25 | `8/25` (`32.0%`) | `12/25` (`48.0%`) | `25/25` (`100%`) | `0` |
| Gujarati (`gu`) | Gujarati | Full | 25 | 25 | `7/25` (`28.0%`) | `12/25` (`48.0%`) | `25/25` (`100%`) | `0` |
| Punjabi (`pa`) | Gurmukhi | Full | 25 | 25 | `6/25` (`24.0%`) | `11/25` (`44.0%`) | `24/25` (`96%`) | `0` |
| Telugu (`te`) | Telugu | Full | 25 | 25 | `2/25` (`8.0%`) | `2/25` (`8.0%`) | `25/25` (`100%`) | `0` |
| Odia (`or`) | Odia | Beta | 20 | 20 | `9/20` (`45.0%`) | `12/20` (`60.0%`) | `20/20` (`100%`) | `0` |
| Bengali (`bn`) | Bengali | Beta | 20 | 20 | `5/20` (`25.0%`) | `9/20` (`45.0%`) | `20/20` (`100%`) | `0` |
| **Total** | | | **140** | **140 (`100%`)** | **`37/140` (`26.4%`)** | **`58/140` (`41.4%`)** | **`139/140` (`99.3%`)** | **`0`** |

- **Observation on Telugu (`te`):** Plain BM25 scores `8.0%` (`2/25`) on uncached native Telugu questions due to agglutinative suffixation (`వరిలో`, `మిరపలో`, `పత్తిలో`) that fails exact token matching without Param 2 vectors — whereas **Param 2 `embed_text_qa`** achieved **`54.2%` (`13/24`)** Recall@3 in Section 2 (`+46.2` percentage points higher!).

### 3.2 Out-of-Scope Rejection (`eval/oos_multilingual_draft.jsonl`)

- **`12 / 12` (`100%`)** native-script off-topic queries across `ta, gu, pa, te, or, bn` (mobile recharge, cricket, train tickets) returned `not_sure: true` with the helpline `1800-180-1551`.

### 3.3 `800` Unseen Held-Out KCC Questions (`data/heldout_multilingual.jsonl`)

| Language | Held-Out N | Word Search Crop@1 | Word Search Crop@3 | Strict Jaccard>=0.20@3 |
|---|---:|---:|---:|---:|
| Tamil (`ta`) | 150 | `90/150` (`60.0%`) | `111/150` (`74.0%`) | `26/150` |
| Gujarati (`gu`) | 150 | `87/150` (`58.0%`) | `109/150` (`72.7%`) | `7/150` |
| Punjabi (`pa`) | 150 | `97/150` (`64.7%`) | `109/150` (`72.7%`) | `19/150` |
| Telugu (`te`) | 150 | `107/150` (`71.3%`) | `121/150` (`80.7%`) | `30/150` |
| Odia (`or`, Beta) | 100 | `70/100` (`70.0%`) | `82/100` (`82.0%`) | `12/100` |
| Bengali (`bn`, Beta) | 100 | `77/100` (`77.0%`) | `82/100` (`82.0%`) | `14/100` |

---

## 4. Honest Limitations & Status
- **Draft Status (Pending Native-Speaker Review):** All `140` multilingual test questions, `12` OOS questions, UI translations (`app/static/app.js`, `labels.js`), and agricultural keyword lists (`app/agri_words.py`, `app/query_cache.py`) were authored with rule-based engineering/AI coding assistance and are explicitly flagged `DRAFT` until checked by native speakers. Neither `Indic-KCC-Agri-Advisory-Benchmark` nor any translation API was used in the product or presented as human review.
- **Unsupported Languages:** **Kannada (`kn`)** (`1,240` clean non-`Others` pairs across `131` crops across all `15.25M` KCC rows), **Malayalam (`ml`, `655`)**, **Assamese (`as`, `308`)**, and **Urdu (`ur`, `288`)** remain excluded from the UI and search corpus due to insufficient coverage.
