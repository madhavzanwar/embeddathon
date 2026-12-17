"""USP 3: officer theme board. Groups the past calls of a place/time into themes.

Model use: NONE at run time. It reuses the corpus vectors embedded once by Param 2 (no extra calls).
Grouping is a fixed rule (greedy "densest first" threshold grouping on cosine), not a trained model.
Labels are not generated: crop label + most distinctive question words (tf x idf) + the most typical
question shown word for word.

HONESTY: the corpus is a de-duplicated random SAMPLE of KCC calls, so theme sizes are sample counts,
not call volumes. Real call volumes come from scripts/aggregate_calls.py (plain counting of the raw archive).
"""
from __future__ import annotations

import math
from collections import Counter
from typing import Optional

import numpy as np

from .textutil import content_tokens


def select(corpus: list[dict], state: str, district: Optional[str] = None, year: Optional[str] = None,
           crop: Optional[str] = None) -> np.ndarray:
    keep = [i for i, c in enumerate(corpus)
            if c.get("state") == state and (district is None or c.get("district") == district)
            and (year is None or (c.get("date") or "")[:4] == year) and (crop is None or c.get("crop") == crop)]
    return np.array(keep, dtype=int)


def _unit(v: np.ndarray) -> np.ndarray:
    v = v.astype(np.float32)
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


def tau_from_quantile(v: np.ndarray, q: float, sample: int = 2000, seed: int = 0) -> float:
    """Grouping cut-off = the q-quantile of pairwise cosines inside the selection (q=0.99: the top 1% most
    similar pairs). Relative, so it adapts to the score scale of whatever model made the vectors; no fixed
    number has to be guessed before Param 2 is available. Deterministic (fixed seed)."""
    n = len(v)
    if n < 2:
        return 1.0
    if n > sample:
        v = v[np.random.default_rng(seed).choice(n, sample, replace=False)]
    u = _unit(v)
    s = u @ u.T
    return float(np.quantile(s[np.triu_indices(len(u), k=1)], q))


def group(v: np.ndarray, tau: float, min_size: int, block: int = 2048) -> list[list[int]]:
    """Greedy densest-first grouping. v: (n, d) vectors. Returns groups of row positions, biggest first.
    1. Count each row's neighbours with cosine >= tau (in blocks, memory O(block * n)).
    2. In order of that count, an unassigned row becomes a centre and takes every unassigned row with
       cosine >= tau to it. Stop when a centre would get fewer than min_size rows.
    Deterministic: ties broken by row position."""
    n = len(v)
    if n == 0:
        return []
    u = _unit(v)
    deg = np.zeros(n, dtype=int)
    for s in range(0, n, block):
        deg[s:s + block] = (u[s:s + block] @ u.T >= tau).sum(axis=1)
    order = sorted(range(n), key=lambda i: (-deg[i], i))
    free = np.ones(n, dtype=bool)
    out = []
    for c in order:
        if not free[c]:
            continue
        members = np.where(free & (u @ u[c] >= tau))[0]
        if len(members) < min_size:
            continue                      # too small as a centre; its rows may still join a later group
        free[members] = False
        sims = u[members] @ u[c]
        out.append([int(c)] + [int(m) for m in members[np.argsort(-sims)] if m != c])   # centre first
    out.sort(key=lambda g: (-len(g), g[0]))
    return out


# Words of how call-centre staff type questions, not of the problem itself.
LABEL_STOP = set("""attack attacked infestation incidence problem problems control controlling management manage measure measures
query queries information info regarding related asked asking ask asks farmer farmers want wants wanted know knows
about tell spray spraying crop crops field plant plants disease diseases pest pests insect insects advice suggest
suggestion recommended recommend use using apply application details detail
controll contol cntrol querry qurey quary infomation informaton imformation regading reg abt""".split())   # staff typos


def label_words(texts_in: list[str], df: Counter, n_docs: int, k: int = 3, skip: frozenset = frozenset()) -> list[str]:
    """Most distinctive words of a group: share of its texts containing the word x idf over the whole corpus.
    Skips question-typing words (LABEL_STOP) and `skip` (the theme's own crop name, already shown)."""
    tf = Counter(t for s in texts_in for t in set(content_tokens(s))
                 if len(t) > 2 and not any(ch.isdigit() for ch in t) and t not in LABEL_STOP and t not in skip)
    score = {t: (c / len(texts_in)) * math.log((n_docs + 1) / (df.get(t, 0) + 1)) for t, c in tf.items() if c >= 2}
    return [t for t, _ in sorted(score.items(), key=lambda x: (-x[1], x[0]))[:k]]


def doc_freq(corpus: list[dict]) -> Counter:
    return Counter(t for c in corpus for t in set(content_tokens(c["question"])))


def themes(corpus: list[dict], vectors: np.ndarray, idx: np.ndarray, tau: float, min_size: int,
           df: Counter, max_themes: int = 8) -> dict:
    groups = group(vectors[idx], tau, min_size) if len(idx) else []
    out = []
    for g in groups[:max_themes]:
        rows = [corpus[int(idx[p])] for p in g]
        crops = Counter(r.get("crop") for r in rows)
        top_crop, top_n = crops.most_common(1)[0]
        years = sorted({(r.get("date") or "")[:4] for r in rows} - {""})
        months = Counter((r.get("date") or "")[5:7] for r in rows if r.get("date"))
        rep = rows[0]
        out.append({"size": len(g), "share": round(len(g) / len(idx), 3), "crop": top_crop,
                    "crop_share": round(top_n / len(g), 2), "words": label_words([r["question"] for r in rows], df, len(corpus),
                                                                 skip=frozenset(content_tokens(top_crop or ""))),
                    "example_question": rep["question"], "example_answer": rep.get("answer_display") or rep["answer"],
                    "example_id": rep["id"], "years": [years[0], years[-1]] if years else [],
                    "top_months": [m for m, _ in months.most_common(3)], "member_ids": [r["id"] for r in rows[:20]]})
    grouped = sum(len(g) for g in groups)
    return {"n_selected": int(len(idx)), "n_grouped": grouped, "n_groups_total": len(groups), "themes": out}
