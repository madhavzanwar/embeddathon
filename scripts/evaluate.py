"""Evaluation harness. Writes a report + a manual-review CSV for the owner.

  python scripts/evaluate.py --vectors-dir data            # real Param 2 vectors -> reports/EVALUATION_DRAFT.md
  python scripts/evaluate.py --vectors-dir data/standin    # stand-in -> reports/standin/ (plumbing check only)

Automatic "weak match" (a proxy, NOT a human judgement): a result counts if its crop contains
`expect_crop` AND its question+answer contains any of `expect_terms`. The CSV lets the owner
add the real judgement (2 = same problem, answer helps; 1 = related; 0 = wrong).
Held-out check: query = a held-out farmer question; success if a top-3 result has the same crop
and answer-word overlap (Jaccard) >= 0.25 with the held-out answer. Also a proxy.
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

ap = argparse.ArgumentParser()
ap.add_argument("--vectors-dir", default=str(ROOT / "data"))
ap.add_argument("--questions", default=str(ROOT / "eval" / "questions_draft.jsonl"))
ap.add_argument("--oos", default=str(ROOT / "eval" / "oos_questions.jsonl"))
ap.add_argument("--heldout", default=str(ROOT / "data" / "heldout.jsonl"))
ap.add_argument("--heldout-n", type=int, default=300)
ap.add_argument("--max-wrong-rate", type=float, default=0.10)
a = ap.parse_args()


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


vecs, meta = load_vectors(Path(a.vectors_dir))
emb = Embedder(backend=meta["backend"])
S = Searcher(load_corpus(ROOT / "data" / "corpus.jsonl"), vecs, meta, emb)
standin = emb.is_standin
outdir = ROOT / "reports" / ("standin" if standin else "")
outdir.mkdir(parents=True, exist_ok=True)


def weak(r, q):
    text = (r["question"] + " " + r["answer"]).lower()
    return q["expect_crop"] in (r["crop"] or "").lower() and any(t.lower() in text for t in q["expect_terms"])


def hits(res, q):
    ok = [weak(r, q) for r in res]
    return (ok[:1] == [True], any(ok[:3]))


def pct(x, n):
    return "n/a" if n == 0 else f"{100 * x / n:.0f}%"


lat, fails = [], []
agg = defaultdict(lambda: defaultdict(int))
top1_in, rows = [], []
for q in jl(a.questions):
    L = q["lang"]
    words = S.word_search(q["question"], L, 3)
    t0 = time.perf_counter()
    try:
        m = S.meaning_search(q["question"], L)
    except EmbedError as e:
        fails.append((q["id"], "API error: " + type(e).__name__))
        continue
    lat.append((time.perf_counter() - t0) * 1000)
    top1_in.append((L, m["top1"]))
    for name, res in (("words", words), ("meaning", m["results"])):
        h1, h3 = hits(res, q)
        g = agg[(L, name)]
        g["n"] += 1; g["h1"] += h1; g["h3"] += h3
        if not h3:
            fails.append((q["id"], f"{name} no weak match in top3: {q['question']}"))
        for rank, r in enumerate(res, 1):
            rows.append([q["id"], L, q["question"], name, rank, r["score"], r["question"], r["answer"][:200], r["answer_lang"], "", ""])

oos_scores = []
for q in jl(a.oos):
    try:
        oos_scores.append((q["lang"], S.meaning_search(q["question"], q["lang"])["top1"]))
    except EmbedError:
        pass

held = jl(a.heldout)[: a.heldout_n]
hd = defaultdict(lambda: defaultdict(int))
for h in held:
    L = h["answer_lang"]
    words = S.word_search(h["question"], L, 3)
    try:
        res = S.meaning_search(h["question"], L)["results"]
    except EmbedError:
        break
    ha = set(tokens(h["answer"]))
    for name, rr in (("words", words), ("meaning", res)):
        ok = False
        for r in rr:
            ra = set(tokens(r["answer"]))
            if r["crop"] == h["crop"] and ha and len(ha & ra) / len(ha | ra) >= 0.25:
                ok = True
        g = hd[(L, name)]
        g["n"] += 1; g["h3"] += ok

thr = choose_threshold([s for _, s in top1_in], [s for _, s in oos_scores], a.max_wrong_rate) if oos_scores and top1_in else None
P = lambda x: f"{np.percentile(x, 50):.0f} / {np.percentile(x, 95):.0f}" if x else "n/a"
md = []
if standin:
    md += ["# STAND-IN RESULTS: NOT Param 2", "", "> Plumbing check with word hashing (not an AI model). **These numbers say nothing about Param 2 and must never be quoted as results.**", ""]
else:
    md += ["# Evaluation (DRAFT, generated; owner must review the manual CSV)", ""]
md += [f"Backend: `{meta['backend']}` | model: {meta['model']} | dim {meta['dim']} | records {meta['count']} | vectors created {meta['created']}", "",
       "## 1. Draft questions: weak automatic match (proxy, not a human judgement)", "",
       "| Language | N | Words hit@1 | Words hit@3 | Meaning hit@1 | Meaning hit@3 |", "|---|---|---|---|---|---|"]
for L in ("mr", "hi", "en"):
    w, m_ = agg[(L, "words")], agg[(L, "meaning")]
    md.append(f"| {L} | {m_['n']} | {pct(w['h1'], w['n'])} | {pct(w['h3'], w['n'])} | {pct(m_['h1'], m_['n'])} | {pct(m_['h3'], m_['n'])} |")
md += ["", "## 2. Held-out near-duplicate check (proxy: same crop + answer overlap)", "", "| Answer language | N | Words hit@3 | Meaning hit@3 |", "|---|---|---|---|"]
for L in ("mr", "hi", "en"):
    w, m_ = hd[(L, "words")], hd[(L, "meaning")]
    md.append(f"| {L} | {m_['n']} | {pct(w['h3'], w['n'])} | {pct(m_['h3'], m_['n'])} |")
md += ["", f"## 3. Query latency, meaning search incl. embedding call (ms, p50 / p95): {P(lat)}", "",
       "## 4. \"Not sure\" cut-off (suggestion from this data; config.json is NOT changed automatically)", ""]
if thr:
    md += [f"- In-scope top-1 cosine: median {np.median([s for _, s in top1_in]):.3f}; out-of-scope: median {np.median([s for _, s in oos_scores]):.3f}",
           f"- Suggested `min_top1_cosine` = {thr['min_top1_cosine']:.4f} (answers {100 * thr['answered_rate']:.0f}% of in-scope, lets through {100 * thr['wrong_confident_rate']:.0f}% of out-of-scope; wrong-rate cap {a.max_wrong_rate:.0%})",
           f"- Sample sizes: {len(top1_in)} in-scope, {len(oos_scores)} out-of-scope (small: treat as indicative)."]
else:
    md.append("- not enough data")
md += ["", "## 5. Failures (verbatim)", ""] + [f"- {i}: {m}" for i, m in fails] + [
       "", "## 6. Caveats", "- Weak matches use crop + keyword rules, which can be wrong both ways.",
       "- Draft questions were written by the developer, not collected from farmers; owner review pending.",
       "- Corpus questions are Latin-script; Marathi/Hindi queries in Devanagari test cross-script matching.",
       "- Small samples; no confidence intervals."]
name = "EVAL_STANDIN.md" if standin else "EVALUATION_DRAFT.md"
(outdir / name).write_text("\n".join(md), encoding="utf-8")
with (outdir / "manual_review.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["qid", "lang", "question", "method", "rank", "score", "result_question", "result_answer_200", "answer_lang", "judge_0_1_2", "note"])
    w.writerows(rows)
print("wrote", outdir / name, "and manual_review.csv;", len(fails), "failure lines")
