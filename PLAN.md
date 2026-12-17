# PLAN.md — Kisan past-answer finder (BharatGen Embeddathon 2026)

> **Working document from planning and building (15–17 Dec 2026), kept as an honest record; parts are out of date.** Current state of the product: `README.md`; results: `EVALUATION.md`.

Labels: **[F]** fact checked, **[A]** assumption, **[O]** opinion. No plan guarantees a win.

## 0. Status of the timing rule (important)
- [F] Official: building starts 16 Dec 2026 6 pm IST; planning is allowed before.
- [F] Owner reports the team WhatsApp group says judges allow building from 15 Dec 9 am IST. No written confirmation.
- [O] Risk is disqualification, not a lower score. Mitigations: README states the basis; real commit times only; Doubt-portal question (§13, #1, ask first); if refused, discard pre-6 pm work and rebuild from `PHASES.md` (everything is scripted, so a rebuild is fast).
- Pre-API work is limited to things independent of Param 2: skeleton, data cleaning, BM25, UI, eval harness, stand-in for dev.

## 1. Chosen idea, and the case against it
**Kisan past-answer finder:** type a farm problem in Marathi/Hindi/English → see up to 3 real past KCC answers to the same problem (with question, crop, district, date), or "not sure" + helpline 1800-180-1551.

Scores 1–5 (my opinion [O], on the five judging points; est. before seeing real scoring weights):

| Idea | Usefulness | India fit | Works end to end | Result quality (measurable) | Clear to explain | Total |
|---|---|---|---|---|---|---|
| A. KCC past-answer finder | 4 | 5 | 5 (data exists, one-step flow) | 3–4 (depends on noisy data; can evaluate cross-language) | 5 | **~22** |
| B. Government scheme finder (myScheme-style) | 5 | 5 | 3 (need scheme data; scraping/licence; eligibility is profile-based, not text) | 3 | 4 | ~20; most crowded sample idea |
| C. Complaint sorting + repeat finder | 3 | 4 | 3 (no good public complaint set; would need synthetic data → weak) | 3 | 3 | ~16 |
| D. Same story in many languages | 3 | 4 | 3 | 3 | 4 | ~17 |

[O] A is strongest **for a 2-person 24 h build** because real data with real multilingual text exists today, and the evaluation can be honest. B is higher in raw usefulness but needs a scheme dataset I cannot verify and is the most-copied idea. Checkpoint at ~8 pm 16 Dec (§10) can switch to C if Param 2 fails on Hindi/Marathi.

**Strongest reasons against A**
1. It is a listed sample idea; others will build it. Differentiators must be real: evidence per result, honest "not sure", per-language report with failures, word-vs-meaning comparison.
2. [F] KCC data is noisy: many `QueryText` rows are templates ("Farmer asked query on Weather"), `QueryType`/`Crop` labels contradict the text, many answers are weather bulletins or one-line chemical doses. Old advice can be wrong or unsafe.
3. [F] Questions are mostly typed by call-centre staff, largely English/transliterated; answers are in Hindi, English or regional scripts. We cannot translate, so a Marathi farmer may get a Hindi answer. Mitigation: same-language first, language chip on every result.
4. No ground-truth "same problem" labels exist. Evaluation must use proxies (translation pairs, held-out near-duplicates, manual labels) and say so.
5. [A] Judges may see "search over a Q&A log" as simple. Counter: it works, it is safe, it is measured, it is explained.

## 2. User and the one thing they can do
User: a smallholder farmer (or a family member / extension helper) on a cheap Android phone in Maharashtra / Hindi belt, who cannot reach a call-centre agent right now. **One thing:** type a problem in their language and see what the call centre actually told other farmers with the same problem — with date and source — or be sent to the helpline when the system is not sure.

## 3. Rule-by-rule compliance
| Rule | How we comply | Check |
|---|---|---|
| Param 2 Embedding only AI model | One adapter `app/param2.py`; no other model/library with a model (no sentence-transformers, no Chroma default model) | `scripts/check_submission.py` greps imports; `requirements.txt` reviewed |
| No hidden model call | Every call logged to `logs/model_calls.jsonl`; README table generated from it | call-count in README matches log |
| API key private | `.env` gitignored, server-side only, `.env.example` blank | `git log -p | grep` secret scan in Phase 7 |
| No sharing API access | Key never in frontend, repo or demo | |
| Building time | 15 Dec 9 am start is **unconfirmed** (see §0) | Doubt #1; README states it |
| Original work; credit | Own code; credits section for data and any reused MIT bits (none planned) | README credits |
| AI coding tools allowed | Used; disclosed in README | |
| Submit once with code, README, evaluation, optional demo | Phase 7 | |
| Handle API ending 17 Dec 6 pm | Saved example results labelled "saved Param 2 result, date"; runtime falls back to saved examples | `app/saved_examples.json` |
| Team ≤ 2, 18+, one team per person | Team of two (confirm both are 18+ and on no other team) | |
| No translation/OCR/voice/language-detection AI | User picks language; no mic; script check is a Unicode-range rule, not a model | |
| No classifier on Param 2 | Only cosine thresholds | Doubt #6 |
| Questions via Doubt only | Section 13 | |

## 4. Architecture
```
 Phone browser (static HTML/JS)
        │  POST /api/search {q, lang}
        ▼
 FastAPI (app/main.py) ──► app/search.py ──► BM25 (own code, no model)
        │                        │
        │                        ├──► app/param2.py ──► Param 2 API   (ONLY model call: embed query)
        │                        └──► vectors.npy (in-memory, cosine = matmul)
        └──► app/saved_examples.json (used when API is unavailable / ended)
 Offline (once): scripts/clean_data → data/corpus.jsonl → scripts/embed_corpus → data/vectors.npy (+ meta)
```
Data flow: query → adapter (log call) → vector → cosine vs corpus → top-k → same-language boost → cut-off check → results or "not sure". Word search runs in parallel and is shown beside.

| Choice | Why | Cost |
|---|---|---|
| Python + FastAPI + numpy | Fast to write; brute-force cosine over ≤50k×dim is milliseconds | ₹0 |
| No vector DB | [F] size is small; avoids default-model risk (Chroma) | ₹0 |
| Vectors in float16 `.npy` | halves size; compare to fp32 in eval | ₹0 |
| Own BM25 | no model, transparent | ₹0 |
| Vanilla JS, phone first | no build step to break | ₹0 |
| Hosting (decide Phase 6): Hugging Face Space (Docker) or Render free | [A] free tiers exist; Render free sleeps (cold start); HF Space keeps one app up. Fallback: run locally + screenshots/video | ₹0 |
| Param 2 API | provided by organisers; limits unknown | ₹0 (assumed) |

Alternatives compared for search: plain numpy (chosen), FAISS flat (extra dependency, no gain at this size), SQLite + blob (no gain), hosted vector DB (cost, key risk). Revisit only if corpus > ~200k.

## 5. Data plan
- Source (dev): Hugging Face mirror `Omegaindebt/Kisan_Call_Centre_Transcripts` — [F] 1,000,000 rows, 122 MB parquet, 13 columns (StateName, DistrictName, BlockName, Season, Sector, Category, Crop, QueryType, QueryText, KccAns, CreatedOn, year, month), years 2009–2024. [F] Mirror has no licence statement; underlying KCC data is released by the Government of India on data.gov.in under GODL-India (as stated by the AIKosh page and the benchmark README). [A] mirror = unmodified copy. Primary pages (data.gov.in, kcc-chakshu) could not be opened from the build sandbox (503/502) — re-verify licence and schema there before submission; GODL-India needs attribution.
- AIKosh page opened: says "Open Government License, India", ministry as author, redirects to data.gov.in.
- Test set `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark`: [F] gated (auto), licence GODL-India for data, MIT for code; 500 English questions + translations into 10 languages (5,500 rows), `license:other`. [A] translations are machine-made → not real farmer speech; say so in the report. Needs access request by the owner. Its LLM judge is **not** used.
- Cleaning (script `scripts/clean_data.py`): drop template/boilerplate queries ("Farmer asked query on …"), weather bulletins, too short (<3 words) or too long, empty answers, answers with phone numbers/names; mask phone numbers, emails, 10+ digit numbers; drop exact and near-duplicate (normalised text) pairs; keep a mix: ~60% Maharashtra, rest Hindi-belt + others, stratified over crops/years. Target **~8,000 records (done: 7,963)**; final size set by embedding throughput measured in Phase 2.
- Personal data: [F] district/block are present; farmers' names/phones occasionally appear in free text. We keep district + state only (drop block), mask numbers, never show agent IDs.
- Language label per record: **rule-based** (dominant Unicode script of the answer and question; Devanagari → Hindi/Marathi split by state = Maharashtra/Goa → Marathi, else Hindi; Latin → English). [A] heuristic, will be wrong sometimes; stated in README. Not a model.
- Credit: Ministry of Agriculture & Farmers Welfare, GoI, KCC data via data.gov.in, GODL-India; mirror credit.

> **Update 15 Dec (from the data):** corpus questions are Latin-script only (English / typed Hinglish); answers are English, Hindi or Marathi. So "language" in the product = language of the answer, and Devanagari queries are a cross-script test of Param 2. Corpus built: 7,963 records (2,974 en / 2,489 hi / 2,500 mr answers) + 300 held out. See DATA.md.

## 6. Search design
1. **Word search:** own BM25 over question+crop text (Unicode word tokens, lowercase, no stemmer). Hinglish/transliteration will hurt it — that is the visible point.
2. **Meaning search:** `embed(query)` via adapter → cosine with stored vectors. Embedding input = question text (+ crop). Whether Param 2 needs query/document prefixes is unknown → test in Phase 2 (both ways).
3. **Ranking:** top-20 by cosine; same-language results boosted (+bonus, config) so they list first; results de-duplicated by answer text; show 3.
4. **"Not sure":** show if top1 cosine < T1 or (top1 − top3 margin) too flat < T2. T1/T2 chosen from test data: in-scope held-out questions (should answer) vs out-of-scope questions (cricket, bank loans not in corpus, gibberish, other-state crops), pick T maximising F1 with "wrong-answer rate" capped (e.g. ≤10%). Per-language thresholds if distributions differ. Values stored in `config.json`; adjustable.
5. Side-by-side panel: "Words only" vs "Meaning" lists, highlight what meaning found that words missed.
6. Safety: every result shows date; footer "Old advice. Confirm dose with your KVK / call 1800-180-1551 before spraying."

## 7. Screens (phone first, large text, no microphone)
```
ASK                     RESULTS                         NOT SURE
┌──────────────────┐    ┌───────────────────────┐       ┌──────────────────┐
│ Kisan Sawal      │    │ ← Back   [मराठी ▾]     │       │ We are not sure. │
│ Language: मराठी  │    │ Meaning search ○ Words │       │ No close answer  │
│ [ ... textbox  ] │    │ ┌───────────────────┐ │       │ found.           │
│ crop (optional) │    │ │ Answer (large)     │ │       │ ☎ 1800-180-1551 │
│ [ Find answers ] │    │ │ Q: asked…  Crop    │ │       │ [Call]  [Back]   │
│ examples: …      │    │ │ Nashik · Mar 2019  │ │       └──────────────────┘
└──────────────────┘    │ │ Hindi answer chip  │ │
                        │ └───────────────────┘ │
                        │ ×3   ⚠ confirm first  │
                        └───────────────────────┘
```
Plus a red "STAND-IN, NOT PARAM 2" banner whenever the dev stand-in is active, and a "saved result" label when replaying saved examples.

## 8. Evaluation plan
- **Sets:** (a) 50 hand-drafted questions (Marathi/Hindi/English, ~17 each; owner reviews) with expected topic/crop; (b) cross-language pairs from the benchmark (EN question ↔ translation) once access is granted: query in Marathi/Hindi, success if the English twin's KCC answer record is in top-k; (c) held-out near-duplicate: remove 300 corpus records, query by a paraphrase-free copy, check the same-problem records (same crop + same QueryType + overlapping answer) are returned; (d) 40 out-of-scope questions for "not sure".
- **Right answer (rule):** result is right if a human judge (owner) marks it "same problem and answer would help" on a 3-point scale; for automatic sets, match by twin id or same (crop, answer-cluster). Report both clearly separated.
- **Measures per language:** recall@1/@3, MRR, "not sure" precision/recall, wrong-confident rate, API latency (p50/p95), failures listed verbatim. Word search vs meaning vs combined.
- Stand-in numbers are written to `reports/standin/` and labelled; the real report is generated only from `backend=param2` vectors.

## 9. Folder structure
```
.claude/settings.json  CLAUDE.md  PLAN.md  PHASES.md  NOTES.md  README.md
.env.example  .gitignore  requirements.txt  config.json
app/        __init__.py  param2.py  search.py  bm25.py  textutil.py  main.py  static/{index.html,app.js,style.css}  saved_examples.json
scripts/    clean_data.py  embed_corpus.py  probe_api.py  build_eval_sets.py  evaluate.py  check_submission.py  gen_readme_calls.py
data/       raw/ (ignored)  corpus.jsonl  vectors.npy  vectors_meta.json   (corpus/vectors committed only if licensed & size ≤ ~50 MB)
eval/       questions_draft.jsonl  questions_final.jsonl  oos_questions.jsonl
reports/    standin/  EVALUATION.md
logs/       model_calls.jsonl (ignored; summary into README)
tests/      test_bm25.py  test_textutil.py  test_adapter.py  test_search.py  test_clean.py
```

## 10. Hour-by-hour (written for solo; now two people: split per PHASES.md owners; real clock = IST)
Pre-6 pm 16 Dec (if allowed): skeleton, cleaning, BM25, UI, eval harness, stand-in, docs.
| Time | Work |
|---|---|
| 16 Dec 6:00–6:30 pm | Read emailed API docs; fill adapter TODO; first call |
| 6:30–7:30 | Phase 2 probe: speed, limits, vector size, max length, prefix test, error codes |
| 7:30–8:00 | 50-question quick check on ~2k records (Marathi/Hindi/English) |
| **~8:00 pm checkpoint** | KEEP if cross-language recall@3 is clearly above BM25 and Marathi is not broken. SWITCH (to C) if Marathi/Hindi fail or API rate makes ≥5k records impossible. Decide in 15 min |
| 8–10 pm | Embed full corpus (background), tune throughput/retries |
| 10 pm–1 am | Search + cut-off from eval data; UI wiring |
| 1–7 am | **Sleep** (embedding/eval jobs may run unattended) |
| 7–10 am | Evaluation run (real), saved examples captured |
| 10 am–1 pm | UI polish, deployment, README |
| 1–3 pm | Evaluation report, failures list |
| 3–5 pm | Final checks (rules table, secret scan, private-window test) |
| 5:00–5:30 pm | **Submit** (30 min buffer before 6 pm hard stop) |
Reserve: API calls needed for all eval runs must be finished by ~3 pm.

## 11. Risks and fallbacks
| Risk | Fallback |
|---|---|
| Building-before-start disallowed | Discard early work, rebuild per PHASES.md |
| API slow/limited | embed fewer records (≥2k), batch + resume, cache query vectors, lower dim if offered |
| API format differs from expectations | only `param2.py` changes |
| API down/ends before judging | saved results replay, labelled; query vectors cached for the example queries |
| Marathi poor | state it in the report; same-language boost; keep Hindi/English claims honest |
| Data download/licence trouble | benchmark set + smaller cleaned subset; credit properly |
| Hosting fails | local run instructions + screen recording |
| Stand-in leaks into submission | `SUBMISSION_MODE`, meta check, banner, `check_submission.py` |
| Unsafe advice | date + warning + confirm line; drop chemical-dose-only answers? (decide after reviewing data) |

## 12. README / evaluation outlines
README: what it is; who for; screenshots; **timing disclosure**; how to run; model-call table (3 call types: offline corpus embed, runtime query embed, eval query embeds; counts from log; "no other model"); architecture; data + licence + personal-data handling; limits and safety; cost; credits. EVALUATION.md: sets, rules for "right", per-language table, word vs meaning, cut-off choice and curve, failures, caveats (translated test text, noisy labels, small samples).

## 13. Doubt-section questions (post first, in this order)
1. We understand building may start 15 Dec 9 am (announced in a team group). Is this official? Please confirm in writing.
2. Will judges have API access after 6 pm on 17 Dec, or should we show saved results?
3. May we show saved Param 2 results (labelled), including precomputed query vectors?
4. May we collect/clean public data before the start (if 1 is "no")?
5. Are there call or rate limits, and a max text length/batch size?
6. Is a similarity threshold (for "not sure") allowed? Is a trained classifier on top?
7. Is it OK to use the HF mirror of the KCC data / the gated benchmark for evaluation?
8. May the repo include precomputed corpus vectors from Param 2?

## 14. After the briefing
Re-weight the five criteria (e.g. if "quality of results" dominates, spend more on eval; if "clearly explained" dominates, shift to README/screens). Re-check API limits vs corpus size; re-read rules on saved results and pre-start work; update the compliance table; re-run the 8 pm checkpoint with real numbers.
