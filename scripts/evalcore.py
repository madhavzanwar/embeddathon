"""Evaluation logic, importable so it can be unit-tested (used by scripts/evaluate.py).
Rule-based scoring only; no model besides the Param 2 call made inside Searcher.meaning_search."""
from __future__ import annotations

import time
from collections import defaultdict

INDIC_SCRIPTS = (
    ("devanagari", 0x0900, 0x097F),
    ("bengali", 0x0980, 0x09FF),
    ("gurmukhi", 0x0A00, 0x0A7F),
    ("gujarati", 0x0A80, 0x0AFF),
    ("odia", 0x0B00, 0x0B7F),
    ("tamil", 0x0B80, 0x0BFF),
    ("telugu", 0x0C00, 0x0C7F),
    ("kannada", 0x0C80, 0x0CFF),
)
SCRIPTS = tuple(name for name, _, _ in INDIC_SCRIPTS) + ("romanised", "english")


def script_of_query(q: dict) -> str:
    """Rule, not a model: dominant Indic Unicode block (>50% of letters) -> that script; else English questions -> english; else romanised."""
    letters = [ch for ch in q["question"] if ch.isalpha()]
    if letters:
        half = len(letters) / 2
        for name, lo, hi in INDIC_SCRIPTS:
            if sum(lo <= ord(ch) <= hi for ch in letters) > half:
                return name
    return "english" if q["lang"] == "en" else "romanised"


def weak_match(r: dict, q: dict) -> bool:
    """Proxy for 'right answer': crop label is one of the EXACT expected labels and the
    record's question+answer contains one of the expected terms."""
    crops = {c.lower() for c in q["expect_crops"]}
    text = (r["question"] + " " + r["answer"]).lower()
    return (r.get("crop") or "").lower() in crops and any(t.lower() in text for t in q["expect_terms"])


def answerable_count(q: dict, corpus: list[dict]) -> int:
    return sum(1 for r in corpus if weak_match(r, q))


def evaluate_questions(questions, corpus, word_fn, meaning_fn, embed_errors=(Exception,)):
    """word_fn(q_text, lang) -> list[result]; meaning_fn(q_text, lang) -> {'results': [...], 'top1': float}.
    Returns (cells, fails, rows, top1_in, latencies_ms). Hit rates must be computed over cells[...]['answerable']."""
    cells = defaultdict(lambda: defaultdict(int))
    fails, rows, top1_in, lat = [], [], [], []
    for q in questions:
        L, sc = q["lang"], script_of_query(q)
        g = cells[(L, sc)]
        g["n"] += 1
        ans = answerable_count(q, corpus)
        if ans == 0:
            g["unanswerable"] += 1
            fails.append((q["id"], sc, f"NO matching record in corpus (unanswerable by any method): {q['question']}"))
            continue
        g["answerable"] += 1
        words = word_fn(q["question"], L)
        t0 = time.perf_counter()
        try:
            m = meaning_fn(q["question"], L)
        except embed_errors as e:
            fails.append((q["id"], sc, "API error: " + type(e).__name__))
            g["api_error"] += 1
            continue
        lat.append((time.perf_counter() - t0) * 1000)
        top1_in.append(m["top1"])
        hit3 = {}
        for name, res in (("words", words), ("meaning", m["results"])):
            ok = [weak_match(r, q) for r in res[:3]]
            hit3[name] = any(ok)
            g[name + "_h1"] += ok[:1] == [True]
            g[name + "_h3"] += hit3[name]
            for rank, r in enumerate(res[:3], 1):
                rows.append([q["id"], L, sc, q["question"], name, rank, r.get("score"), r["question"], r["answer"][:200], r.get("answer_lang"), "", ""])
            if not hit3[name]:
                fails.append((q["id"], sc, f"{name}: no weak match in top 3 ({ans} answerable records): {q['question']}"))
        g["meaning_only"] += hit3["meaning"] and not hit3["words"]
        g["words_only"] += hit3["words"] and not hit3["meaning"]
    return cells, fails, rows, top1_in, lat


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a or b) else 0.0


def heldout_hit(r: dict, h: dict, tokens_fn) -> bool:
    """A held-out record is 'found' if a shown result is the same crop and its answer shares >= 25% words."""
    return r.get("crop") == h["crop"] and jaccard(set(tokens_fn(h["answer"])), set(tokens_fn(r["answer"]))) >= 0.25


def calibration_rows(questions, oos, heldout, meaning_fn, tokens_fn) -> list[tuple[float, bool, str]]:
    """(top1 cosine, correct, source) per query, for choose_tiers. correct = a right answer is in the shown top 3.
    Out-of-scope questions are always 'not correct': any confident answer to them is wrong."""
    rows = []
    for q in questions:
        m = meaning_fn(q["question"], q["lang"])
        rows.append((m["top1"], any(weak_match(r, q) for r in m["results"][:3]), "draft"))
    for q in oos:
        rows.append((meaning_fn(q["question"], q["lang"])["top1"], False, "oos"))
    for h in heldout:
        m = meaning_fn(h["question"], h["answer_lang"])
        rows.append((m["top1"], any(heldout_hit(r, h, tokens_fn) for r in m["results"][:3]), "heldout"))
    return rows
