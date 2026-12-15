"""Evaluation harness (USP 1: per-script honesty report). Writes a report + a manual-review CSV.

  python scripts/evaluate.py --vectors-dir data            # real Param 2 vectors -> reports/EVALUATION_DRAFT.md
  python scripts/evaluate.py --vectors-dir data/standin    # stand-in -> reports/standin/ (plumbing check only)

Results are split by language AND by how the question is written:
  devanagari  (मराठी / हिन्दी script), romanised (Marathi/Hindi typed in Latin letters), english.

"Weak match" (automatic proxy, NOT a human judgement): a result counts if its crop contains
`expect_crop` AND its question+answer contains any of `expect_terms`.
"Answerable" = the corpus holds at least one record that meets the same rule. A question with
0 answerable records cannot be hit by any method, so it is reported separately instead of
silently lowering the scores.
Held-out check: query = a held-out KCC question (never in the corpus); success if a top-3 result
has the same crop and answer-word overlap (Jaccard) >= 0.25 with the held-out answer. Also a proxy.
The CSV is for the owner's real judgement (2 = same problem, answer helps; 1 = related; 0 = wrong).
"""
import argparse
import csv
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder, EmbedError  # noqa: E402
from app.search import Searcher, choose_threshold, load_corpus, load_vectors  # noqa: E402
from app.textutil import tokens  # noqa: E402

SCRIPTS = ("devanagari", "romanised", "english")

ap = argparse.ArgumentParser()
ap.add_argument("--vectors-dir", default=str(ROOT / "data"))
ap.add_argument("--questions", nargs="+", default=[str(ROOT / "eval" / "questions_draft.jsonl"),
                                                   str(ROOT / "eval" / "questions_romanised_draft.jsonl")])
ap.add_argument("--oos", default=str(ROOT / "eval" / "oos_questions.jsonl"))
ap.add_argument("--heldout", default=str(ROOT / "data" / "heldout.jsonl"))
ap.add_argument("--heldout-n", type=int, default=450)
ap.add_argument("--max-wrong-rate", type=float, default=0.10)
a = ap.parse_args()


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def script_of_query(q: dict) -> str:
    """Rule, not a model: Devanagari letters dominate -> devanagari; else English questions -> english; else romanised."""
    letters = [ch for ch in q["question"] if ch.isalpha()]
    if letters and sum(0x900 <= ord(ch) <= 0x97F for ch in letters) > len(letters) / 2:
        return "devanagari"
    return "english" if q["lang"] == "en" else "romanised"


def weak(r, q):
    text = (r["question"] + " " + r["answer"]).lower()
    return q["expect_crop"] in (r["crop"] or "").lower() and any(t.lower() in text for t in q["expect_terms"])


def pct(x, n):
    return "n/a" if n == 0 else f"{100 * x / n:.0f}%"


vecs, meta = load_vectors(Path(a.vectors_dir))
emb = Embedder(backend=meta["backend"])
corpus = load_corpus(ROOT / "data" / "corpus.jsonl")
S = Searcher(corpus, vecs, meta, emb)
standin = emb.is_standin
outdir = ROOT / "reports" / ("standin" if standin else "")
outdir.mkdir(parents=True, exist_ok=True)

questions = [q for p in a.questions for q in jl(p)]
lat, fails, rows, top1_in = [], [], [], []
cell = defaultdict(lambda: defaultdict(int))          # (lang, script) -> counters
for q in questions:
    L, sc = q["lang"], script_of_query(q)
    g = cell[(L, sc)]
    g["n"] += 1
    answerable = sum(1 for r in corpus if weak(r, q))
    if answerable == 0:
        g["unanswerable"] += 1
        fails.append((q["id"], sc, f"NO matching record in corpus (unanswerable by any method): {q['question']}"))
        continue
    g["answerable"] += 1
    words = S.word_search(q["question"], L, 3)
    t0 = time.perf_counter()
    try:
        m = S.meaning_search(q["question"], L)
    except EmbedError as e:
        fails.append((q["id"], sc, "API error: " + type(e).__name__))
        continue
    lat.append((time.perf_counter() - t0) * 1000)
    top1_in.append(m["top1"])
    hits = {}
    for name, res in (("words", words), ("meaning", m["results"])):
        ok = [weak(r, q) for r in res]
        hits[name] = any(ok[:3])
        g[name + "_h1"] += ok[:1] == [True]
        g[name + "_h3"] += hits[name]
        for rank, r in enumerate(res, 1):
            rows.append([q["id"], L, sc, q["question"], name, rank, r["score"], r["question"], r["answer"][:200], r["answer_lang"], "", ""])
    g["meaning_only"] += hits["meaning"] and not hits["words"]
    g["words_only"] += hits["words"] and not hits["meaning"]
    for name in ("words", "meaning"):
        if not hits[name]:
            fails.append((q["id"], sc, f"{name}: no weak match in top 3 ({answerable} answerable records): {q['question']}"))

