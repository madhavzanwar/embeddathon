"""Phase 2 probe: learn the real API's behaviour. Works only after app/param2.py has the real call.

  python scripts/probe_api.py            # real Param 2 -> reports/api_probe.md
  python scripts/probe_api.py --allow-standin   # plumbing test only -> reports/standin/api_probe.md
Every call goes through the adapter (logged). Keep call volume small: limits are unknown.
"""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder, EmbedError  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--allow-standin", action="store_true")
a = ap.parse_args()
emb = Embedder(backend="hash_standin" if a.allow_standin else "param2")
out = ROOT / "reports" / ("standin" if emb.is_standin else "")
out.mkdir(parents=True, exist_ok=True)
F = {"backend": emb.backend}   # machine-readable facts for scripts/api_day.py
L = ["# API probe" + ("  (STAND-IN, NOT Param 2)" if emb.is_standin else ""), ""]


def cos(x, y):
    return float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9))


def attempt(label, fn):
    try:
        return fn()
    except EmbedError as e:
        L.append(f"- {label}: ERROR {type(e).__name__}: {e}")
    except Exception as e:  # noqa
        L.append(f"- {label}: UNEXPECTED {type(e).__name__}: {e}")


one = attempt("single call", lambda: emb.embed(["cotton pink bollworm control"], kind="query"))
if one is None:
    (out / "api_probe.md").write_text("\n".join(L))
    (out / "api_probe.json").write_text(json.dumps({**F, "ok": False, "error": L[-1]}, indent=1))
    sys.exit("first call failed; see report")
F.update(ok=True, dim=int(one.shape[1]), norm=float(np.linalg.norm(one[0])))
L.append(f"- Vector size (dim): **{one.shape[1]}**; dtype float32 after adapter; norm {np.linalg.norm(one[0]):.3f} (1.0 = already normalised)")

lat = []
for _ in range(10):
    t = time.perf_counter(); emb.embed(["wheat yellow rust"], kind="query"); lat.append((time.perf_counter() - t) * 1000)
F["query_latency_ms_p50"] = round(statistics.median(lat), 1)
L.append(f"- Single-query latency ms: p50 {statistics.median(lat):.0f}, max {max(lat):.0f} (n=10)")

L.append("\n## Batch sizes (document kind)")
for n in (1, 8, 32, 64, 128, 256):
    t = time.perf_counter()
    r = attempt(f"batch {n}", lambda: emb.embed([f"sample text number {i} about crops" for i in range(n)], kind="document"))
    if r is not None:
        dt = time.perf_counter() - t
        L.append(f"- batch {n}: ok, {dt * 1000:.0f} ms total, {n / dt:.1f} texts/s")
        F.setdefault("batches", {})[str(n)] = round(n / dt, 2)
    else:
        break

L.append("\n## Text length")
for n in (50, 200, 500, 1000, 2000, 4000):
    r = attempt(f"{n} chars", lambda: emb.embed(["खेती " * (n // 5)], kind="document"))
    if r is not None:
        L.append(f"- {n} chars: ok")
        F["max_ok_chars"] = n
    else:
        break

L.append("\n## Behaviour checks")
x = attempt("determinism", lambda: emb.embed(["गेहूं में पीला रतुआ"] * 2, kind="query"))
if x is not None:
    L.append(f"- Same text twice: cosine {cos(x[0], x[1]):.5f}")
    F["determinism_cos"] = round(cos(x[0], x[1]), 6)
attempt("empty string", lambda: L.append(f"- Empty string: returned shape {emb.embed([''], kind='query').shape}"))
q = attempt("kind", lambda: (emb.embed(["onion thrips control"], kind="query"), emb.embed(["onion thrips control"], kind="document")))
if q:
    F["query_vs_document_cos"] = round(cos(q[0][0], q[1][0]), 6)
    L.append(f"- query vs document kind, same text: cosine {cos(q[0][0], q[1][0]):.4f} (1.0 = kind makes no difference; TODO check the API docs for prefixes)")

L.append("\n## Cross-language sanity (same meaning vs unrelated)")
pairs = [("How to control pink bollworm in cotton", "कापसावरील गुलाबी बोंडअळी नियंत्रण कसे करावे", "आज क्रिकेट सामन्याचा स्कोअर काय आहे"),
         ("Control of yellow rust in wheat", "गेहूं में पीला रतुआ रोग का इलाज बताइए", "सबसे अच्छा लैपटॉप कौन सा है")]
for en, native, unrelated in pairs:
    v = attempt("pair", lambda: emb.embed([en, native, unrelated], kind="query"))
    if v is not None:
        L.append(f"- EN vs native same meaning: {cos(v[0], v[1]):.3f}; EN vs unrelated: {cos(v[0], v[2]):.3f}")
if F.get("batches"):
    best = max(F["batches"], key=lambda k: F["batches"][k])
    F.update(best_batch=int(best), best_texts_per_s=F["batches"][best], max_ok_batch=max(int(k) for k in F["batches"]))
(out / "api_probe.md").write_text("\n".join(L), encoding="utf-8")
(out / "api_probe.json").write_text(json.dumps(F, indent=1), encoding="utf-8")
print("\n".join(L))
