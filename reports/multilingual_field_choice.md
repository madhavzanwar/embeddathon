# Phase 5 Embedding Strategy Comparison (Multilingual KCC Sample)

Real **Param 2 Embedding** test (`944` sample records across `ta, gu, pa, te, or, bn`, `134` native Indic test questions, `180` held-out KCC questions, `12` native off-topic queries; runtime `142.9s`).

| Indexed Field | Native Query Recall@1 | Native Query Recall@3 | Held-Out Crop@3 | Held-Out Recall@3 (Jaccard>=0.20) | Median In-Scope Top1 | Median OOS Top1 | Separation Gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| `embed_text` (`crop: question`) | 29.8% (40/134) | 44.0% (59/134) | 52.2% | 8.9% | 0.8045 | 0.5245 | +0.2799 |
| `embed_text_a` (`crop: answer`) | 47.0% (63/134) | 67.2% (90/134) | 57.8% | 7.2% | 0.8009 | 0.5005 | +0.3004 |
| `embed_text_qa` (`crop: question + answer`) | 41.0% (55/134) | 61.2% (82/134) | 53.9% | 10.0% | 0.8113 | 0.5049 | +0.3064 |

## Native Indic Query Recall@3 Breakdown by Language

| Language | `embed_text` (Q) | `embed_text_a` (A) | `embed_text_qa` (Q+A) |
|---|---:|---:|---:|
| `ta` | 10/25 | 18/25 | 15/25 |
| `gu` | 8/23 | 17/23 | 19/23 |
| `pa` | 15/24 | 16/24 | 13/24 |
| `te` | 11/24 | 11/24 | 13/24 |
| `or` | 8/20 | 18/20 | 13/20 |
| `bn` | 7/18 | 10/18 | 9/18 |

## Finding
- **Both `embed_text_a` (`67.2%`) and `embed_text_qa` (`61.2%`) strongly outperform `embed_text` (`44.0%`, `+17.2` to `+23.2` points on Native Recall@3)** because KCC `QueryText` entries are written in English by call-centre staff while Indic agricultural terms live in `KccAns`.
- `embed_text_a` led raw Native Recall@3 (`90/134`, `67.2%`, especially in `ta` and `or`), whereas **`embed_text_qa`** (`crop: question + answer (first 600 chars)`) led **`gu` (`19/23`)**, **`te` (`13/24`)**, **Held-Out Recall@3 (`10.0%` vs `7.2%`)**, and **In-vs-OOS separation (`+0.3064` vs `+0.3004`)**.
- Therefore we retain **`embed_text_qa` (`crop: question + answer (first 600 chars)`)** for the expanded multilingual index so all `45,000` existing `en/hi/mr` Param 2 vectors remain directly compatible in the exact same embedding space (paired with `"crop: question"` query prefixing and rank fusion with Indic `bm25_ans`).
