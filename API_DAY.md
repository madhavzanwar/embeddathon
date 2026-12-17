# API day checklist (when the Param 2 key and docs arrive)

> **Working document from planning and building (15–17 Dec 2026), kept as an honest record; parts are out of date.** Current state of the product: `README.md`; results: `EVALUATION.md`.

> **16 Dec update (facts, see NOTES.md):** the API format is known and implemented in `app/param2.py`. The key is
> held by this cloud environment's proxy (never in a file): run commands with `BHARATGEN_API_KEY=proxy-injected`.
> **The limit is credits, not time:** BUDGET 100 = 1,000,000 tokens at 0.0001 per token; the whole corpus would
> cost about 85. The runbook plans by `--corpus-budget` (default 75) and the embedding stops at that cap.
> The field comparison is skipped by default (about 0.0027 credits per record); `--compare-records N` runs it.

One command does the heavy part: `python scripts/api_day.py`. It is resumable: after any stop, fix the cause and
run the same command again. It was rehearsed end to end on the stand-in on 15–16 Dec (`--rehearsal`).

Deadline: submit before **17 Dec 2026, 6 pm IST**. API access ends at the same time (config `api_end_iso`).

## 1. Before the run (about 30–60 min, by hand)
1. Put the key in `.env` as `BHARATGEN_API_KEY=...` (never commit it; `.env` is gitignored). Or export it in the shell.
2. Read the API docs and note: endpoint URL, auth header, request body, response shape, **batch limit**,
   **max text length**, whether query and document texts need a prefix or flag, **rate limits / daily quota**,
   vector size. Write these facts into `NOTES.md` (facts only, no key).
3. Implement `_call_param2_api` in `app/param2.py` (the only place that calls the model). Map HTTP 429 to
   `RateLimited`, 5xx and timeouts to `ApiUnavailable`, "access ended" to `ApiEnded`. Remove the `TODO(API-FORMAT)` text.
   If the docs need a prefix per `kind` ("query" vs "document"), add it there.
4. `python -m pytest -q` must stay green (the adapter tests use a fake transport).
5. If there is a daily quota: the run needs about 45,000 corpus texts + 4,000 (field comparison) + about 650
   (evaluation and calibration, run twice) + 700 (prepared questions) + 100 (probe) ≈ **52,000 texts**. If the quota is lower, use
   `--skip-compare` and a smaller `--budget-hours`, or ask the organisers.

## 2. The run
```bash
python scripts/api_day.py --budget-hours 2
```
| Step | What it does | If it stops |
|---|---|---|
| preflight | key, adapter, API not ended, disk | do what the message says |
| probe | speed, batch and length limits → `reports/api_probe.json` | adapter or key problem: check the docs and `logs/model_calls.jsonl` (status codes, no texts) |
| lengths | longest record must fit the length limit | ask before cutting texts (it changes what is embedded) |
| compare | `crop: question` vs question-only on 2,000 records → `reports/field_choice.md` | rule fixed in advance (lead ≥ 3 of 84 hits) |
| plan | records that fit in the budget at 70% of the measured speed | raise `--budget-hours` or accept fewer records (first N stay balanced) |
| embed | embeds; saves progress every 5 batches and on any error | run the same command again: it resumes |
| smoke | 3 searches (mr/hi/en) work | read the printed results |
| prepare | about 676 likely questions → Param 2 query vectors (`data/query_cache_*`), so the demo still does meaning search after the API ends | must run before 17 Dec 6 pm; `--from prepare` |
| evaluate | `reports/EVALUATION_DRAFT.md` (per language and script) | |
| calibrate | writes the "sure"/"weak" cut-offs into `config.json` | |
| examples | saves 8 labelled real results for when the API is gone | |
| readme | writes measured call counts into README | |
| check | `scripts/check_submission.py`: lists what is still missing | fix and rerun `--from check` |

`python scripts/api_day.py --status` shows progress. `--from <step>` redoes from a step.

## 3. After the run (by hand)
1. Read `reports/EVALUATION_DRAFT.md` and `reports/field_choice.md`; write `reports/EVALUATION.md` for the judges
   (numbers per language and script, the failures as they are, what the threshold does, limits). Separate facts
   from opinions. Never quote stand-in numbers.
2. Look at the app (`uvicorn app.main:app`) with real vectors: the red stand-in banner must be gone.
3. Size: vectors are saved as shards `data/vectors_000.npy`, ... under 40 MB each, so GitHub (100 MB limit) accepts them.
4. Commit (author `madhavzanwar`, real dates): vectors, meta, prepared questions (`data/query_cache_*`), config, saved examples, reports, README. Push.
5. Host choice, from measurements on 15 Dec (45,000 records, stand-in run, Docker test on this machine):
   server peak RAM about 490 MB with 256-number vectors, 600 MB with 1,024, 800 MB with 2,048. Image 394 MB.
   So a 512 MB free tier (e.g. Render) is too small; Hugging Face Spaces free CPU (16 GB) fits.
   Docker test passed: with `SUBMISSION_MODE=1` (set in the image) the stand-in is refused at start;
   with it off, search, the board and its call counts work.
6. Deploy: follow `deploy/hf_space/SETUP.md` (Factory rebuild after pushing the vectors). (free tier; set `BHARATGEN_API_KEY` as a host secret, `SUBMISSION_MODE=1` is already in the Dockerfile).
   Test the live link in a private window: Marathi, Hindi, English, a "not sure" question, the board.
7. `python scripts/check_submission.py` passes. Submit the link before 17 Dec 6 pm IST.
