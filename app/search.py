"""Search: word search (BM25) + meaning search (Param 2 vectors, cosine) + "not sure".

Plain in-memory numpy; no vector database. The only model call is
`Embedder.embed([query])` in app/param2.py.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Optional

import numpy as np

from .bm25 import BM25
from .consensus import group_candidates, has_dose, rank_groups
from .param2 import CONFIG, Embedder, EmbedError, NotConfigured, StandInForbidden, submission_mode
from .textutil import normalize


def _is_devanagari(q: str) -> bool:
    """Rule: query is mostly Devanagari letters (no model)."""
    letters = [ch for ch in q if ch.isalpha()]
    return bool(letters) and sum(0x900 <= ord(ch) <= 0x97F for ch in letters) > len(letters) / 2

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("id", "question", "answer", "answer_display", "crop", "district", "state", "date", "answer_lang")


def load_corpus(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def load_vectors(vec_dir: Path) -> tuple[np.ndarray, dict]:
    meta = json.loads((vec_dir / "vectors_meta.json").read_text(encoding="utf-8"))
    if meta["backend"] == "hash_standin" and submission_mode():
        raise StandInForbidden("stand-in vectors refused: SUBMISSION_MODE=1")
    v = np.load(vec_dir / "vectors.npy").astype(np.float32)
    v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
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


class Searcher:
    def __init__(self, corpus: list[dict], vectors: Optional[np.ndarray], meta: Optional[dict],
                 embedder: Optional[Embedder], config: Optional[dict] = None):
        self.cfg = config or CONFIG
        self.corpus, self.vectors, self.meta, self.embedder = corpus, vectors, meta, embedder
        if vectors is not None and len(vectors) != len(corpus):
            raise ValueError("vectors and corpus differ in length")
        if embedder is not None and meta is not None and embedder.backend != meta["backend"]:
            raise ValueError(f"query backend {embedder.backend} != vector backend {meta['backend']}")
        # Two plain word indexes so the baseline is FAIR: corpus questions are typed in Latin
        # letters, so a Devanagari query can only match words inside the (Devanagari) answers.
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

    def word_search(self, q: str, lang: str, k: int = 3) -> list[dict]:
        hits = (self.bm25_ans if _is_devanagari(q) else self.bm25).search(q, 20)
        order = [i for i, _ in hits]
        sc = dict(hits)
        order = self._dedupe(order, self.corpus)
        return [self._view(i, sc[i], lang) for i in order[:k]]

    # ------------------------------------------------------------ meaning
    def meaning_search(self, q: str, lang: str, qvec: Optional[np.ndarray] = None) -> dict:
        cfg = self.cfg
        if self.vectors is None:
            raise NotConfigured("no vectors loaded")
        if qvec is None:
            qvec = self.embedder.embed([q], kind="query")[0]
        qvec = qvec / max(float(np.linalg.norm(qvec)), 1e-9)
        cos = self.vectors @ qvec
        top = [int(i) for i in np.argsort(-cos)[: cfg["top_k_candidates"]]]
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
            ranked = rank_groups(groups, self.corpus, lang, cfg)[: cfg["top_k_show"]]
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
        return {"results": results, "top1": top1, "margin": margin, "qvec": qvec}

    def decide_not_sure(self, top1: float, margin: Optional[float]) -> dict:
        ns = self.cfg["not_sure"]
        t1, tm = ns.get("min_top1_cosine"), ns.get("min_margin_top1_top3")
        if t1 is None and tm is None:
            return {"not_sure": False, "calibrated": False, "reason": None}
        if t1 is not None and top1 < t1:
            return {"not_sure": True, "calibrated": True, "reason": f"top1 {top1:.3f} < {t1:.3f}"}
        if tm is not None and margin is not None and margin < tm:
            return {"not_sure": True, "calibrated": True, "reason": f"margin {margin:.3f} < {tm:.3f}"}
        return {"not_sure": False, "calibrated": True, "reason": None}

    # ------------------------------------------------------------ main
    def search(self, q: str, lang: str = "en") -> dict:
        q = normalize(q)
        out = {"query": q, "lang": lang, "backend": self.meta["backend"] if self.meta else None,
               "standin": bool(self.embedder and self.embedder.is_standin),
               "helpline": self.cfg["helpline"], "words": [], "meaning": [], "not_sure": False,
               "degraded": False, "notice": None}
        if not q:
            out.update(not_sure=True, reason="empty")
            return out
        out["words"] = self.word_search(q, lang, self.cfg["top_k_show"])
        try:
            m = self.meaning_search(q, lang)
        except EmbedError as e:
            out.update(degraded=True, notice=e.user_message)
            out["not_sure"] = not out["words"]
            return out
        out["meaning"] = m["results"]
        out.update(top1=round(m["top1"], 4), margin=None if m["margin"] is None else round(m["margin"], 4))
        out.update(self.decide_not_sure(m["top1"], m["margin"]))
        return out
