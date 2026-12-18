"""Generate more prepared questions (data/prepared_generated.jsonl) from crop x problem templates. Rule-based, no model.

Why: after the API ends (17 Dec 2026, 6 pm IST) only prepared questions get a real Param 2 meaning search, so
the more common farmer questions are prepared, the more the live demo can still do. The questions are made from
fixed word lists and sentence templates in Marathi, Hindi and English (plus romanised Marathi and Hindi, and
multilingual templates in Gujarati, Punjabi, Tamil, Telugu, Odia and Bengali).

A (crop, problem) pair is kept only if the KCC corpus really has questions about it: at least MIN_RECORDS records
with that crop label whose (English, staff-typed) question matches the problem's English pattern. So no question
is prepared about a problem KCC never answered for that crop.

Status: DRAFT word lists written for this project with an AI coding assistant; the owner should spot-check the
translations. Usage: python scripts/make_prepared.py   (then scripts/cache_queries.py embeds them)
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "data" / "prepared_generated.jsonl"
MIN_RECORDS = 5

from app.agri_words import (  # noqa: E402  (shared with the app's prepared-question matcher)
    CROPS,
    MULTI_CROPS,
    MULTI_PROBLEMS,
    MULTI_TEMPLATES,
    PROBLEMS,
    TEMPLATES,
)

LANG_OF = {
    "mr": "mr", "hi": "hi", "en": "en", "mr_rom": "mr", "hi_rom": "hi",
    "gu": "gu", "pa": "pa", "ta": "ta", "te": "te", "or": "or", "bn": "bn",
}
COL = {"en": 0, "mr": 1, "hi": 2, "mr_rom": 3, "hi_rom": 4}


def valid_pairs(corpus: list[dict]) -> list[tuple[str, str, int]]:
    by_crop: dict[str, list[str]] = {}
    for r in corpus:
        by_crop.setdefault(r["crop"], []).append(r["question"].lower())
    pairs = []
    for label in CROPS:
        qs = by_crop.get(label, [])
        for pk, (pat, *_rest) in PROBLEMS.items():
            n = sum(1 for q in qs if re.search(pat, q))
            if n >= MIN_RECORDS:
                pairs.append((label, pk, n))
    return pairs


def generate(pairs) -> list[dict]:
    rows = []
    for label, pk, n in pairs:
        crop = CROPS[label]
        _pat, cls, *pnames = PROBLEMS[pk]
        for form, temps in TEMPLATES[cls].items():
            c = crop[COL[form]]
            p = pnames[COL[form]] if pnames[0] else ""
            for t in temps:
                rows.append({"question": t.format(c=c, p=p), "lang": LANG_OF[form], "form": form,
                             "crop_label": label, "problem": pk, "kcc_records": n,
                             "status": "DRAFT-generated-by-rule-owner-spot-check"})
        mc = MULTI_CROPS.get(label, {})
        mp = MULTI_PROBLEMS.get(pk, {})
        for form, temps in MULTI_TEMPLATES.get(cls, {}).items():
            c = mc.get(form, "")
            p = mp.get(form, "") if cls in ("pest", "disease") else ""
            if not c or (cls in ("pest", "disease") and not p):
                continue
            for t in temps:
                rows.append({"question": t.format(c=c, p=p), "lang": LANG_OF[form], "form": form,
                             "crop_label": label, "problem": pk, "kcc_records": n,
                             "status": "DRAFT-generated-by-rule-owner-spot-check"})
    return rows


def main() -> int:
    corpus = [json.loads(l) for l in open(ROOT / "data" / "corpus.jsonl", encoding="utf-8") if l.strip()]
    pairs = valid_pairs(corpus)
    rows = generate(pairs)
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{len(pairs)} crop x problem pairs with >= {MIN_RECORDS} KCC records -> {len(rows)} questions -> {OUT}")
    print(Counter(r["form"] for r in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
