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
import sys
from pathlib import Path
from typing import Optional

import numpy as np

from .agri_words import CROP_NAMES, GENERIC, PROBLEMS
from .textutil import content_tokens, normalize

META, QUESTIONS, VECTORS = "query_cache_meta.json", "query_cache_questions.jsonl", "query_cache_vectors.npy"
_EDGE = re.compile(r"^[\s\"'“”‘’.,!?।॥:;-]+|[\s\"'“”‘’.,!?।॥:;-]+$")


SOURCE_ORDER = {"prepared": 0, "eval": 1, "generated": 2, "heldout": 3}


def _same_word(a: str, b: str) -> bool:
    """Same word with a different ending? Rules only (no stemming model):
    - English / romanised (Latin letters): equal, a plural ("tomato"/"tomatoes"), or a common beginning of
      >= 5 letters covering >= 75% of the shorter word ("controlling"/"control"; "apply" is NOT "apple").
    - Devanagari: equal, the shorter (>= 3 characters) is the start of the longer ("उसा"/"उसाला"), or a common
      beginning of >= 4 characters covering >= 60% of the shorter word ("कांद्यावर"/"कांदा")."""
    if a == b:
        return True
    short, long_ = sorted((a, b), key=len)
    n = len(short)
    k = 0
    while k < n and a[k] == b[k]:
        k += 1
    if short.isascii() and long_.isascii():
        return long_ in (short + "s", short + "es") or (k >= 5 and k >= 0.75 * n)
    if n >= 3 and k == n:
        return True
    return k >= 4 and k >= 0.6 * n


def crops_in(words: list[str]) -> frozenset:
    """Crop labels named in a list of words (all words of a crop name must appear; endings may differ)."""
    found = set()
    for label, names in CROP_NAMES.items():
        for name in names:
            if all(any(_same_word(n, w) for w in words) for n in name):
                found.add(label)
                break
    return frozenset(found)


def split_words(q: str) -> tuple[frozenset, set]:
    """(crops named, remaining non-generic words) of a question."""
    words = content_tokens(q)
    crops = crops_in(words)
    crop_words = {n for label in crops for name in CROP_NAMES[label] for n in name}
    rest = {w for w in words if w not in GENERIC and not any(_same_word(w, c) for c in crop_words)}
    return crops, rest


def key(q: str) -> str:
    """Exact-match key: Unicode NFC, one space between words, lower case, punctuation at the ends dropped.
    Nothing fuzzy: a different question must not borrow another question's vector."""
    return _EDGE.sub("", normalize(q).lower())


class QueryCache:
    def __init__(self, rows: list[dict], vectors: np.ndarray, meta: dict):
        if len(rows) != len(vectors):
            raise ValueError(f"query cache: {len(rows)} questions but {len(vectors)} vectors")
        self.rows, self.meta = rows, meta
        # Keep float16 / mmap storage without duplicating to float32 across the whole matrix.
        self.vectors = vectors
        self.index = {r["key"]: i for i, r in enumerate(rows)}
        self._split = [tuple(frozenset(sys.intern(w) for w in part) for part in split_words(r["question"])) for r in rows]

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
        return cls(rows, np.load(d / VECTORS, mmap_mode="r"), meta)

    def get(self, q: str) -> Optional[np.ndarray]:
        i = self.index.get(key(q))
        return None if i is None else np.asarray(self.vectors[i], dtype=np.float32)

    def closest(self, q: str, lang: str, min_score: float = 0.5) -> Optional[tuple[dict, np.ndarray, float]]:
        """The prepared question (same language, never an off-topic one) that best matches the typed one, by rules
        only (no model):
          1. the crop must agree: both name the same crop(s) from app/agri_words.py, or neither names one;
          2. generic words ("control", "remedy", "नियंत्रण", "उपाय", "rog", ...) and crop words are set aside;
          3. at least one remaining word (the problem: pest, disease, "variety", ...) must match; words match when
             equal or when they share a long beginning ("कांद्यावर" ~ "कांदा");
          4. score = mean of (share of typed problem words matched, share of prepared problem words matched).
        Returns (row, vector, score) when score >= min_score, else None. The caller must show which question was used."""
        t_crops, t_rest = split_words(q)
        if not t_rest:
            return None
        best, best_i = (0.0, 0, -9), None
        for i, r in enumerate(self.rows):
            if r.get("lang") != lang or r.get("source") in ("oos", "eval_old"):
                continue
            c_crops, c_rest = self._split[i]
            if c_crops != t_crops or not c_rest:
                continue
            m_t = sum(1 for t in t_rest if any(_same_word(t, c) for c in c_rest))
            if not m_t:
                continue
            m_c = sum(1 for c in c_rest if any(_same_word(t, c) for t in t_rest))
            score = (m_t / len(t_rest) + m_c / len(c_rest)) / 2
            rank = (score, m_t, -SOURCE_ORDER.get(r.get("source"), 9))
            if rank > best:
                best, best_i = rank, i
        if best_i is None or best[0] < min_score:
            return None
        return self.rows[best_i], np.asarray(self.vectors[best_i], dtype=np.float32), best[0]

    def suggestions(self, lang: str, q: str = "", n: int = 8) -> list[str]:
        """Prepared questions to offer when a typed one is not prepared: same language, hand-written sources
        first, ranked by shared words with what was typed (plain word overlap, no model)."""
        words = set(content_tokens(q))                         # filler words ("काय", "आहे", "how") don't count
        pool = [r for r in self.rows if r.get("lang") == lang and r.get("source") in ("prepared", "eval", "generated")]
        scored = sorted(pool, key=lambda r: (-sum(1 for w in words if any(_same_word(w, c) for c in content_tokens(r["question"]))),
                                             SOURCE_ORDER.get(r.get("source"), 9)))
        return [r["question"] for r in scored[:n]]


