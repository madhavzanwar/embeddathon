"""Search: word search (BM25) + meaning search (Param 2 vectors, cosine) + "not sure".

Plain in-memory numpy; no vector database. The only model call is
`Embedder.embed([query])` in app/param2.py.
"""
from __future__ import annotations

from bisect import bisect_right
import json
import os
import re
import sys
from pathlib import Path
from typing import Optional

import numpy as np

from .bm25 import BM25
from .consensus import group_candidates, has_dose, rank_groups
from .query_cache import looks_agricultural
from .param2 import CONFIG, Embedder, EmbedError, NotConfigured, StandInForbidden, submission_mode
from .textutil import normalize


def _is_indic(q: str) -> bool:
    """Rule: query is mostly Indic-script letters (Devanagari..Malayalam, U+0900-U+0D7F; no model)."""
    letters = [ch for ch in q if ch.isalpha()]
    return bool(letters) and sum(0x0900 <= ord(ch) <= 0x0D7F for ch in letters) > len(letters) / 2


_is_devanagari = _is_indic

# Matches >=2 adjacent ASCII letters OR >=2 Indic base letters (allowing Indic combining signs/joiners
# between them, while blocking Indic digits and dandas); paired with alpha count >= 2 to reject Tamil No numerals.
_FACET_LABEL = re.compile(
    r"[A-Za-z]{2}|(?:(?=[\u0900-\u0D7F])[^\W\d_])(?:(?![\d।॥])[\u0900-\u0D7F\u200c\u200d])*(?:(?=[\u0900-\u0D7F])[^\W\d_])"
)

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("id", "question", "answer", "answer_display", "crop", "district", "state", "date", "answer_lang")


QA_ANSWER_CHARS = 600   # answer text cap in the "crop: question + answer" field (keeps API cost bounded)


def qa_text(r: dict) -> str:
    """Derived field embed_text_qa: "crop: question" plus the answer as shown (farmer's language). Rule, no model."""
    return f'{r["embed_text"]}\n{(r.get("answer_display") or r["answer"])[:QA_ANSWER_CHARS]}'


def load_corpus(path: Path, include_qa: bool = True) -> list[dict]:
    intern_fields = ("crop", "district", "state", "answer_lang")
    with open(path, encoding="utf-8") as f:
        recs = [json.loads(l) for l in f if l.strip()]
    for r in recs:
        for k in intern_fields:
            v = r.get(k)
            if isinstance(v, str):
                r[k] = sys.intern(v)
        if include_qa and "embed_text" in r and "embed_text_qa" not in r:
            r["embed_text_qa"] = qa_text(r)
        elif not include_qa:
            r.pop("embed_text_q", None)
            r.pop("query_type", None)
    return recs


def corpus_fingerprint(records: list[dict], field: str) -> str:
    """sha256 over (id, embedded text) of exactly the records that were embedded, in order."""
    import hashlib
    h = hashlib.sha256()
    for r in records:
        val = r[field] if (field in r or field != "embed_text_qa") else qa_text(r)
        h.update(f"{r['id']}\t{val}\n".encode("utf-8"))
    return h.hexdigest()


def load_index(vec_dir: Path, corpus_path: Path, *, mmap: bool = False, include_qa: bool = True) -> tuple[list[dict], object, dict]:
    """Corpus + vectors that belong together. If only a first slice of the corpus was embedded (slow API),
    the corpus is cut to the same records (the corpus file is in round-robin language order, so a first
    slice stays balanced). Refuses vectors made from a different corpus or text field."""
    vectors, meta = load_vectors(vec_dir, mmap=mmap)
    corpus = load_corpus(corpus_path, include_qa=include_qa)
    total_corpus = len(corpus)
    n = int(meta.get("count", len(vectors)))
    if n != len(vectors):
        raise ValueError(f"vectors_meta count {n} != vector rows {len(vectors)}")
    if n > total_corpus:
        raise ValueError(f"{n} vectors but only {total_corpus} corpus records")
    corpus = corpus[:n]
    fp = meta.get("corpus_fingerprint")
    if fp is not None:
        if fp != corpus_fingerprint(corpus, meta.get("embedded_field", "embed_text")):
            raise ValueError("vectors were made from a different corpus or text field: re-embed")
    elif n != total_corpus:
        raise ValueError("old vectors without a fingerprint must cover the whole corpus")
    return corpus, vectors, meta


