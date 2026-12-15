"""Plain word search: BM25 written from scratch. No model."""
from __future__ import annotations

import math
from collections import Counter, defaultdict

from .textutil import content_tokens as tokens  # filler words removed (fair baseline)


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.doc_tf = [Counter(tokens(d)) for d in docs]
        self.doc_len = [sum(tf.values()) for tf in self.doc_tf]
        self.avg = (sum(self.doc_len) / len(docs)) if docs else 0.0
        self.postings = defaultdict(list)
        for i, tf in enumerate(self.doc_tf):
            for t in tf:
                self.postings[t].append(i)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - len(p) + 0.5) / (len(p) + 0.5)) for t, p in self.postings.items()}

    def search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        scores: dict[int, float] = defaultdict(float)
        for t in set(tokens(query)):
            idf = self.idf.get(t)
            if idf is None:
                continue
            for i in self.postings[t]:
                f = self.doc_tf[i][t]
                denom = f + self.k1 * (1 - self.b + self.b * self.doc_len[i] / (self.avg or 1))
                scores[i] += idf * f * (self.k1 + 1) / denom
        return sorted(scores.items(), key=lambda x: -x[1])[:k]
