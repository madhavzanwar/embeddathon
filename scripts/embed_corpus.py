"""Embed corpus records ONCE and save vectors. Resumable; never loses more than one batch.

Usage:
  python scripts/embed_corpus.py [--backend param2|hash_standin] [--batch 32] [--field embed_text|embed_text_q|embed_text_qa]
                                 [--limit N] [--max-minutes M] [--out DIR] [--corpus FILE]
Real vectors go to data/ ; stand-in vectors go to data/standin/ (gitignored). All calls go through app/param2.py (logged).

--limit N      embed only the first N records (the corpus is in round-robin language order, so any first slice is
               balanced across mr/hi/en). The app then serves exactly those N records (app.search.load_index).
--max-minutes  stop cleanly after M minutes (progress kept); run the same command again to continue.
Progress lives in <out>/partial/ as numbered chunk files + state.json. A resume continues only if corpus slice,
field and backend are identical (fingerprint); otherwise it stops and says what differs.
"""
import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder  # noqa: E402
from app.search import corpus_fingerprint, load_corpus, save_vectors  # noqa: E402

FIELD_DESC = {"embed_text": "crop: question", "embed_text_q": "question only",
              "embed_text_qa": "crop: question + answer (first 600 chars)"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default=None)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--field", default="embed_text", choices=sorted(FIELD_DESC))
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--max-minutes", type=float, default=None)
    ap.add_argument("--save-every", type=int, default=5, help="batches per chunk file")
    ap.add_argument("--out", default=None)
    ap.add_argument("--corpus", default=str(ROOT / "data" / "corpus.jsonl"))
    ap.add_argument("--max-cost", type=float, default=None,
                    help="stop before the API's reported cost for this embedding (all runs, resumes included) passes this")
    a = ap.parse_args(argv)

    emb = Embedder(backend=a.backend)
    out = Path(a.out) if a.out else ROOT / "data" / ("standin" if emb.is_standin else "")
    all_rows = load_corpus(Path(a.corpus))
    rows = all_rows[: a.limit] if a.limit is not None else all_rows
    texts = [r[a.field] for r in rows]
    fp = corpus_fingerprint(rows, a.field)
    # Progress is a prefix of the corpus, so it stays valid when only --limit changes (e.g. a new time budget):
    # the state pins backend, field and the fingerprint of the WHOLE corpus, not the record count.
    fp_all = corpus_fingerprint(all_rows, a.field)
    want = {"backend": emb.backend, "field": a.field, "corpus_fingerprint_all": fp_all}

    part = out / "partial"
    part.mkdir(parents=True, exist_ok=True)
    st_p = part / "state.json"
    if st_p.exists():
        have = json.loads(st_p.read_text())
        diff = {k: (have.get(k), v) for k, v in want.items() if have.get(k) != v}
        if diff:
            print(f"REFUSING to resume: partial progress in {part} was made with different settings: {diff}. "
                  f"Delete that folder to start again.", file=sys.stderr)
            return 2
    else:
        st_p.write_text(json.dumps(want, indent=1))
    cost = float(json.loads(st_p.read_text()).get("cost_so_far", 0.0))     # paid in earlier runs of this embedding

    chunks = sorted(part.glob("chunk_*.npy"))
    arrays = [np.load(c) for c in chunks]
    done = min(sum(len(x) for x in arrays), len(texts))      # more saved than now needed: use the first part
    if done:
        print(f"resuming: {done}/{len(texts)} already embedded", flush=True)
    buf, t0, n_new = [], time.time(), 0

    def flush():
        nonlocal buf
        if buf:
            arr = np.concatenate(buf).astype(np.float32)
            np.save(part / f"chunk_{len(arrays):05d}.npy", arr)
            arrays.append(arr)
            buf = []
            st = json.loads(st_p.read_text())
            st_p.write_text(json.dumps({**st, "cost_so_far": round(cost, 6)}, indent=1))

    stopped = None
    try:
        i = done
        while i < len(texts):
            if a.max_minutes is not None and time.time() - t0 > a.max_minutes * 60:
                stopped = f"stopped after {a.max_minutes} min (time limit); run again to continue"
                break
            if a.max_cost is not None and cost >= a.max_cost:
                stopped = f"stopped at cost {cost:.2f} (cap {a.max_cost}); progress kept. Raise --max-cost to continue"
                break
            v = emb.embed(texts[i:i + a.batch], kind="document")
            cost += float(emb.last_info.get("cost") or 0.0)
            if v.shape[0] != len(texts[i:i + a.batch]):
                raise RuntimeError(f"API returned {v.shape[0]} vectors for {len(texts[i:i + a.batch])} texts")
            buf.append(v)
            i += len(v)
            n_new += len(v)
            if len(buf) >= a.save_every:
                flush()
                rate = n_new / max(time.time() - t0, 1e-6)
                print(f"{i}/{len(texts)}  {rate:.1f} texts/s  ETA {(len(texts) - i) / max(rate, 1e-6) / 60:.1f} min"
                      f"  cost {cost:.2f}", flush=True)
    finally:
        flush()                                   # keep everything already paid for, even on error / Ctrl-C

    done = min(sum(len(x) for x in arrays), len(texts))
    if done < len(texts):
        print(stopped or f"incomplete: {done}/{len(texts)}", flush=True)
        return 3 if stopped else 1
    vec = np.concatenate(arrays)[: len(texts)]
    if not np.isfinite(vec).all() or (np.linalg.norm(vec, axis=1) == 0).any():
        print("REFUSING to save: NaN/inf or all-zero vectors returned", file=sys.stderr)
        return 1
    vec16 = vec.astype(np.float16)
    save_vectors(out, vec16, {
        "backend": emb.backend, "model": "STAND-IN word hashing (not AI)" if emb.is_standin else "Param 2 Embedding",
        "dim": int(vec16.shape[1]), "count": int(vec16.shape[0]), "dtype": "float16",
        "embedded_field": a.field, "embedded_text": FIELD_DESC[a.field], "corpus_fingerprint": fp,
        "corpus_records_total": len(all_rows), "api_cost": round(cost, 4),
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    for c in part.glob("*"):
        c.unlink()
    part.rmdir()
    print("saved", vec16.shape, "to", out, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