oos_scores = []
for q in jl(a.oos):
    try:
        oos_scores.append(S.meaning_search(q["question"], q["lang"])["top1"])
    except EmbedError:
        pass

hd = defaultdict(lambda: defaultdict(int))
for h in jl(a.heldout)[: a.heldout_n]:
    L = h["answer_lang"]
    words = S.word_search(h["question"], L, 3)
    try:
        res = S.meaning_search(h["question"], L)["results"]
    except EmbedError:
        break
    ha = set(tokens(h["answer"]))
    for name, rr in (("words", words), ("meaning", res)):
        ok = any(r["crop"] == h["crop"] and ha and len(ha & set(tokens(r["answer"]))) / len(ha | set(tokens(r["answer"]))) >= 0.25 for r in rr)
        hd[(L, name)]["n"] += 1
        hd[(L, name)]["h3"] += ok

thr = choose_threshold(top1_in, oos_scores, a.max_wrong_rate) if oos_scores and top1_in else None
P = lambda x: f"{np.percentile(x, 50):.0f} / {np.percentile(x, 95):.0f}" if x else "n/a"
md = []
if standin:
    md += ["# STAND-IN RESULTS: NOT Param 2", "",
           "> Plumbing check with word hashing (not an AI model). **The meaning-search numbers say nothing about Param 2 and must never be quoted.** Word-search (BM25) numbers are real: BM25 is not a model.", ""]
else:
    md += ["# Evaluation (DRAFT, generated; owner must review the manual CSV)", ""]
md += [f"Backend: `{meta['backend']}` | model: {meta['model']} | dim {meta['dim']} | records {meta['count']} | vectors created {meta['created']}", "",
       "## 1. Test questions by language and script (weak automatic match; proxy, not a human judgement)", "",
       "| Language | Written in | N | Answerable | Words hit@1 | Words hit@3 | Meaning hit@1 | Meaning hit@3 | Only meaning found it | Only words found it |",
       "|---|---|---|---|---|---|---|---|---|---|"]
for L in ("mr", "hi", "en"):
    for sc in SCRIPTS:
        g = cell.get((L, sc))
        if not g:
            continue
        n = g["answerable"]
        md.append(f"| {L} | {sc} | {g['n']} | {n} | {pct(g['words_h1'], n)} | {pct(g['words_h3'], n)} | {pct(g['meaning_h1'], n)} | {pct(g['meaning_h3'], n)} | {g['meaning_only']} | {g['words_only']} |")
md += ["", "Hit rates are over *answerable* questions only. Unanswerable questions are listed under Failures.", "",
       "## 2. Held-out KCC questions (never in the corpus; Latin script as typed by call-centre staff)", "",
       "| Answer language | N | Words hit@3 | Meaning hit@3 |", "|---|---|---|---|"]
for L in ("mr", "hi", "en"):
    w, m_ = hd[(L, "words")], hd[(L, "meaning")]
    md.append(f"| {L} | {m_['n']} | {pct(w['h3'], w['n'])} | {pct(m_['h3'], m_['n'])} |")
md += ["", f"## 3. Query latency, meaning search incl. embedding call (ms, p50 / p95): {P(lat)}", "",
       "## 4. \"Not sure\" cut-off (suggestion from this data; config.json is NOT changed automatically)", ""]
if thr:
    md += [f"- In-scope top-1 cosine: median {np.median(top1_in):.3f}; out-of-scope: median {np.median(oos_scores):.3f}",
           f"- Suggested `min_top1_cosine` = {thr['min_top1_cosine']:.4f} (answers {100 * thr['answered_rate']:.0f}% of in-scope, lets through {100 * thr['wrong_confident_rate']:.0f}% of out-of-scope; cap {a.max_wrong_rate:.0%})",
           f"- Sample sizes: {len(top1_in)} in-scope, {len(oos_scores)} out-of-scope (small: indicative only)."]
else:
    md.append("- not enough data")
md += ["", "## 5. Failures (verbatim, grouped by script)", ""]
for sc in SCRIPTS:
    items = [f"- {i}: {m}" for i, s, m in fails if s == sc]
    if items:
        md += [f"**{sc}**", ""] + items + [""]
md += ["## 6. Caveats",
       "- Weak matches use crop + keyword rules; they can be wrong both ways. The manual CSV is the real judgement.",
       "- Test questions were drafted by the developer, not collected from farmers; owner review pending.",
       "- Corpus questions are Latin-script (typed by call-centre staff); Devanagari queries test cross-script matching.",
       "- Small samples per cell (about 16-17); no confidence intervals. Treat differences under ~3 questions as noise."]
name = "EVAL_STANDIN.md" if standin else "EVALUATION_DRAFT.md"
(outdir / name).write_text("\n".join(md), encoding="utf-8")
with (outdir / "manual_review.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["qid", "lang", "script", "question", "method", "rank", "score", "result_question", "result_answer_200", "answer_lang", "judge_0_1_2", "note"])
    w.writerows(rows)
print("wrote", outdir / name, "and manual_review.csv;", len(fails), "failure lines")
