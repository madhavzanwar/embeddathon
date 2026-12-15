"""Choose the "not sure" tiers from REAL Param 2 scores and write them into config.json.

Labels (rule-based, see scripts/evalcore.py): draft questions = crop + expected word in shown top 3;
held-out records = same crop + >= 25% answer-word overlap in shown top 3; out-of-scope = always wrong.
  sure  tier: wrong share above the cut-off <= --max-wrong-sure (default 10%)
  weak  tier: wrong share inside the band  <= --max-wrong-weak (default 50%), band >= 5 queries
Refuses the stand-in. --standin-dry-run runs the whole thing on stand-in vectors, prints, writes NOTHING.
Usage: python scripts/calibrate.py [--max-wrong-sure 0.10] [--max-wrong-weak 0.5] [--heldout-n 450]"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder  # noqa: E402
from app.search import Searcher, choose_tiers, load_corpus, load_vectors  # noqa: E402
from app.textutil import tokens  # noqa: E402
from scripts.evalcore import calibration_rows  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--max-wrong-sure", type=float, default=0.10)
ap.add_argument("--max-wrong-weak", type=float, default=0.50)
ap.add_argument("--heldout-n", type=int, default=450)
ap.add_argument("--standin-dry-run", action="store_true")
ap.add_argument("--vectors-dir", default=None)
a = ap.parse_args()

vdir = Path(a.vectors_dir) if a.vectors_dir else ROOT / ("data/standin" if a.standin_dry_run else "data")
vecs, meta = load_vectors(vdir)
if meta["backend"] != "param2" and not a.standin_dry_run:
    sys.exit("refusing: vectors are not Param 2")
cfg = json.loads((ROOT / "config.json").read_text())
cfg_off = {**cfg, "not_sure": {"min_top1_cosine": None}}          # measure raw scores, no cut-off applied
S = Searcher(load_corpus(ROOT / "data" / "corpus.jsonl"), vecs, meta, Embedder(backend=meta["backend"]), cfg_off)
jl = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
qs = jl(ROOT / "eval" / "questions_draft.jsonl") + jl(ROOT / "eval" / "questions_romanised_draft.jsonl")
rows = calibration_rows(qs, jl(ROOT / "eval" / "oos_questions.jsonl"), jl(ROOT / "data" / "heldout.jsonl")[: a.heldout_n],
                        S.meaning_search, tokens)
r = choose_tiers([(t, ok) for t, ok, _ in rows], a.max_wrong_sure, a.max_wrong_weak)
src = {k: sum(1 for *_, s in rows if s == k) for k in ("draft", "oos", "heldout")}
if a.standin_dry_run:
    print("STAND-IN DRY RUN: NOT Param 2. Nothing written.", r, src)
    sys.exit(0)
cfg["not_sure"] = {"min_top1_cosine": r["min_top1_cosine"], "weak_min_top1_cosine": r["weak_min_top1_cosine"],
                   "min_margin_top1_top3": None, "calibrated_on": f"{src} queries, Param 2 vectors ({meta.get('model')})",
                   "max_wrong_sure": a.max_wrong_sure, "max_wrong_weak": a.max_wrong_weak, **{k: v for k, v in r.items() if k not in ("min_top1_cosine", "weak_min_top1_cosine")}}
(ROOT / "config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False))
print(cfg["not_sure"])
