"""Prepare questions for after the API ends: embed a fixed list of likely questions with Param 2 (kind="query",
every call logged like any other) and save the vectors next to the corpus vectors. See app/query_cache.py.

Sources, in this order (duplicates after app.query_cache.key are dropped):
  prepared  data/prepared_questions.jsonl        hand-written likely farmer questions (mr / hi / en, some romanised)
  eval      eval/questions_draft.jsonl, eval/questions_romanised_draft.jsonl, eval/questions_multilingual_draft.jsonl
  generated data/prepared_generated.jsonl           crop x problem templates (scripts/make_prepared.py)
  oos       eval/oos_questions.jsonl, eval/oos_multilingual_draft.jsonl  off-topic questions (they must still get "not sure"; never suggested)
  eval_old  eval/questions_romanised_draft_v1.jsonl  romanised test questions as worded before 17 Dec: the
            manual-review CSV was made from them, so scripts/calibrate_human.py needs their vectors; never suggested
  heldout   data/heldout.jsonl, data/heldout_multilingual.jsonl  real KCC questions kept out of the corpus (when present)

Usage:
  python scripts/cache_queries.py                         # Param 2 -> data/query_cache_*
  python scripts/cache_queries.py --standin --vec-dir data/standin    # plumbing check only (stand-in)
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder, EmbedError  # noqa: E402
from app.query_cache import META, QUESTIONS, VECTORS, key  # noqa: E402
from app.search import query_text, query_wording  # noqa: E402

SOURCES = [("prepared", "data/prepared_questions.jsonl"), ("eval", "eval/questions_draft.jsonl"),
           ("generated", "data/prepared_generated.jsonl"),
           ("eval", "eval/questions_romanised_draft.jsonl"),
           ("eval", "eval/questions_multilingual_draft.jsonl"),
           ("oos", "eval/oos_questions.jsonl"),
           ("oos", "eval/oos_multilingual_draft.jsonl"),
           ("eval_old", "eval/questions_romanised_draft_v1.jsonl"),
           ("heldout", "data/heldout.jsonl"),
           ("heldout", "data/heldout_multilingual.jsonl")]


def collect(root: Path = ROOT) -> list[dict]:
    rows, seen = [], set()
    for source, rel in SOURCES:
        p = root / rel
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            q = r["question"]
            k = key(q)
            if not k or k in seen:
                continue
            seen.add(k)
            rows.append({"key": k, "question": q, "embedded": query_text(q),
                         "lang": r.get("lang") or r.get("answer_lang") or "en", "source": source})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--standin", action="store_true", help="stand-in backend (plumbing check, never shipped)")
    ap.add_argument("--vec-dir", default=None, help="folder of the corpus vectors (default data/, stand-in data/standin)")
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--tries", type=int, default=5, help="attempts per batch on API errors")
    ap.add_argument("--full", action="store_true", help="re-embed everything, ignoring saved vectors")
    a = ap.parse_args(argv)

    emb = Embedder(backend="hash_standin" if a.standin else "param2")      # refuses stand-in in SUBMISSION_MODE
    vec_dir = Path(a.vec_dir) if a.vec_dir else ROOT / "data" / ("standin" if a.standin else "")
    corpus_meta = json.loads((vec_dir / "vectors_meta.json").read_text(encoding="utf-8"))
    if corpus_meta["backend"] != emb.backend:
        print(f"REFUSING: corpus vectors in {vec_dir} are {corpus_meta['backend']}, not {emb.backend}", file=sys.stderr)
        return 2
    rows = collect()
    # Reuse saved vectors of questions whose text is unchanged (same backend and size); embed only the rest.
    have = {}
    if not a.full and (vec_dir / META).exists() and (vec_dir / QUESTIONS).exists():
        old_meta = json.loads((vec_dir / META).read_text(encoding="utf-8"))
        if old_meta.get("backend") == emb.backend and old_meta.get("dim") == corpus_meta["dim"]:
            old_rows = [json.loads(l) for l in (vec_dir / QUESTIONS).read_text(encoding="utf-8").splitlines() if l.strip()]
            old_v = np.load(vec_dir / VECTORS)
            if len(old_v) == len(old_rows):
                # key = the exact text that was sent to Param 2 (older files stored only the question as typed)
                have = {r.get("embedded", r["question"]): old_v[i].astype(np.float32) for i, r in enumerate(old_rows)}
    todo = list(dict.fromkeys(r["embedded"] for r in rows if r["embedded"] not in have))
    print(f"{len(rows)} questions: {len(rows) - len(todo)} reuse saved vectors, {len(todo)} to embed", flush=True)
    for i in range(0, len(todo), a.batch):
        batch = todo[i:i + a.batch]
        for t in range(a.tries):
            try:
                out = emb.embed(batch, kind="query")
                break
            except EmbedError:
                if t == a.tries - 1:
                    raise
                time.sleep(5 * (t + 1))
        have.update(zip(batch, out.astype(np.float32)))
        if (i // a.batch) % 20 == 0:
            print(f"  embedded {min(i + a.batch, len(todo))}/{len(todo)}", flush=True)
    v = np.stack([have[r["embedded"]] for r in rows]).astype(np.float32)
    if len(v) != len(rows) or not np.isfinite(v).all() or (np.linalg.norm(v, axis=1) == 0).any():
        print("REFUSING to save: wrong count, NaN/inf or all-zero vectors", file=sys.stderr)
        return 1
    if v.shape[1] != corpus_meta["dim"]:
        print(f"REFUSING: query vectors have {v.shape[1]} numbers, corpus vectors {corpus_meta['dim']}", file=sys.stderr)
        return 1
    np.save(vec_dir / VECTORS, v.astype(np.float16))
    (vec_dir / QUESTIONS).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    by = {}
    for r in rows:
        by[r["source"]] = by.get(r["source"], 0) + 1
    (vec_dir / META).write_text(json.dumps({
        "backend": emb.backend, "model": "STAND-IN word hashing (not AI)" if emb.is_standin else "Param 2 Embedding",
        "kind": "query", "dim": int(v.shape[1]), "count": len(rows), "by_source": by, "query_wording": query_wording(),
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1), encoding="utf-8")
    print(f"saved {len(rows)} prepared questions {by} to {vec_dir}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
