"""Summarise logs/model_calls.jsonl into the README model-call table (markdown on stdout).
Only `model_call: true` rows are real Param 2 calls; stand-in rows are listed separately and excluded."""
import json
import sys
from collections import Counter
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "logs" / "model_calls.jsonl")
rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
real = [r for r in rows if r.get("model_call") and r["backend"] == "param2"]
standin = [r for r in rows if r["backend"] == "hash_standin"]
c = Counter((r["kind"], r["status"]) for r in real)
print("| Purpose (kind) | Outcome | HTTP calls | Texts embedded |\n|---|---|---|---|")
for (k, s), n in sorted(c.items()):
    print(f"| {k} | {s} | {n} | {sum(r['n_texts'] for r in real if r['kind'] == k and r['status'] == s)} |")
print(f"\nTotal Param 2 calls: {len(real)}. Stand-in rows (not a model, excluded): {len(standin)}.")
