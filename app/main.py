"""FastAPI server. The API key stays here (server side); the browser never sees it."""
from __future__ import annotations

from typing import Optional
import gc
import json
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .param2 import CONFIG, Embedder, StandInForbidden, _api_ended
from .query_cache import QueryCache
from .board import Board
from .search import Searcher, load_corpus, load_index
from .textutil import LANGS, normalize

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
state: dict = {}


def _load() -> None:
    vec_dir = Path(os.environ.get("VECTORS_DIR", ROOT / "data"))
    vectors = meta = None
    try:
        corpus, vectors, meta = load_index(vec_dir, ROOT / "data" / "corpus.jsonl", mmap=True, include_qa=False)   # corpus cut to the embedded slice
    except FileNotFoundError:
        corpus = load_corpus(ROOT / "data" / "corpus.jsonl", include_qa=False)   # meaning search reports "not set up"; word search works
    embedder = Embedder()                      # raises StandInForbidden in SUBMISSION_MODE
    if meta is not None and meta["backend"] != embedder.backend:
        raise RuntimeError(f"vectors made with {meta['backend']} but EMBED_BACKEND={embedder.backend}")
    state["searcher"] = Searcher(corpus, vectors, meta, embedder, CONFIG)
    state["searcher"].query_cache = QueryCache.load(vec_dir, meta)   # prepared questions (after the API ends)
    cc = ROOT / "data" / "call_counts.json"
    state["board"] = Board(corpus, vectors, cc if cc.exists() else None, CONFIG)
    saved = ROOT / "app" / "saved_examples.json"
    state["saved"] = json.loads(saved.read_text(encoding="utf-8")).get("examples", []) if saved.exists() else []
    gc.collect()


app = FastAPI(title="Kisan past-answer finder")
_load()


class Ask(BaseModel):
    q: str
    lang: str = "en"
    crop: Optional[str] = None
    state: Optional[str] = None


def _saved_for(q: str, lang: str):
    for ex in state["saved"]:
        if normalize(ex["query"]).lower() == normalize(q).lower() and ex.get("lang") == lang:
            return ex["response"]
    return None


@app.post("/api/search")
def search(a: Ask):
    lang = a.lang if a.lang in LANGS else "en"
    S = state["searcher"]
    crop = a.crop if a.crop in S._by["crop"] else None       # only labels that exist; anything else is ignored
    st = a.state if a.state in S._by["state"] else None
    r = S.search(a.q[:300], lang, crop, st)
    if r["degraded"]:
        ex = _saved_for(a.q, lang)
        if ex:
            return {**ex, "saved": True, "notice": "Live search is unavailable. This is a saved result.",
                    "notice_code": "Saved", "notice_date": (ex.get("saved_on") or "")[:10]}
    return r


@app.get("/api/status")
def status():
    s = state["searcher"]
    return {"backend": s.meta["backend"] if s.meta else None,
            "standin": bool(s.embedder and s.embedder.is_standin),
            "vectors_loaded": s.vectors is not None, "records": len(s.corpus),
            "api_ended": _api_ended(), "helpline": CONFIG["helpline"],
            "saved_examples": [{"query": e["query"], "lang": e["lang"]} for e in state["saved"]],
            "prepared_questions": len(s.query_cache.rows) if s.query_cache else 0}


@app.get("/api/board/options")
def board_options(state_name: Optional[str] = None):
    return state["board"].options(state_name)


@app.get("/api/board")
def board(state_name: str, district: Optional[str] = None, year: Optional[str] = None, crop: Optional[str] = None):
    b = state["board"]
    opts = b.options(state_name)
    if not opts.get("districts"):
        return JSONResponse({"error": "unknown state"}, status_code=400)
    district = district if district in {d["value"] for d in opts["districts"]} else None   # only known labels
    year = year if year in opts["years"] else None
    crop = crop if crop in {x["value"] for x in opts["crops"]} else None
    return {**b.view(state_name, district, year, crop), "standin": bool(state["searcher"].embedder.is_standin)}


@app.get("/api/crop-aliases")
def crop_aliases():
    return FileResponse(ROOT / "data" / "crop_name_aliases.json", media_type="application/json")


@app.get("/board")
def board_page():
    return FileResponse(STATIC / "board.html")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