SHARD_MAX_BYTES = 40_000_000   # GitHub refuses files over 100 MB and warns over 50 MB; stay well under both


def save_vectors(out: Path, vec16: np.ndarray, meta: dict) -> list[str]:
    """Write float16 vectors as shards vectors_000.npy, vectors_001.npy, ... (each under SHARD_MAX_BYTES)
    and vectors_meta.json listing them. Old vector files in `out` are removed first, so no stale shard
    can be loaded by mistake."""
    out.mkdir(parents=True, exist_ok=True)
    for old in list(out.glob("vectors_[0-9][0-9][0-9].npy")) + [out / "vectors.npy"]:
        old.unlink(missing_ok=True)
    row_bytes = max(vec16.shape[1] * vec16.itemsize, 1)
    rows = max(SHARD_MAX_BYTES // row_bytes, 1)
    names = []
    for k, start in enumerate(range(0, max(len(vec16), 1), rows)):
        name = f"vectors_{k:03d}.npy"
        np.save(out / name, vec16[start:start + rows])
        names.append(name)
    (out / "vectors_meta.json").write_text(json.dumps({**meta, "shards": names}, indent=1))
    return names


def read_vector_files(vec_dir: Path, meta: dict) -> np.ndarray:
    """Shards listed in the meta (new format) or a single vectors.npy (older runs)."""
    if meta.get("shards"):
        return np.concatenate([np.load(vec_dir / n) for n in meta["shards"]])
    return np.load(vec_dir / "vectors.npy")


def vector_files_mb(vec_dir: Path, meta: dict) -> list[float]:
    names = meta.get("shards") or ["vectors.npy"]
    return [(vec_dir / n).stat().st_size / 1e6 for n in names]


class ShardedVectors:
    """Read-only memory-mapped view across sharded float16 .npy vector files.

    Keeps the server's anonymous heap near zero while providing exact float32 cosine dot products
    in small chunks and fast array-like row indexing for themes/tests.
    """

    def __init__(self, shards: list[np.ndarray], block: int = 2048):
        self.shards = shards
        self.block = block
        self.starts: list[int] = []
        self.ends: list[int] = []
        pos = 0
        for s in shards:
            self.starts.append(pos)
            pos += len(s)
            self.ends.append(pos)
        self.shape = (pos, shards[0].shape[1] if shards else 0)
        self.dtype = shards[0].dtype if shards else np.dtype(np.float32)
        self.unit_norm = self._sample_is_unit()

    def _sample_is_unit(self) -> bool:
        for s in self.shards:
            if not len(s):
                continue
            step = max(len(s) // 128, 1)
            n = np.linalg.norm(np.asarray(s[::step], dtype=np.float32), axis=1)
            if not np.all(np.abs(n - 1.0) < 1e-3):
                return False
        return True

    def __len__(self) -> int:
        return self.shape[0]

    def __getitem__(self, key):
        if isinstance(key, (int, np.integer)):
            idx = int(key)
            if idx < 0:
                idx += self.shape[0]
            if idx < 0 or idx >= self.shape[0]:
                raise IndexError(idx)
            si = bisect_right(self.ends, idx)
            v = np.asarray(self.shards[si][idx - self.starts[si]], dtype=np.float32)
            if not self.unit_norm:
                v = v / max(float(np.linalg.norm(v)), 1e-9)
            return v
        if isinstance(key, slice):
            idx = np.arange(*key.indices(self.shape[0]))
        else:
            idx = np.asarray(key)
            if idx.dtype == bool:
                idx = np.flatnonzero(idx)
            elif len(idx):
                idx = np.where(idx < 0, idx + self.shape[0], idx)
        out = np.empty((len(idx), self.shape[1]), dtype=np.float32)
        if not len(idx):
            return out
        for shard, start, end in zip(self.shards, self.starts, self.ends):
            mask = (idx >= start) & (idx < end)
            if mask.any():
                chunk = np.asarray(shard[idx[mask] - start], dtype=np.float32)
                if not self.unit_norm:
                    chunk /= np.maximum(np.linalg.norm(chunk, axis=1, keepdims=True), 1e-9)
                out[mask] = chunk
        return out

    def __matmul__(self, qvec: np.ndarray) -> np.ndarray:
        q32 = np.asarray(qvec, dtype=np.float32)
        out = np.empty(self.shape[0], dtype=np.float32)
        for shard, start in zip(self.shards, self.starts):
            m = len(shard)
            for s in range(0, m, self.block):
                e = min(s + self.block, m)
                chunk = np.asarray(shard[s:e], dtype=np.float32)
                if not self.unit_norm:
                    chunk /= np.maximum(np.linalg.norm(chunk, axis=1, keepdims=True), 1e-9)
                out[start + s:start + e] = chunk @ q32
        return out


def load_vectors(vec_dir: Path, *, mmap: bool = False) -> tuple[object, dict]:
    meta = json.loads((vec_dir / "vectors_meta.json").read_text(encoding="utf-8"))
    if meta["backend"] == "hash_standin" and submission_mode():
        raise StandInForbidden("stand-in vectors refused: SUBMISSION_MODE=1")
    names = meta.get("shards") or ["vectors.npy"]
    if mmap:
        shards = [np.load(vec_dir / n, mmap_mode="r") for n in names]
        return ShardedVectors(shards), meta
    shards = [np.load(vec_dir / n, mmap_mode="r") for n in names]
    total = sum(len(s) for s in shards)
    dim = shards[0].shape[1] if shards else 0
    v = np.empty((total, dim), dtype=np.float32)
    pos = 0
    for s in shards:
        for start in range(0, len(s), 2048):
            chunk = np.asarray(s[start:start + 2048], dtype=np.float32)
            chunk /= np.maximum(np.linalg.norm(chunk, axis=1, keepdims=True), 1e-9)
            v[pos:pos + len(chunk)] = chunk
            pos += len(chunk)
    return v, meta


def choose_threshold(in_scores, oos_scores, max_wrong_rate: float = 0.10) -> dict:
    """Pick a top-1 cosine cut-off from labelled data.

    in_scores:  top-1 scores of questions that SHOULD be answered.
    oos_scores: top-1 scores of questions that should get "not sure".
    Rule: lowest cut-off whose share of out-of-scope questions still answered
    (wrong-confident rate) is <= max_wrong_rate; ties -> max answered share.
    """
    ins, oos = np.asarray(in_scores, float), np.asarray(oos_scores, float)
    cands = np.unique(np.concatenate([ins, oos]))
    best = None
    for t in cands:
        wrong = float((oos >= t).mean()) if len(oos) else 0.0
        answered = float((ins >= t).mean()) if len(ins) else 0.0
        if wrong <= max_wrong_rate and (best is None or answered > best["answered_rate"]):
            best = {"min_top1_cosine": float(t), "answered_rate": answered, "wrong_confident_rate": wrong}
    return best or {"min_top1_cosine": float(cands.max()) + 1e-6 if len(cands) else 1.0,
                    "answered_rate": 0.0, "wrong_confident_rate": 0.0}


def choose_tiers(rows, max_wrong_sure: float = 0.10, max_wrong_weak: float = 0.50, min_band: int = 5) -> dict:
    """Pick two cut-offs from labelled rows [(top1_cosine, correct_bool), ...].
    correct = the shown top 3 contain a right answer; ALWAYS False for out-of-scope questions.
    sure: lowest cut-off t where the wrong share among rows with top1 >= t is <= max_wrong_sure
          (lowest such t = most questions answered with confidence).
    weak: lowest t_w < sure where the wrong share among rows in [t_w, sure) is <= max_wrong_weak and the
          band holds >= min_band rows; otherwise no weak tier (weak = sure).
    Below weak: "not sure" screen only."""
    r = sorted(((float(a), bool(b)) for a, b in rows), key=lambda x: x[0])
    if not r:
        return {"min_top1_cosine": 1.0, "weak_min_top1_cosine": 1.0, "n": 0}
    sc = [a for a, _ in r]
    sure = None
    for t in sorted(set(sc)):
        above = [ok for a, ok in r if a >= t]
        if above and (1 - sum(above) / len(above)) <= max_wrong_sure:
            sure = t
            break
    if sure is None:
        sure = sc[-1] + 1e-3          # nothing is good enough: no query reaches the sure tier
    weak = sure
    for t in sorted(set(x for x in sc if x < sure)):
        band = [ok for a, ok in r if t <= a < sure]
        if len(band) >= min_band and (1 - sum(band) / len(band)) <= max_wrong_weak:
            weak = t
            break
    sure_rows = [ok for a, ok in r if a >= sure]
    band_rows = [ok for a, ok in r if weak <= a < sure]
    return {"min_top1_cosine": sure, "weak_min_top1_cosine": weak, "n": len(r),   # unrounded: rounding can cross a score
            "sure_share": round(len(sure_rows) / len(r), 3),
            "sure_wrong_rate": round(1 - sum(sure_rows) / len(sure_rows), 3) if sure_rows else None,
            "weak_share": round(len(band_rows) / len(r), 3),
            "weak_wrong_rate": round(1 - sum(band_rows) / len(band_rows), 3) if band_rows else None}


def query_text(q: str, cfg: Optional[dict] = None) -> str:
    """The text sent to Param 2 for a question. With `query_crop_prefix` on: "crop: question" when word rules find
    exactly one crop name (records were embedded as "crop: question" + answer); otherwise the question as typed.
    Tested on 17 Dec (EVALUATION.md section 10). Rules only, no model."""
    if not (cfg or CONFIG).get("query_crop_prefix"):
        return q
    from .query_cache import split_words
    crops, _ = split_words(q)
    return f"{next(iter(crops))}: {q}" if len(crops) == 1 else q


def query_wording(cfg: Optional[dict] = None) -> str:
    """Label saved with prepared-question vectors, so vectors made with another wording are never used."""
    return "crop_prefix_v1" if (cfg or CONFIG).get("query_crop_prefix") else "as_typed"


class Searcher:
    def __init__(self, corpus: list[dict], vectors: Optional[np.ndarray], meta: Optional[dict],
                 embedder: Optional[Embedder], config: Optional[dict] = None):
        self.cfg = config or CONFIG
        self.corpus, self.vectors, self.meta, self.embedder = corpus, vectors, meta, embedder
        self.query_cache = None          # app.query_cache.QueryCache, set by the server when files exist
        if vectors is not None and len(vectors) != len(corpus):
            raise ValueError("vectors and corpus differ in length")
        if embedder is not None and meta is not None and embedder.backend != meta["backend"]:
            raise ValueError(f"query backend {embedder.backend} != vector backend {meta['backend']}")
        self._by = {"crop": {}, "state": {}}
        for i, c in enumerate(corpus):
            for f in ("crop", "state"):
                self._by[f].setdefault(c.get(f), []).append(i)
        self._by = {f: {k: np.array(v) for k, v in d.items()} for f, d in self._by.items()}
        # Two plain word indexes so the baseline is FAIR: corpus questions are typed in Latin
        # letters, so an Indic-script query can only match words inside the (Indic-script) answers.
        self.bm25 = BM25([c.get("embed_text") or c["question"] for c in corpus])
        self.bm25_ans = BM25([(c.get("embed_text") or c["question"]) + " " + c["answer"] for c in corpus])

    # ------------------------------------------------------------ helpers
    def _view(self, i: int, score: float, lang: str) -> dict:
        c = self.corpus[i]
        d = {k: c.get(k) for k in FIELDS}
        d.update(score=round(float(score), 4), same_lang=(c.get("answer_lang") == lang), has_dose=has_dose(c["answer"]),
                 group_size=1, group_years=[], members=[])
        return d

    @staticmethod
    def _dedupe(idx: list[int], corpus: list[dict]) -> list[int]:
        seen, out = set(), []
        for i in idx:
            k = re.sub(r"\W+", "", corpus[i]["answer"].lower())[:80]
            if k not in seen:
                seen.add(k)
                out.append(i)
        return out

    def _keep(self, i: int, crop: Optional[str], state: Optional[str]) -> bool:
        c = self.corpus[i]
        return (crop is None or c.get("crop") == crop) and (state is None or c.get("state") == state)

    def _word_hits(self, q: str, crop: Optional[str] = None, state: Optional[str] = None) -> tuple[list[int], dict]:
        """BM25 order (top 20 after filters, same advice removed) and scores. Plain word counting, no model."""
        filt = crop is not None or state is not None
        hits = (self.bm25_ans if _is_indic(q) else self.bm25).search(q, 5000 if filt else 20)
        hits = [(i, v) for i, v in hits if self._keep(i, crop, state)][:20]
        return self._dedupe([i for i, _ in hits], self.corpus), dict(hits)

    def word_search(self, q: str, lang: str, k: int = 3, crop: Optional[str] = None, state: Optional[str] = None) -> list[dict]:
        order, sc = self._word_hits(q, crop, state)
        return [self._view(i, sc[i], lang) for i in order[:k]]

    def query_text(self, q: str) -> str:
        return query_text(q, self.cfg)

    @property
    def query_wording(self) -> str:
        return query_wording(self.cfg)

    # ------------------------------------------------------------ meaning
    def meaning_search(self, q: str, lang: str, qvec: Optional[np.ndarray] = None,
                       crop: Optional[str] = None, state: Optional[str] = None) -> dict:
        cfg = self.cfg
        if self.vectors is None:
            raise NotConfigured("no vectors loaded")
        source = "given" if qvec is not None else "live"
        similar_to = None
        if qvec is None:
            try:
                qvec = self.embedder.embed([self.query_text(q)], kind="query")[0]
            except EmbedError as e:
                # Live call impossible (API ended / down / no key): a question prepared before the API ended
                # still has its Param 2 vector. Never for stand-in refusals, never vectors made with other wording.
                if isinstance(e, StandInForbidden) or self.query_cache is None or \
                        self.query_cache.meta.get("query_wording", "as_typed") != self.query_wording:
                    raise
                cached = self.query_cache.get(q)
                if cached is not None:
                    qvec, source = cached, "prepared"
                else:
                    # Not prepared word for word: borrow the vector of the closest prepared question, by word
                    # rules only (same crop, same problem words; app/query_cache.py). The screen names it.
                    near = self.query_cache.closest(q, lang, cfg.get("similar_prepared_min_score", 0.6))
                    if near is None:
                        raise
                    row, qvec, _score = near
                    source, similar_to = "similar", row["question"]
        qvec = qvec / max(float(np.linalg.norm(qvec)), 1e-9)
        if isinstance(self.vectors, np.ndarray) and self.vectors.dtype == np.float16:
            q32 = np.asarray(qvec, dtype=np.float32)
            cos = np.empty(len(self.vectors), dtype=np.float32)
            for s in range(0, len(self.vectors), 2048):
                cos[s:s + 2048] = self.vectors[s:s + 2048].astype(np.float32) @ q32
        else:
            cos = self.vectors @ qvec
        k = cfg["top_k_candidates"]
        unfiltered = [int(i) for i in np.argsort(-cos)[:k]]
        facets = self._facets(unfiltered)              # from the UNFILTERED neighbours, so the farmer can switch
        if crop is None and state is None:
            top = unfiltered
        else:
            pool = np.arange(len(self.corpus))
            for f, v in (("crop", crop), ("state", state)):
                if v is not None:
                    pool = np.intersect1d(pool, self._by[f].get(v, np.array([], dtype=int)))
            top = [int(i) for i in pool[np.argsort(-cos[pool])][:k]] if len(pool) else []
        cc = cfg.get("consensus", {})
        if cc.get("enabled"):
            best = float(cos[top[0]]) if top else 0.0
            close = [(i, float(cos[i])) for i in top if float(cos[i]) >= best - cc["max_gap_from_top1"]]
            groups = group_candidates(close, self.corpus, cc["min_jaccard"])
            # Far candidates are shown alone; only an exact copy of an answer already in a group joins it.
            key = lambda i: re.sub(r"\W+", "", self.corpus[i]["answer"].lower())[:80]
            owner = {key(i): g for g in groups for i, _ in g}
            for i in top[len(close):]:
                g = owner.get(key(i))
                if g is not None:
                    g.append((i, float(cos[i])))
                else:
                    owner[key(i)] = g = [(i, float(cos[i]))]
                    groups.append(g)
            ranked = rank_groups(groups, self.corpus, lang, cfg)
            rf = cfg.get("rank_fusion", {})
            if rf.get("enabled"):
                ranked = self._fuse(ranked, q, cos, crop, state, rf.get("k", 60))
            ranked = ranked[: cfg["top_k_show"]]
            results = []
            for _, g in ranked:
                v = self._view(g[0][0], g[0][1], lang)
                years = sorted({(self.corpus[i].get("date") or "")[:4] for i, _ in g} - {""})
                v.update(group_size=len(g), group_years=[years[0], years[-1]] if years else [],
                         members=[{k: self.corpus[i].get(k) for k in ("answer_display", "answer", "date", "district", "state")}
                                  for i, _ in g[1: 1 + cc["max_members_shown"]]])
                results.append(v)
            shown_cos = [r["score"] for r in results]
        else:
            bonus = cfg["same_language_bonus"]
            adj = {i: float(cos[i]) + (bonus if self.corpus[i].get("answer_lang") == lang else 0.0) for i in top}
            shown = self._dedupe(sorted(adj, key=lambda i: -adj[i]), self.corpus)[: cfg["top_k_show"]]
            results = [self._view(i, cos[i], lang) for i in shown]
            shown_cos = [float(cos[i]) for i in shown]
        top1 = float(cos[top[0]]) if top else 0.0           # "not sure" uses the raw best match, whatever the grouping
        margin = float(shown_cos[0] - shown_cos[-1]) if len(shown_cos) > 1 else None
        return {"results": results, "top1": top1, "margin": margin, "qvec": qvec, "facets": facets, "query_source": source,
                "similar_to": similar_to}

    def _fuse(self, ranked: list, q: str, cos: np.ndarray, crop: Optional[str], state: Optional[str], k: int = 60) -> list:
        """Reciprocal rank fusion of the meaning groups and the word-search list (EVALUATION.md section 10):
        score = 1/(k + meaning rank) + 1/(k + best word rank of any member). Word-only finds join as single results,
        unless they repeat advice already shown. Plain arithmetic on two rankings, no model."""
        words, _ = self._word_hits(q, crop, state)
        wrank = {i: r for r, i in enumerate(words, 1)}
        key = lambda i: re.sub(r"\W+", "", self.corpus[i]["answer"].lower())[:80]
        seen = {key(i) for _, g in ranked for i, _ in g}
        out = []
        for m, (_, g) in enumerate(ranked, 1):
            w = min((wrank[i] for i, _ in g if i in wrank), default=None)
            out.append((1 / (k + m) + (1 / (k + w) if w else 0.0), g))
        for i in words:
            if key(i) not in seen:
                seen.add(key(i))
                out.append((1 / (k + wrank[i]), [(i, float(cos[i]))]))
        out.sort(key=lambda x: -x[0])
        return out

    def _facets(self, idx: list[int]) -> dict:
        """Crop and state chips: labels among the nearest candidates, most frequent first ('Others' left out)."""
        out = {}
        for f in ("crop", "state"):
            cnt: dict = {}
            for i in idx:
                v = self.corpus[i].get(f)
                if v and v not in ("Others", "Na", "NA") and _FACET_LABEL.search(v) and sum(ch.isalpha() for ch in v) >= 2:   # no "0" / "10702" / Indic-digit labels
                    cnt[v] = cnt.get(v, 0) + 1
            out[f] = [{"value": v, "n": n} for v, n in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))][: self.cfg.get("max_facets", 6)]
        return out

    def decide_not_sure(self, top1: float, margin: Optional[float]) -> dict:
        """Three tiers. sure: top1 >= min_top1_cosine (a small top1-top3 margin demotes to weak: the shown
        cards give competing advice). weak: weak_min_top1_cosine <= top1 < sure -> cards shown greyed with
        the helpline. none: below -> "not sure" screen. All cut-offs null -> uncalibrated (cards shown)."""
        ns = self.cfg["not_sure"]
        t1, tw, tm = ns.get("min_top1_cosine"), ns.get("weak_min_top1_cosine"), ns.get("min_margin_top1_top3")
        if t1 is None:
            return {"not_sure": False, "tier": "uncalibrated", "calibrated": False, "reason": None}
        if top1 >= t1:
            if tm is not None and margin is not None and margin < tm:
                return {"not_sure": False, "tier": "weak", "calibrated": True, "reason": f"margin {margin:.3f} < {tm:.3f}"}
            return {"not_sure": False, "tier": "sure", "calibrated": True, "reason": None}
        if tw is not None and top1 >= tw:
            return {"not_sure": False, "tier": "weak", "calibrated": True, "reason": f"top1 {top1:.3f} < {t1:.3f}"}
        return {"not_sure": True, "tier": "none", "calibrated": True, "reason": f"top1 {top1:.3f} below cut-off"}

    # ------------------------------------------------------------ main
    def search(self, q: str, lang: str = "en", crop: Optional[str] = None, state: Optional[str] = None) -> dict:
        q = normalize(q)
        out = {"query": q, "lang": lang, "backend": self.meta["backend"] if self.meta else None,
               "standin": bool(self.embedder and self.embedder.is_standin),
               "helpline": self.cfg["helpline"], "words": [], "meaning": [], "not_sure": False,
               "degraded": False, "notice": None, "tier": None, "facets": {"crop": [], "state": []},
               "filter": {"crop": crop, "state": state}}
        if not q:
            out.update(not_sure=True, reason="empty")
            return out
        out["words"] = self.word_search(q, lang, self.cfg["top_k_show"], crop, state)
        try:
            m = self.meaning_search(q, lang, crop=crop, state=state)
        except EmbedError as e:
            out.update(degraded=True, notice=e.user_message, notice_code=type(e).__name__)
            # Without a Param 2 score there is no "not sure" cut-off, so an off-topic question would get word hits
            # that only share a word. Rule (no model): no crop and no farming word -> no answers, say "not sure".
            if out["words"] and not isinstance(e, StandInForbidden) and not looks_agricultural(q):
                out.update(words=[], reason="no farming word")
            out["not_sure"] = not out["words"]
            if self.query_cache is not None and not isinstance(e, StandInForbidden):
                out["suggestions"] = self.query_cache.suggestions(lang, q)    # questions that still work
            return out
        out["meaning"], out["facets"] = m["results"], m["facets"]
        out["query_source"] = m["query_source"]
        if m["query_source"] == "prepared":
            day = (self.query_cache.meta.get("created") or "")[:10]
            out["notice"] = ("Live meaning search is not available now. This question was prepared in advance: "
                             f"Param 2 turned it into numbers on {day}, so these are real meaning-search results.")
            out.update(notice_code="Prepared", notice_date=day)
        elif m["query_source"] == "similar":
            day = (self.query_cache.meta.get("created") or "")[:10]
            out["similar_to"] = m["similar_to"]
            out["notice"] = ("Live meaning search is not available now. Showing meaning-search results for the closest "
                             f"prepared question: \"{m['similar_to']}\" (Param 2 turned it into numbers on {day}).")
            out.update(notice_code="Similar", notice_date=day, notice_question=m["similar_to"])
        out.update(top1=round(m["top1"], 4), margin=None if m["margin"] is None else round(m["margin"], 4))
        out.update(self.decide_not_sure(m["top1"], m["margin"]))
        return out
