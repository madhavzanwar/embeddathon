# IDEAS.md — critique, USP options and decisions (15 Dec)

> **Working document from planning and building (15–17 Dec 2026), kept as an honest record; parts are out of date.** Current state of the product: `README.md`; results: `EVALUATION.md`.

Labels: [F] fact (checked), [A] assumption, [O] opinion.

## Q1. Is ~8k KCC questions enough to win? Better dataset?
- [F] No better *open, real, farmer-asked, multilingual-answer* dataset exists that I found; the gated benchmark is derived from the same KCC data (500 questions × 11 languages, machine-translated [A]) and is best used for **evaluation**, not as the corpus.
- [A] Accuracy cannot be known before Param 2 runs. Stand-in numbers say nothing (it scores 0% across scripts by design).
- [O] Winning depends less on raw hit-rate than on: honest per-language/per-script numbers, safe behaviour ("not sure"), and a clear USP. Size lever: we use 8k of ~1M rows; if API throughput allows, embed 30–50k (more coverage = fewer "not sure"). Decide in Phase 2 from measured speed.

## Q2. Does "works across languages" hold?
- [F] Corpus questions are Latin script only; answers en/hi/mr. A Devanagari query must match Latin-typed questions: pure cross-script test.
- [A] Param 2 supports this (it claims 22 Indian languages); **unverified until the API runs**.
- New finding: real farmers also type Marathi/Hindi in Latin letters ("kapus var bondali"). The corpus itself contains such rows. Added `eval/questions_romanised_draft.jsonl` (16) so the report covers Devanagari, romanised and English separately.

## Q4. Words-only tab: does it work, is it fair?
- [F] Verified with a browser test: tabs switch, counts and the "found by meaning, missed by words" line render in mr/hi/en.
- [F] It was **unfair**: question-only index scored 0% for Marathi/Hindi. Fixed: Devanagari queries search an index that includes answers. Fair baseline now ~41% hit@3 mr/hi, 100% en on the draft set (weak-match proxy; BM25 numbers are real, not stand-in).

## Q3. "Not sure" gap: train / add data?
- [F] Rule: no classifier on top of Param 2 unless organisers allow (Doubt Q6). So: **no training**.
- Options without training: (a) more records → better coverage; (b) calibrated cosine + margin cut-off; (c) a middle tier "weak match" shown greyed with the helpline; (d) metadata filter chips (crop/state) so the farmer narrows instead of failing; (e) report the answered-vs-wrong-confident curve honestly.

## Q6. Fixing noisy/old data (rule-based, no model)
1. Already done: templates, weather, prices, IDs/PII, encoding damage, romanised-Hindi answers, dedupe.
2. **Recency + freshness badge:** rank bonus for newer records; show date prominently.
3. **Consensus (uses Param 2 grouping, allowed):** cluster near-duplicate questions; show "N similar calls; most common advice" so one bad old answer is outvoted. Needs real vectors.
4. **Dose/chemical safety flag (fixed word list, not AI):** flag answers containing doses and chemicals; add a banned/restricted-pesticide list **only after verifying it against the official CIB&RC list**; I will not guess it.
5. Quality score per record (has a dose + unit, length, specificity) as a small rank bonus.

## Q7. USP options (opinion; ranked)
1. **Cross-script honesty report (core USP):** the first public per-script test (Devanagari / romanised / English) of Param 2 on real farmer questions, including failures. Cheap, unique, matches "quality of results" and "clearly explained".
2. **Consensus answers with counts + dates** (item 3 above): turns a noisy log into "what most advisors said".
3. **Officer theme board (second screen, 2 people can do it):** group recent calls by district/month into themes ("Nashik: onion blight, 120 calls this month") using Param 2 clustering. Real India value for KVKs, differs from the many farmer-search clones.
4. Metadata filter chips (crop/state/season) and "why this matched" (shared words vs meaning).
- Avoid: browser text-to-speech/voice (counts as another AI model), translation of any kind.
- [O] Build 1 + 2 first; 3 only if Phase 2 numbers are good and time remains.

## Q8. Getting Param 2 early, free
- [F] Per the brief: access is emailed only to registered teams at the start (16 Dec 6 pm originally; the organisers' glitch delays it). Registration closes 16 Dec 5 pm on techfest.org: **make sure both teammates are registered**.
- [F] Hugging Face checked 15 Dec: BharatGen publishes **Param2-17B-A2.4B-Thinking (a text-generating LLM)** and others, but **no Param 2 Embedding model is public**. The LLM is not allowed in the product and must not be used as a stand-in.
- Web search found nothing about an embedding endpoint or this event. Ask the organisers (Doubt section / support email) for the ETA of keys and any sandbox; nothing else is possible before.

## Open items needing the owner
- New official deadline (config.json `api_end_iso` still 17 Dec 6 pm IST).
- Teammate's name (for README credits) and git identity plan.
- Which USP set to build (recommend 1+2, then 3).
