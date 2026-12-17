"""Fresh test set (17 Dec): questions NOT used for any earlier choice, written and committed BEFORE their first run.

eval/questions_fresh.jsonl  36 farming questions (10 mr, 10 hi, 10 en in their own script; 3 mr + 3 hi romanised),
                            crop/problem pairs that are not in the 84 tuning questions.
eval/oos_fresh.jsonl         8 off-topic questions (recharge, bus, exam result, gold price, recipe, phone, film, licence).
Both were written by the team with an AI coding assistant, like the 84 tuning questions: same authors, so not
farmer-written. Their answerability was checked (>= 3 corpus records pass the automatic rule) before any search.

Plan fixed before the run (nothing in the app or config.json is changed because of this run, whatever the result):
  1. Primary: hit@3 of the app as shipped on 17 Dec ("Best matches": "crop: question" wording + rank fusion).
  2. Comparison on the same questions: the 16 Dec app (question as typed, no rank fusion) and word search alone.
  3. Off-topic: how many fresh off-topic questions score below the current "weak" cut-off (get "not sure"),
     and how many fresh farming questions wrongly do.
  4. Report every number, including bad ones, in reports/fresh_eval.md, and quote it in EVALUATION.md.
"Hit" uses the same automatic rule as evaluate.py (crop label + expected word): a proxy, not a human judgement.
Calls: about 80 short query texts through app/param2.py (logged). Usage: python scripts/eval_fresh.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import CONFIG, Embedder  # noqa: E402
from app.search import Searcher, load_index, query_text  # noqa: E402
from scripts.evalcore import SCRIPTS, script_of_query, weak_match  # noqa: E402


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    corpus, vecs, meta = load_index(ROOT / "data", ROOT / "data" / "corpus.jsonl")
    if meta["backend"] != "param2":
        sys.exit("refusing: vectors are not Param 2")
    qs = jl(ROOT / "eval" / "questions_fresh.jsonl")
    oos = jl(ROOT / "eval" / "oos_fresh.jsonl")
    old_cfg = {**CONFIG, "query_crop_prefix": False, "rank_fusion": {"enabled": False}}
    new_cfg = {**CONFIG, "query_crop_prefix": True, "rank_fusion": {**CONFIG.get("rank_fusion", {}), "enabled": True}}
    S_old, S_new = (Searcher(corpus, vecs, meta, None, c) for c in (old_cfg, new_cfg))
    emb = Embedder(backend="param2")

    def embed(texts):
        uniq = list(dict.fromkeys(texts))
        out = {}
        for i in range(0, len(uniq), 16):
            b = uniq[i:i + 16]
            out.update(zip(b, emb.embed(b, kind="query")))
        return out

    all_q = qs + oos
    V = embed([q["question"] for q in all_q] + [query_text(q["question"], new_cfg) for q in all_q])
    weak = CONFIG["not_sure"]["weak_min_top1_cosine"]

    rows, per = [], {}
    for q in qs:
        sc = script_of_query(q)
        r_old = S_old.meaning_search(q["question"], q["lang"], qvec=V[q["question"]])
        r_new = S_new.meaning_search(q["question"], q["lang"], qvec=V[query_text(q["question"], new_cfg)])
        words = S_new.word_search(q["question"], q["lang"], 3)
        hit = lambda res: any(weak_match(r, q) for r in res[:3])
        row = {"id": q["id"], "lang": q["lang"], "script": sc, "question": q["question"],
               "shipped": hit(r_new["results"]), "old": hit(r_old["results"]), "words": hit(words),
               "top1_shipped": round(r_new["top1"], 4), "below_weak": r_new["top1"] < weak,
               "shipped_top": r_new["results"][0]["question"] if r_new["results"] else ""}
        rows.append(row)
        g = per.setdefault((q["lang"], sc), {"n": 0, "shipped": 0, "old": 0, "words": 0})
        g["n"] += 1
        for k in ("shipped", "old", "words"):
            g[k] += row[k]
    oos_rows = []
    for o in oos:
        r = S_new.meaning_search(o["question"], o["lang"], qvec=V[query_text(o["question"], new_cfg)])
        oos_rows.append({"id": o["id"], "question": o["question"], "top1": round(r["top1"], 4), "not_sure": r["top1"] < weak})

    n = len(rows)
    tot = {k: sum(r[k] for r in rows) for k in ("shipped", "old", "words")}
    md = ["# Fresh test set (17 Dec): results of the first and only run", "",
          "Plan, rule and limits: header of `scripts/eval_fresh.py` (committed before this run). Automatic \"right answer\" rule, "
          "as in `EVALUATION.md` section 2. Nothing in the app was changed because of these numbers.", "",
          "| Language | Written in | N | App as shipped (17 Dec) hit@3 | App of 16 Dec hit@3 | Word search hit@3 |",
          "|---|---|---|---|---|---|"]
    for L in ("mr", "hi", "en"):
        for sc in SCRIPTS:
            g = per.get((L, sc))
            if g:
                md.append(f"| {L} | {sc} | {g['n']} | {g['shipped']} | {g['old']} | {g['words']} |")
    md += [f"| **all** | | **{n}** | **{tot['shipped']} ({100 * tot['shipped'] / n:.0f}%)** | "
           f"{tot['old']} ({100 * tot['old'] / n:.0f}%) | {tot['words']} ({100 * tot['words'] / n:.0f}%) |", "",
           f"Farming questions below the weak cut-off ({weak}), i.e. wrongly sent to \"not sure\": "
           f"{sum(r['below_weak'] for r in rows)} of {n}.",
           f"Fresh off-topic questions below the cut-off (correctly \"not sure\"): {sum(o['not_sure'] for o in oos_rows)} of {len(oos_rows)}.", "",
           "## Every question (shipped app)", "", "| id | question | shipped hit | 16 Dec hit | words hit | top-1 score | first result's question |",
           "|---|---|---|---|---|---|---|"]
    yn = lambda b: "yes" if b else "no"
    for r in rows:
        md.append(f"| {r['id']} | {r['question']} | {yn(r['shipped'])} | {yn(r['old'])} | {yn(r['words'])} | {r['top1_shipped']} | "
                  f"{r['shipped_top'][:70].replace('|', '/')} |")
    md += ["", "## Off-topic", "", "| id | question | top-1 score | not sure? |", "|---|---|---|---|"]
    md += [f"| {o['id']} | {o['question']} | {o['top1']} | {yn(o['not_sure'])} |" for o in oos_rows]
    (ROOT / "reports" / "fresh_eval.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (ROOT / "reports" / "fresh_eval.json").write_text(json.dumps({"rows": rows, "oos": oos_rows, "totals": tot, "n": n},
                                                                   ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md[:16]))


if __name__ == "__main__":
    main()
