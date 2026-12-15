"""Save real Param 2 search results as labelled examples (for the demo after API access ends).
Refuses the stand-in. Writes app/saved_examples.json. Usage: python scripts/capture_examples.py"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder  # noqa: E402
from app.search import Searcher, load_corpus, load_vectors  # noqa: E402

vecs, meta = load_vectors(ROOT / "data")
if meta["backend"] != "param2":
    sys.exit("refusing: vectors are not Param 2")
emb = Embedder(backend="param2")
S = Searcher(load_corpus(ROOT / "data" / "corpus.jsonl"), vecs, meta, emb)
qs = [json.loads(l) for l in open(ROOT / "eval" / "questions_draft.jsonl", encoding="utf-8")]
pick = [q for q in qs if q["id"] in ("q01", "q03", "q18", "q19", "q35", "q36")]
oos = [json.loads(l) for l in open(ROOT / "eval" / "oos_questions.jsonl", encoding="utf-8")][:2]
items = [(q["question"], q["lang"]) for q in pick] + [(q["question"], q["lang"]) for q in oos]
ex = []
for text, lang in items:
    r = S.search(text, lang)
    if r.get("degraded"):
        sys.exit("API problem while capturing: " + str(r.get("notice")))
    ex.append({"query": text, "lang": lang, "backend": "param2", "saved_on": datetime.now(timezone.utc).isoformat(timespec="seconds"), "response": r})
(ROOT / "app" / "saved_examples.json").write_text(json.dumps({"note": "Saved real Param 2 results, each labelled with date.", "examples": ex}, ensure_ascii=False, indent=1), encoding="utf-8")
print("saved", len(ex), "examples")
