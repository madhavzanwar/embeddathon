# NOTES.md — blockers, API facts, decisions (append, newest last)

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
