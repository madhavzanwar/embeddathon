"""Choose the "not sure" cut-off from real Param 2 scores and write it into config.json.
Refuses the stand-in. Usage: python scripts/calibrate.py [--max-wrong-rate 0.10]"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder  # noqa: E402
from app.search import Searcher, choose_threshold, load_corpus, load_vectors  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--max-wrong-rate", type=float, default=0.10)
a = ap.parse_args()
vecs, meta = load_vectors(ROOT / "data")
if meta["backend"] != "param2":
    sys.exit("refusing: vectors are not Param 2")
S = Searcher(load_corpus(ROOT / "data" / "corpus.jsonl"), vecs, meta, Embedder(backend="param2"))
jl = lambda p: [json.loads(l) for l in open(ROOT / "eval" / p, encoding="utf-8") if l.strip()]
ins = [S.meaning_search(q["question"], q["lang"])["top1"] for q in jl("questions_draft.jsonl")]
oos = [S.meaning_search(q["question"], q["lang"])["top1"] for q in jl("oos_questions.jsonl")]
r = choose_threshold(ins, oos, a.max_wrong_rate)
cfg = json.loads((ROOT / "config.json").read_text())
cfg["not_sure"] = {"min_top1_cosine": round(r["min_top1_cosine"], 4), "min_margin_top1_top3": None,
                   "calibrated_on": f"{len(ins)} in-scope + {len(oos)} out-of-scope draft questions, Param 2 vectors",
                   "answered_rate": r["answered_rate"], "wrong_confident_rate": r["wrong_confident_rate"]}
(ROOT / "config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False))
print(cfg["not_sure"])