# Farming words that are not crop names: problem names from app/agri_words.py plus a short fixed list.
# Used only when meaning search is unavailable (no Param 2 score, so no "not sure" cut-off): a question with
# no crop and none of these words is treated as off-topic, so the app says "not sure" instead of showing
# word-search hits that only share a word (for example "score", which is also a fungicide brand).
_FARM_EXTRA = """
pest pests insect insects disease diseases fungus fungal fungicide insecticide pesticide herbicide weedicide spray
fertilizer fertiliser fertilizers manure urea dap npk compost nutrient seed seeds sowing variety varieties yield
soil irrigation weed weeds crop crops farm farming farmer cultivation harvest plant plants tree trees leaf leaves
fruit fruits flower flowers vegetable vegetables orchard nursery cattle cow buffalo goat poultry dairy milk
रोग कीड किडी अळी कीटक बुरशी बुरशीनाशक कीटकनाशक तणनाशक फवारणी खत युरिया शेणखत बियाणे बीज वाण उत्पादन माती जमीन पाणी सिंचन
तण पीक पिक शेती शेतकरी लागवड पेरणी फळ फुल फुले पाने झाड भाजीपाला जनावर गाय म्हैस शेळी कोंबडी दूध
कीट कीड़े इल्ली फफूंद फफूंदनाशक कीटनाशक खरपतवार छिड़काव खाद उर्वरक यूरिया गोबर बीज किस्म उपज मिट्टी सिंचाई फसल खेती
किसान बुवाई बोआई पौधा पौधे पत्ती पत्तियां फल फूल सब्जी पेड़ पशु भैंस बकरी मुर्गी दूध
rog kid kida ali illi keet keede khat khad urvarak beej biyane van kism upaj mati mitti sinchai fasal kheti sheti
pik pikavar lagwad perni favarni chhidkav phal fal ful phool sabji bhajipala janavar pashu gay bhains sheli bakri
""".split()


def _problem_words() -> set:
    w = set()
    for pat, _cls, *names in PROBLEMS.values():
        for n in names:
            w.update(n.lower().split())
    return {x for x in w if len(x) >= 3}


FARM_WORDS = frozenset(set(_FARM_EXTRA) | _problem_words())
_PROBLEM_RE = re.compile("|".join(p for p, *_ in PROBLEMS.values()))


def looks_agricultural(q: str) -> bool:
    """Rule check (no model): does the question name a crop or contain a farming word?"""
    words = content_tokens(q)
    if crops_in(words):
        return True
    if any(any(_same_word(w, f) for f in FARM_WORDS) for w in words):
        return True
    return bool(_PROBLEM_RE.search(normalize(q).lower()))
