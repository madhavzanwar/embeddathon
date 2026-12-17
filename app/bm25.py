"""Plain word search: BM25 written from scratch. No model."""
from __future__ import annotations

from array import array
import math
import sys
from collections import Counter, defaultdict

from .textutil import content_tokens as tokens  # filler words removed (fair baseline)


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.doc_len = array("I")
        post_ids: dict[str, array] = {}
        post_tfs: dict[str, array] = {}
        total_len = 0
        for i, d in enumerate(docs):
            tf = Counter(tokens(d))
            dlen = sum(tf.values())
            self.doc_len.append(dlen)
            total_len += dlen
            for t, f in tf.items():
                t = sys.intern(t)
                ids = post_ids.get(t)
                if ids is None:
                    post_ids[t] = array("I", (i,))
                    post_tfs[t] = array("I", (f,))
                else:
                    ids.append(i)
                    post_tfs[t].append(f)
        n = len(docs)
        self.avg = (total_len / n) if n else 0.0
        self.postings = {t: (post_ids[t], post_tfs[t]) for t in post_ids}
        self.idf = {t: math.log(1 + (n - len(ids) + 0.5) / (len(ids) + 0.5)) for t, ids in post_ids.items()}

    def search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        scores: dict[int, float] = defaultdict(float)
        avg = self.avg or 1
        k1, b = self.k1, self.b
        doc_len = self.doc_len
        for t in set(tokens(query)):
            post = self.postings.get(t)
            if post is None:
                continue
            idf = self.idf[t]
            ids, tfs = post
            for i, f in zip(ids, tfs):
                denom = f + k1 * (1 - b + b * doc_len[i] / avg)
                scores[i] += idf * f * (k1 + 1) / denom
        return sorted(scores.items(), key=lambda x: -x[1])[:k]
