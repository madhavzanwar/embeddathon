# PHASES.md — build phases

> **Working document from planning and building (15–17 Dec 2026), kept as an honest record; parts are out of date.** Current state of the product: `README.md`; results: `EVALUATION.md`.

Every prompt below begins implicitly with: "Read CLAUDE.md and PLAN.md first. Follow the rules. Commit at the end of each step as `madhavzanwar`, real timestamps, no attribution lines."
Phases 0–1A (marked **PRE**) are independent of the Param 2 API and were started on 15 Dec on the basis of an **unconfirmed** WhatsApp announcement (see CLAUDE.md "TIMING RISK").

## Phase 1 (PRE) — Skeleton + adapter (≈1 h)
- Goal: runnable skeleton; one adapter file; stand-in that cannot ship.
- Files: `.gitignore .env.example requirements.txt config.json app/param2.py app/__init__.py tests/test_adapter.py`
- Steps: skeleton → adapter with `embed_texts(list[str], kind)`, retries with backoff, timeouts, typed errors (`ApiUnavailable`, `RateLimited`, `ApiEnded`), JSONL call log, `HASH_STANDIN` backend, real backend stub with `TODO(API-FORMAT)`; `SUBMISSION_MODE` refuses stand-in.
- Test: `pytest tests/test_adapter.py` (stand-in determinism, retry logic via fake transport, log lines written, SUBMISSION_MODE refusal, real backend raises clear "not configured").
- Done: tests pass; no key anywhere; stand-in vectors carry `backend: hash_standin`.
- Prompt: "Implement Phase 1 from PHASES.md. Do not guess the Param 2 request/response format; leave TODO(API-FORMAT)."

## Phase 2 — Test the API (16 Dec 6 pm, ≈1.5 h)
- Goal: learn the real API; run the 50-question idea check.
- Files: `scripts/probe_api.py`, update `app/param2.py`, `NOTES.md` (API facts), `eval/questions_draft.jsonl` (reviewed).
- Steps: fill `.env`; implement real call from the emailed docs; probe: single/batch latency, max batch, max length (token/char), vector dim, rate limit behaviour, error shapes, query-vs-document prefix test, determinism, empty input; run 50 questions against ~2k cleaned records; compute recall@3 vs BM25 per language.
- Test: `python scripts/probe_api.py` writes `reports/api_probe.md`.
- Done: API facts recorded; checkpoint decision (KEEP/SWITCH) written in NOTES.md. Budget 90 min.
- Prompt: "Phase 2: here are the API docs: <paste>. Implement the real adapter backend, run probe_api.py, summarise limits, run the 50-question check, recommend KEEP or SWITCH with numbers."

## Phase 3 — Data (PRE for cleaning; embedding after API) (≈2 h + background)
- Goal: cleaned corpus and saved vectors.
- Files: `scripts/clean_data.py scripts/embed_corpus.py data/corpus.jsonl data/vectors.npy data/vectors_meta.json tests/test_clean.py DATA.md`
- Steps: clean (templates, weather, PII masking, dedupe, language-by-script, stratified sample) → `corpus.jsonl`; embed in resumable batches via adapter only → fp16 `.npy` + meta (backend, dim, count, date).
- Test: unit tests for masking/dedupe; spot-check 30 random rows by eye; vectors count == corpus count; meta backend = param2 for submission.
- Done: corpus ~5–10k rows, licence/credit in DATA.md, vectors saved. Budget 2 h.

## Phase 4 — Search (PRE with stand-in, final with Param 2) (≈2 h)
- Files: `app/bm25.py app/textutil.py app/search.py config.json tests/test_search.py tests/test_bm25.py`
- Steps: BM25; cosine search; same-language boost; dedupe; "not sure" thresholds in config; `calibrate_threshold` from eval data.
- Test: unit tests incl. gibberish → not sure; relevance on stand-in is only a plumbing test.
- Done: `search(q, lang)` returns results/not_sure with scores; cut-off adjustable.

## Phase 5 — Screens (≈2 h)
- Files: `app/main.py app/static/*`
- Steps: Ask / Results / Not sure; side-by-side words vs meaning; large text; no mic; stand-in red banner; saved-example fallback; API error messages in plain words.
- Test: Playwright screenshot at 360×740; run with `uvicorn app.main:app`; test with API unavailable.
- Done: three screens work end to end on phone-size viewport.

## Phase 6 — Evaluation, saved examples, README, deploy (≈4 h)
- Files: `scripts/build_eval_sets.py scripts/evaluate.py scripts/gen_readme_calls.py reports/EVALUATION.md README.md app/saved_examples.json`, deploy config
- Steps: finalise question set (owner-reviewed), run eval on real vectors, choose thresholds from the curve, capture saved examples (labelled with date), generate model-call table from the log, deploy, write README (include timing disclosure).
- Test: eval report regenerates from scratch; deployed URL works on phone.
- Done: numbers per language incl. failures; README lists every call type and counts.

## Phase 7 — Final checks and submit (≈1.5 h, finish by 5:30 pm 17 Dec)
- Steps: `scripts/check_submission.py` (no stand-in, no secrets, only Param 2 deps), `git log -p | grep` secret scan, rules table re-check against the briefing, open link in private window, verify README renders, submit once.
- Done: submitted before 6 pm 17 Dec; confirmation noted.

### Generic phase prompt
"Read CLAUDE.md, PLAN.md, NOTES.md. Do Phase N of PHASES.md only. Commit after each step. Report: done, blocked, needs-API, owner-must-check. Stop."
