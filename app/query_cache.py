"""Prepared questions: Param 2 query vectors made BEFORE the API ends (17 Dec 2026, 6 pm IST).

After that moment no new question can be turned into numbers. For a question that exactly matches a prepared
one (after the simple clean-up in `key`), the server still runs a real meaning search with the vector Param 2
made earlier. Any other question gets word search and the list of prepared questions. No model is involved
here: it is a dictionary lookup.

Used ONLY when a live call is impossible (any EmbedError): while the API works, every question is embedded
live and logged as usual.

Files, next to the corpus vectors (written by scripts/cache_queries.py; flat names so the Dockerfile's
`data/query_cache_*` copy works whether or not they exist yet):
  query_cache_questions.jsonl   one line per vector: {"key", "question", "lang", "source"}
  query_cache_vectors.npy       float16, same order
  query_cache_meta.json         backend, model, dim, count, created
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

import numpy as np

from .textutil import content_tokens, normalize

META, QUESTIONS, VECTORS = "query_cache_meta.json", "query_cache_questions.jsonl", "query_cache_vectors.npy"
_EDGE = re.compile(r"^[\s\"'“”‘’.,!?।॥:;-]+|[\s\"'“”‘’.,!?।॥:;-]+$")


def key(q: str) -> str:
    """Exact-match key: Unicode NFC, one space between words, lower case, punctuation at the ends dropped.
    Nothing fuzzy: a different question must not borrow another question's vector."""
    return _EDGE.sub("", normalize(q).lower())


class QueryCache:
    def __init__(self, rows: list[dict], vectors: np.ndarray, meta: dict):
        if len(rows) != len(vectors):
            raise ValueError(f"query cache: {len(rows)} questions but {len(vectors)} vectors")
        self.rows, self.meta = rows, meta
        self.vectors = vectors.astype(np.float32)
        self.index = {r["key"]: i for i, r in enumerate(rows)}

    @classmethod
    def load(cls, d: Path, corpus_meta: Optional[dict]) -> Optional["QueryCache"]:
        """None when absent. Refuses vectors from another backend or size than the corpus vectors."""
        if corpus_meta is None or not (d / META).exists():
            return None
        meta = json.loads((d / META).read_text(encoding="utf-8"))
        for f in ("backend", "dim"):
            if meta.get(f) != corpus_meta.get(f):
                raise ValueError(f"query cache {f} {meta.get(f)!r} != corpus vectors {f} {corpus_meta.get(f)!r}")
        rows = [json.loads(l) for l in (d / QUESTIONS).read_text(encoding="utf-8").splitlines() if l.strip()]
        return cls(rows, np.load(d / VECTORS), meta)

    def get(self, q: str) -> Optional[np.ndarray]:
        i = self.index.get(key(q))
        return None if i is None else self.vectors[i]

    def suggestions(self, lang: str, q: str = "", n: int = 8) -> list[str]:
        """Prepared questions to offer when a typed one is not prepared: same language, hand-written sources
        first, ranked by shared words with what was typed (plain word overlap, no model)."""
        words = set(content_tokens(q))                         # filler words ("काय", "आहे", "how") don't count
        pool = [r for r in self.rows if r.get("lang") == lang and r.get("source") in ("prepared", "eval")]
        scored = sorted(pool, key=lambda r: (-len(words & set(content_tokens(r["question"]))), r.get("source") != "prepared"))
        return [r["question"] for r in scored[:n]]
