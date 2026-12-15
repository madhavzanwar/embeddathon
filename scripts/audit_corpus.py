"""Quality audit of data/corpus.jsonl (rule-based, no model). Prints problems per language
with counts and examples, so each cleaning rule is chosen from evidence.

Usage: python scripts/audit_corpus.py [data/corpus.jsonl] [--samples 8]
"""
import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.clean_data import HI_WORDS, MR_WORDS, norm_key, script_of  # noqa: E402

REFERRAL = re.compile(r"(contact|consult|visit|call)\s+(your\s+)?(nearest\s+)?(kvk|krishi vigyan|agri(culture)?\s+officer|ado|block|district|veterinary|bank)"
                      r"|संपर्क\s*(करें|करा|साधा|करावा)|सम्पर्क\s*करें|भेट\s*द्या", re.I)
SALUTE = re.compile(r"^\s*(श्रीमान\s*जी|प्रिय\s*(महोदय|किसान|कृषक)[^,।]*|महोदय|किसान\s*भाई|शेतकरी\s*बंधू|नमस्कार|dear\s+(sir|farmer)|sir|kisan\s+(ji|bhai))\s*[,:।!-]*\s*", re.I)
VAGUE = re.compile(r"^(told|advised|informed|given|suggested|explained|answered|guided|discussed)\b|^(give|giving|gave)\s+info|^(information|details)\s+(given|provided)", re.I)


def ratio(n, d):
    return f"{n} ({100 * n / d:.1f}%)" if d else "0"


ap = argparse.ArgumentParser()
ap.add_argument("path", nargs="?", default="data/corpus.jsonl")
ap.add_argument("--samples", type=int, default=6)
a = ap.parse_args()
rows = [json.loads(l) for l in open(a.path, encoding="utf-8")]
by = defaultdict(list)
for r in rows:
    by[r["answer_lang"]].append(r)
rng = random.Random(1)
print(f"records: {len(rows)}")
for lang, rs in by.items():
    n = len(rs)
    ans_counts = Counter(norm_key(r["answer"]) for r in rs)
    repeated = sum(c for c in ans_counts.values() if c > 1)
    checks = {
        "referral-only (<=12 words, says contact/visit)": [r for r in rs if REFERRAL.search(r["answer"]) and len(r["answer"].split()) <= 12],
        "vague ('told', 'advised', 'info given')": [r for r in rs if VAGUE.search(r["answer"])],
        "starts with salutation": [r for r in rs if SALUTE.match(r["answer"])],
        "answer repeats question": [r for r in rs if norm_key(r["answer"]).startswith(norm_key(r["question"])[:40]) and len(norm_key(r["question"])) > 15],
        "ALL CAPS answer (Latin)": [r for r in rs if script_of(r["answer"]) == "lat" and sum(c.isupper() for c in r["answer"]) > 0.7 * max(1, sum(c.isalpha() for c in r["answer"]))],
        "no digit/dose AND <8 words": [r for r in rs if not re.search(r"\d|[०-९]", r["answer"]) and len(r["answer"].split()) < 8],
        "possibly truncated (ends mid-word, no . । ?)": [r for r in rs if not re.search(r"[.।|?!)\]\d]\s*$", r["answer"]) and len(r["answer"]) > 200],
    }
    if lang in ("mr", "hi"):
        other = HI_WORDS if lang == "mr" else MR_WORDS
        own = MR_WORDS if lang == "mr" else HI_WORDS
        checks["other-language marker words dominate"] = [r for r in rs if sum(w in other for w in r["answer"].split()) > sum(w in own for w in r["answer"].split())]
        checks["question in Devanagari"] = [r for r in rs if script_of(r["question"]) == "dev"]
    print(f"\n=== {lang}: {n} records | distinct answers {len(ans_counts)} | records sharing an answer text {ratio(repeated, n)}")
    print("  top repeated answers:", [(t[:50], c) for t, c in ans_counts.most_common(3)])
    print("  years:", dict(sorted(Counter(r['date'][:4] for r in rs).items())))
    print("  top crops:", Counter(r['crop'] for r in rs).most_common(6))
    for name, hits in checks.items():
        print(f"  - {name}: {ratio(len(hits), n)}")
        for r in rng.sample(hits, min(2, len(hits))):
            print(f"      Q: {r['question'][:70]!r}  A: {r['answer'][:90]!r}")
    print("  random samples:")
    for r in rng.sample(rs, min(a.samples, n)):
        print(f"      Q: {r['question'][:70]!r}  A: {r['answer'][:110]!r}")
