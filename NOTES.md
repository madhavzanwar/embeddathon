# NOTES.md — blockers, API facts, decisions (append, newest last)

> **Working document from planning and building (15–17 Dec 2026), kept as an honest record; parts are out of date.** Current state of the product: `README.md`; results: `EVALUATION.md`.

- 15 Dec: building started before the official 16 Dec 6 pm start, based on an unconfirmed WhatsApp announcement. Needs written confirmation (Doubt question #1).
- data.gov.in, kcc-chakshu.icar.gov.in not reachable from the build sandbox (503 / 502). Dev data taken from an HF mirror with identical schema.
- Benchmark dataset (sthanika-ai) is gated: owner must request access.
- Many GitHub repos listed in the brief could not be opened with `gh` (repo scope); only two READMEs read via raw.githubusercontent.com. No code from them was copied.
- Param 2 API format: UNKNOWN. See app/param2.py TODO(API-FORMAT).
- 15 Dec (build): data findings: corpus questions are Latin script only; answers Latin/Devanagari. Language label = answer language (heuristic). Marathi pool after cleaning: 4,976 usable rows, 2,500 used. See DATA.md.
- 15 Dec: stand-in vectors in data/standin (gitignored). Stand-in eval: 0% Marathi/Hindi (no cross-script ability), as expected; not a Param 2 result.
- Dev stack installed with pip into the sandbox; pip check for banned libs via scripts/check_submission.py.
- UI strings (mr/hi) are developer drafts: owner must review wording.
- config.json not_sure thresholds are null (uncalibrated) until real Param 2 eval data exists.
- TODO(API): adapter real backend; prefix/format tests; corpus embedding; real eval; saved examples; deployment; Doubt questions (PLAN.md section 13).
- 15 Dec: owner reports organisers confirmed by PHONE that building from 15 Dec is allowed. Verbal only. New end time not stated: assuming 17 Dec 6 pm IST unchanged (config.json api_end_iso). Ask for written confirmation when possible.
- 15 Dec: dataset finalised (7,963 records + 300 held out). Fixed: romanised-Hindi answers dropped, Marathi/Hindi label by marker words, mandi/price rows dropped, registration IDs dropped, prefixes stripped for embedding. Phase 2 must compare embed_text vs embed_text_q.
- 15 Dec: downloaded AnmolNimmala0/kcc-farmer-query-transcripts: 1,000 parts, 647 MB, **14,248,464 rows** (the dataset's own cleaning_summary.json says 17,510,104 scanned; mismatch unexplained, we report our count). Stored in data/raw/kcc_full (gitignored). Rebuilding corpus at 15,000 per language + 150 held out per language.


## Param 2 API facts (16 Dec 2026, from the organisers' workshop notebook + 2 test calls)
Facts (source: workshop notebook "Param Embeddings Lab · BharatGen Techfest '26", and our own calls):
- Endpoint `POST https://api-3cf4b59f.bharatgen.com/v1/embeddings`, header `Authorization: Bearer <key>`,
  body `{"model": "param2-embedding", "input": <string or list of strings>}` (OpenAI-style). Batching works.
- Response `{"model", "object": "list", "data": [{"object", "index", "embedding"}], "usage": {"prompt_tokens",
  "total_tokens", "cost"}}`. Vector size **2048**, already length 1.0. No query/document prefix in the notebook.
- Errors seen/listed: 401 bad key, 400 bad body, 429 rate limit. Error JSON `{"error": {"message", "type", "code"}}`.
- Cloudflare refuses Python's default request header (HTTP 403, "error code: 1010"); a plain app name works.
- Header `X-Ratelimit-Team_member-Limit-Requests: 600`; remaining went 599 → 598 over our 2 calls (a batch counts
  as 1 request). The time window is not stated.
- Cost: `usage.cost` = 0.0001 per token (12 tokens → 0.0012; 1,195 tokens → 0.1195). Portal shows BUDGET 100.
- Measured on 60 corpus `embed_text` records (20 per language): 19.9 tokens per record, 0.367 tokens per character.
- Workshop examples: translation pair cosine 0.958, related topic 0.626, unrelated 0.414; Hindi question vs English
  FAQ 0.81–0.82 (cross-lingual works on their examples).

Calls made outside `app/param2.py` (development, before the adapter existed; not part of the product): 16 Dec,
2 successful test calls with curl/urllib (1 text, then a batch of 60 corpus records; total cost 0.1207) and
3 requests refused by Cloudflare (never reached the API).

Inferences (not confirmed):
- If BUDGET 100 is in the same unit as `usage.cost`, the account has about 1,000,000 tokens in total. Check: the
  portal's SPENT should now read about 0.12.
- The whole 45,000-record corpus would cost about 85 (849,840 tokens est. from characters). So the budget, not
  time, limits the corpus size; the field comparison (about 6 at 2,000 records) is likely not affordable.
- 600 requests may be a total or a long-window limit (the counter did not reset between calls minutes apart):
  use large batches.

## 17 Dec 2026
- Teammate added a browser voice assistant (speech recognition + text-to-speech) late on 16 Dec and reverted it themselves (`b6c982d`); the rules forbid both. Nothing of it remains in the app (`check_submission.py` checks).
- Teammate reworded the romanised test questions and the prepared-question templates for natural grammar (`f254609`); everything was re-embedded and re-measured (EVALUATION.md section 4).
- Shipped "crop: question" query wording and rank fusion after report-only experiments (EVALUATION.md section 10). On 36 fresh questions committed before their only run (`388d7fc`), the app finds a right answer in the top 3 for 22 of 36 (61%), against 20 for the 16 Dec app (section 11).
- Known weakness: 4 of 24 off-topic questions score above the "weak" cut-off (0.7089) and get greyed answers instead of "not sure". Kept as is until cut-offs are set from human marks.
- Still open: written confirmation of the 15 Dec start (Doubt section); human marks (`reports/manual_review.csv`).

