"""Embed every corpus record ONCE and save vectors. Resumable.

Usage: python scripts/embed_corpus.py [--backend param2|hash_standin] [--batch 32]
Real vectors go to data/ ; stand-in vectors go to data/standin/ (gitignored).
All calls go through app/param2.py (logged).
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.param2 import Embedder  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

ap = argparse.ArgumentParser()
ap.add_argument("--backend", default=None)
ap.add_argument("--batch", type=int, default=32)
ap.add_argument("--corpus", default=str(ROOT / "data" / "corpus.jsonl"))
a = ap.parse_args()

emb = Embedder(backend=a.backend)
out = ROOT / "data" / ("standin" if emb.is_standin else "")
out.mkdir(parents=True, exist_ok=True)
rows = [json.loads(l) for l in open(a.corpus, encoding="utf-8")]
texts = [r["embed_text"] for r in rows]
part = out / "vectors_partial.npy"
done = np.load(part) if part.exists() else np.zeros((0, 0), dtype=np.float32)
chunks = [done] if len(done) else []
start = len(done)
for i in range(start, len(texts), a.batch):
    v = emb.embed(texts[i:i + a.batch], kind="document")
    chunks.append(v)
    if (i // a.batch) % 20 == 0:
        np.save(part, np.concatenate(chunks))
        print(f"{i + len(v)}/{len(texts)}", flush=True)
vec = np.concatenate(chunks).astype(np.float16)
np.save(out / "vectors.npy", vec)
(out / "vectors_meta.json").write_text(json.dumps({
    "backend": emb.backend, "model": "STAND-IN word hashing (not AI)" if emb.is_standin else "Param 2 Embedding",
    "dim": int(vec.shape[1]), "count": int(vec.shape[0]), "dtype": "float16",
    "embedded_text": "crop: question", "created": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1))
part.unlink(missing_ok=True)
print("saved", vec.shape, "to", out)
