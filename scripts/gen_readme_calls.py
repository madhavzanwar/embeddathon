"""Summarise logs/model_calls.jsonl into the README model-call table.
Only `model_call: true` rows with backend param2 are real Param 2 calls; stand-in rows are counted separately and
excluded. Usage: python scripts/gen_readme_calls.py [LOG] [--write-readme]
--write-readme replaces the block between <!-- MODEL-CALLS:START --> and <!-- MODEL-CALLS:END --> in README.md."""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def table(rows: list[dict]) -> str:
    real = [r for r in rows if r.get("model_call") and r.get("backend") == "param2"]
    standin = [r for r in rows if r.get("backend") == "hash_standin"]
    c = Counter((r["kind"], r["status"]) for r in real)
    out = ["| Purpose (kind) | Outcome | HTTP calls | Texts embedded |", "|---|---|---|---|"]
    for (k, s), n in sorted(c.items()):
        out.append(f"| {k} | {s} | {n} | {sum(r['n_texts'] for r in real if r['kind'] == k and r['status'] == s)} |")
    out.append(f"\nTotal Param 2 calls in this log: {len(real)} (counted {date.today().isoformat()}). "
               f"Stand-in rows (not a model, excluded): {len(standin)}.")
    return "\n".join(out)


def write_readme(md: str, readme: Path = ROOT / "README.md") -> None:
    s = readme.read_text(encoding="utf-8")
    pat = re.compile(r"(<!-- MODEL-CALLS:START -->\n).*?(\n<!-- MODEL-CALLS:END -->)", re.S)
    if not pat.search(s):
        raise SystemExit("README markers not found")
    readme.write_text(pat.sub(lambda m: m.group(1) + md + m.group(2), s, count=1), encoding="utf-8")


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    p = Path(args[0]) if args else ROOT / "logs" / "model_calls.jsonl"
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
    md = table(rows)
    print(md)
    if "--write-readme" in sys.argv:
        write_readme(md)
        print("README.md updated")
