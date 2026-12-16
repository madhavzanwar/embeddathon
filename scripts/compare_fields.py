"""Before embedding everything: which text should represent a record: "crop: question" (embed_text), the
question alone (embed_text_q), or "crop: question" + the answer (embed_text_qa, added 16 Dec: KCC questions are
mostly typed in English while answers are in the farmer's language)? Measured on a sample, decided by a fixed rule written down BEFORE seeing results.

Sample (seed 7): for every draft question (84), up to 15 corpus records that match it (crop + expected word),
plus random other records, 2,000 in total. Both fields are embedded (2 x 2,000 document texts); the 100 queries
(84 draft + 16 out-of-scope) are embedded once and reused for both.
Metrics per field: meaning hit@3 on the 84 draft questions (overall and per script), and the gap between the
median top-1 score of answered draft questions and of out-of-scope questions (bigger gap = easier "not sure").
Rule (fixed before the 16 Dec run): the field with the most hits@3 wins if it leads embed_text (the current
default) by >= 3 questions (about 4%); otherwise keep embed_text. Ties between challengers: fewer API tokens wins.
LIMIT: a 2,000-record sample is easier than the full 45,000 corpus; only the DIFFERENCE between fields is used.

Usage: python scripts/compare_fields.py            (Param 2 -> reports/field_choice.json + .md)
       python scripts/compare_fields.py --standin  (plumbing rehearsal -> reports/standin/)
"""
import argparse
import json
import random
import statistics
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder  # noqa: E402
from app.search import Searcher, load_corpus  # noqa: E402
from scripts.evalcore import script_of_query, weak_match  # noqa: E402

FIELDS = ("embed_text", "embed_text_q", "embed_text_qa")
MIN_LEAD = 3


def build_sample(corpus, questions, n=2000, per_q=15, seed=7):
    rng = random.Random(seed)
    keep = set()
    for q in questions:
        m = [i for i, r in enumerate(corpus) if weak_match(r, q)]
        rng.shuffle(m)
        keep.update(m[:per_q])
    rest = [i for i in range(len(corpus)) if i not in keep]
    rng.shuffle(rest)
    keep.update(rest[: max(0, n - len(keep))])
    return sorted(keep)


def decide(hits: dict) -> tuple[str, str]:
    base = hits["embed_text"]
    best = max((f for f in FIELDS if f != "embed_text"), key=lambda f: (hits.get(f, -1), -FIELDS.index(f)))
    lead = hits.get(best, -1) - base
    if lead >= MIN_LEAD:
        return best, f"`{best}` leads `embed_text` by {lead} hits (>= {MIN_LEAD})"
    return "embed_text", f"best challenger `{best}` leads by {lead:+d} hits, below {MIN_LEAD}: keep the default"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--standin", action="store_true")
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--batch", type=int, default=32)
    a = ap.parse_args(argv)
    emb = Embedder(backend="hash_standin" if a.standin else "param2")
    out = ROOT / "reports" / ("standin" if emb.is_standin else "")
    out.mkdir(parents=True, exist_ok=True)
    jl = lambda p: [json.loads(l) for l in open(ROOT / "eval" / p, encoding="utf-8") if l.strip()]
    qs = jl("questions_draft.jsonl") + jl("questions_romanised_draft.jsonl")
    oos = jl("oos_questions.jsonl")
    corpus = load_corpus(ROOT / "data" / "corpus.jsonl")
    idx = build_sample(corpus, qs, a.n)
    sub = [corpus[i] for i in idx]

    qv = emb.embed([q["question"] for q in qs + oos], kind="query")          # one set of query vectors for both
    cfg = json.loads((ROOT / "config.json").read_text())
    cfg = {**cfg, "not_sure": {"min_top1_cosine": None}}
    res = {}
    for f in FIELDS:
        vecs = []
        for i in range(0, len(sub), a.batch):
            vecs.append(emb.embed([r[f] for r in sub[i:i + a.batch]], kind="document"))
        V = np.concatenate(vecs).astype(np.float32)
        V /= np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)
        S = Searcher(sub, V, {"backend": emb.backend}, emb, cfg)
        per, top_in, top_oos, hits = {}, [], [], 0
        for q, v in zip(qs, qv[: len(qs)]):
            m = S.meaning_search(q["question"], q["lang"], qvec=v)
            ok = any(weak_match(r, q) for r in m["results"][:3])
            hits += ok
            k = f"{q['lang']}/{script_of_query(q)}"
            per.setdefault(k, [0, 0]); per[k][0] += ok; per[k][1] += 1
            if ok:
                top_in.append(m["top1"])
        for q, v in zip(oos, qv[len(qs):]):
            top_oos.append(S.meaning_search(q["question"], q["lang"], qvec=v)["top1"])
        gap = (statistics.median(top_in) - statistics.median(top_oos)) if top_in and top_oos else None
        res[f] = {"hits_at_3": hits, "n_questions": len(qs), "per_script": per,
                  "median_top1_answered": round(statistics.median(top_in), 4) if top_in else None,
                  "median_top1_oos": round(statistics.median(top_oos), 4) if top_oos else None,
                  "in_vs_oos_gap": round(gap, 4) if gap is not None else None}
    winner, why = decide({f: res[f]["hits_at_3"] for f in FIELDS})
    rep = {"backend": emb.backend, "standin": emb.is_standin, "sample_records": len(sub), "rule": f"lead >= {MIN_LEAD} hits",
           "winner": winner, "why": why, "fields": res}
    (out / "field_choice.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    md = [("# STAND-IN, NOT Param 2: plumbing check only\n" if emb.is_standin else "") + "# Which text represents a record?",
          "", f"Sample: {len(sub)} records (seed 7), 84 draft + 16 out-of-scope questions. Rule fixed in advance: {rep['rule']}.", "",
          "| Field | hits@3 (of 84) | median top-1 answered | median top-1 out-of-scope | gap |", "|---|---|---|---|---|"]
    for f in FIELDS:
        r = res[f]
        md.append(f"| `{f}` | {r['hits_at_3']} | {r['median_top1_answered']} | {r['median_top1_oos']} | {r['in_vs_oos_gap']} |")
    md += ["", f"**Decision: `{winner}`** ({why}).", "", "Per language/script (hits / questions):", ""]
    for k in sorted(res["embed_text"]["per_script"]):
        md.append(f"- {k}: " + ", ".join(f"`{f}` {res[f]['per_script'][k][0]}/{res[f]['per_script'][k][1]}" for f in FIELDS))
    (out / "field_choice.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
