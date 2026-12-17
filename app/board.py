"""Officer board (USP 3): themes in past calls of a state/district (+ year, crop) and real call volumes.

No model call here: themes reuse the stored corpus vectors; volumes are plain counts from
data/call_counts.json (scripts/aggregate_calls.py)."""
from __future__ import annotations

from collections import Counter, defaultdict
import gc
import json
from pathlib import Path
import sys
from typing import Optional

import numpy as np

from .themes import doc_freq, select, tau_from_quantile, themes


class Board:
    def __init__(self, corpus: list[dict], vectors: Optional[np.ndarray], counts: Optional[dict | Path], cfg: dict):
        self.corpus, self.vectors, self.cfg = corpus, vectors, cfg["themes"]
        self.df = doc_freq(corpus)
        self.counts = None
        self._counts_path: Optional[Path] = None
        self._state_cache: dict[str, dict] = {}
        self.counts_meta: dict = {}
        if isinstance(counts, Path):
            self._counts_path = counts
        elif counts:
            self.counts = {name: defaultdict(list) for name in ("month", "crop", "query_type")}
            for name in self.counts:
                bucket = self.counts[name]
                for r in counts[name]:
                    st = sys.intern(r[0]) if isinstance(r[0], str) else r[0]
                    # Tuples + interned strings cut memory vs retaining raw JSON slices across 300k rows.
                    bucket[st].append(tuple(sys.intern(x) if isinstance(x, str) else x for x in r[1:]))
            self.counts_meta = {"source": counts["source"], "note_counts": counts["note"], "created": counts["created"],
                                "archive_total_calls": counts["total_calls"]}   # own key: must not overwrite the selection total

    def options(self, state: Optional[str] = None) -> dict:
        st = Counter(c.get("state") for c in self.corpus)
        out = {"states": [{"value": s, "n": n} for s, n in st.most_common() if s and s not in ("Na", "Unknown")]}
        if state:
            sel = [c for c in self.corpus if c.get("state") == state]
            out["districts"] = [{"value": d, "n": n} for d, n in Counter(c.get("district") for c in sel).most_common() if d]
            out["years"] = sorted({(c.get("date") or "")[:4] for c in sel} - {""})
            out["crops"] = [{"value": k, "n": n} for k, n in Counter(c.get("crop") for c in sel).most_common(40) if k]
        return out

    def _state_counts(self, state: str) -> Optional[dict]:
        if self.counts is not None:
            return {name: self.counts[name][state] for name in ("month", "crop", "query_type")}
        if self._counts_path is None:
            return None
        if state not in self._state_cache:
            raw = json.loads(self._counts_path.read_text(encoding="utf-8"))
            self.counts_meta = {"source": raw["source"], "note_counts": raw["note"], "created": raw["created"],
                                "archive_total_calls": raw["total_calls"]}
            entry = {name: [tuple(sys.intern(x) if isinstance(x, str) else x for x in r[1:])
                            for r in raw[name] if r[0] == state]
                     for name in ("month", "crop", "query_type")}
            del raw
            gc.collect()
            if len(self._state_cache) >= 4:
                self._state_cache.pop(next(iter(self._state_cache)))
            self._state_cache[state] = entry
        return self._state_cache[state]

    def _volumes(self, state: str, district: Optional[str], year: Optional[str], crop: Optional[str]) -> Optional[dict]:
        sc = self._state_counts(state)
        if sc is None:
            return None
        ok = lambda r: (district is None or r[0] == district) and (year is None or str(r[1]) == year)
        monthly = Counter()
        for d, y, m, n in sc["month"]:
            if ok((d, y)):
                monthly[f"{y}-{m:02d}"] += n
        crops, qtypes = Counter(), Counter()
        for d, y, k, n in sc["crop"]:
            if ok((d, y)):
                crops[k] += n
        for d, y, k, n in sc["query_type"]:
            if ok((d, y)):
                qtypes[k] += n
        if not monthly:   # not "0 calls": the archive simply has no rows for this place/year
            return {"available": False, "total_calls": None, **self.counts_meta,
                    "note": "No call counts for this choice in the KCC archive (it covers 2017-2021 and is "
                            "incomplete: some districts are missing). This is not the same as zero calls."}
        return {"available": True, "total_calls": sum(monthly.values()), "monthly": sorted(monthly.items()),
                "top_crops": crops.most_common(10), "top_query_types": qtypes.most_common(8),
                "crop_calls": crops.get(crop) if crop else None,
                "note": "Monthly calls are for all crops (the counts table has no crop x month split).",
                **self.counts_meta}

    def view(self, state: str, district: Optional[str] = None, year: Optional[str] = None,
             crop: Optional[str] = None) -> dict:
        c = self.cfg
        idx = select(self.corpus, state, district, year, crop)
        out = {"filter": {"state": state, "district": district, "year": year, "crop": crop},
               "volumes": self._volumes(state, district, year, crop), "themes": None, "tau": None,
               "themes_note": None, "min_size": c["min_size"]}
        if self.vectors is None:
            out["themes_note"] = "Meaning vectors not loaded: themes unavailable."
        elif len(idx) < c["min_selected"]:
            out["themes_note"] = f"Only {len(idx)} sample records here (need {c['min_selected']}): choose a wider area or all years."
        else:
            tau = tau_from_quantile(self.vectors[idx], c["pair_quantile"])
            out["tau"] = round(tau, 4)
            out["themes"] = themes(self.corpus, self.vectors, idx, tau, c["min_size"], self.df, c["max_themes"])
        return out
