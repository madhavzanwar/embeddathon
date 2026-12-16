"""The ONLY place in this project that talks to an AI model.

Param 2 Embedding is the only AI model allowed in the product. Every call goes
through `Embedder.embed()` and is appended to logs/model_calls.jsonl, which the
README call table is generated from.

Two backends:
  * "param2"        - the real API (format from the organisers' workshop notebook,
                      16 Dec 2026; config.json "param2", NOTES.md).
  * "hash_standin"  - DEVELOPMENT STAND-IN. Signed hashing of words into a fixed
                      vector. NOT an AI model, NOT Param 2. It only lets the
                      pipeline run before the API exists. It must never be used
                      for submitted results: SUBMISSION_MODE=1 refuses it, vector
                      files record the backend name, and the UI shows a banner.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
LOG_PATH = Path(os.environ.get("MODEL_CALL_LOG", ROOT / "logs" / "model_calls.jsonl"))

BACKEND_PARAM2 = "param2"
BACKEND_STANDIN = "hash_standin"
STANDIN_DIM = 256


# ---------------------------------------------------------------- errors
class EmbedError(Exception):
    """Base class. `user_message` is safe to show to a farmer."""
    user_message = "Something went wrong. Please try again or call 1800-180-1551."


class NotConfigured(EmbedError):
    user_message = "Meaning search is not set up yet."


class ApiUnavailable(EmbedError):
    user_message = "Meaning search is not available right now. Word search still works."


class RateLimited(EmbedError):
    user_message = "Too many requests. Please wait a moment and try again."


class ApiEnded(EmbedError):
    user_message = "Live meaning search has ended (17 Dec 2026). Prepared questions still work; other questions get word search."


class BudgetExhausted(EmbedError):
    user_message = "Live meaning search has used up its credits. Prepared questions still work; other questions get word search."


class StandInForbidden(EmbedError):
    user_message = "Stand-in embeddings are not allowed in submission mode."


# ---------------------------------------------------------------- helpers
def submission_mode() -> bool:
    return os.environ.get("SUBMISSION_MODE", "0") == "1"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _api_ended() -> bool:
    end = datetime.fromisoformat(CONFIG["api_end_iso"])
    return datetime.now(timezone.utc) >= end


def log_call(record: dict) -> None:
    """Append one line per attempt. Never logs the API key or the text itself."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def standin_vector(text: str, dim: int = STANDIN_DIM) -> np.ndarray:
    """Signed hashing of lowercase word tokens (plus word bigrams). No AI."""
    toks = re.findall(r"[\w\u0900-\u0963\u0966-\u097F\u200c\u200d]+", text.lower())
    grams = toks + [a + "_" + b for a, b in zip(toks, toks[1:])]
    v = np.zeros(dim, dtype=np.float32)
    for g in grams:
        h = hashlib.sha1(g.encode("utf-8")).digest()
        idx = int.from_bytes(h[:4], "big") % dim
        sign = 1.0 if h[4] & 1 else -1.0
        v[idx] += sign
    n = np.linalg.norm(v)
    return v / n if n else v


# ---------------------------------------------------------------- real backend
def _call_param2_api(texts: list[str], kind: str, api_key: str, timeout_s: float):
    """Real Param 2 Embedding call (OpenAI-style endpoint, see config.json "param2" and NOTES.md).

    `kind` (query / document) is not sent: the organisers' notebook embeds both the same way, with no prefix.
    Returns (vectors, info) where info has the API's own token count and cost for the call log.
    Errors: 429 -> RateLimited; 5xx, timeouts, network -> ApiUnavailable (both retried by Embedder);
    budget exceeded -> BudgetExhausted; 401/403 -> NotConfigured; other 4xx -> EmbedError (not retried).
    """
    import httpx

    cfg = CONFIG["param2"]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
               "User-Agent": cfg["user_agent"]}       # Cloudflare refuses the default Python client name
    timeout = max(timeout_s, 5 + 0.25 * len(texts))     # a large batch takes longer (measured: 60 texts in 3.8 s)
    try:
        r = httpx.post(cfg["url"], headers=headers, json={"model": cfg["model"], "input": texts}, timeout=timeout)
    except httpx.TimeoutException as e:
        raise ApiUnavailable(f"timeout after {timeout:.0f} s") from e
    except httpx.HTTPError as e:
        raise ApiUnavailable(f"network error: {type(e).__name__}") from e
    msg = r.text[:300]
    if r.status_code == 429:
        raise RateLimited(f"HTTP 429: {msg}")
    if "budget" in msg.lower() and r.status_code >= 400:
        raise BudgetExhausted(f"HTTP {r.status_code}: {msg}")
    if r.status_code in (401, 403):
        raise NotConfigured(f"HTTP {r.status_code}: key refused or request blocked: {msg[:120]}")
    if r.status_code >= 500:
        raise ApiUnavailable(f"HTTP {r.status_code}: {msg}")
    if r.status_code != 200:
        raise EmbedError(f"HTTP {r.status_code}: {msg}")
    body = r.json()
    items = sorted(body.get("data") or [], key=lambda d: d["index"])
    if len(items) != len(texts):
        raise ApiUnavailable(f"API returned {len(items)} vectors for {len(texts)} texts")
    vec = np.asarray([d["embedding"] for d in items], dtype=np.float32)
    usage = body.get("usage") or {}
    info = {"tokens": usage.get("prompt_tokens", usage.get("total_tokens")), "cost": usage.get("cost"),
            "model": body.get("model"),
            "ratelimit_remaining": r.headers.get("X-Ratelimit-Team_member-Remaining-Requests")}
    return vec, info


# ---------------------------------------------------------------- embedder
class Embedder:
    def __init__(
        self,
        backend: Optional[str] = None,
        api_key: Optional[str] = None,
        transport: Optional[Callable[[list[str], str, str, float], np.ndarray]] = None,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.backend = backend or os.environ.get("EMBED_BACKEND") or CONFIG["embed_backend_default"]
        if self.backend not in (BACKEND_PARAM2, BACKEND_STANDIN):
            raise ValueError(f"unknown backend {self.backend!r}")
        if self.backend == BACKEND_STANDIN and submission_mode():
            raise StandInForbidden("hash_standin refused: SUBMISSION_MODE=1")
        self.api_key = api_key if api_key is not None else os.environ.get("BHARATGEN_API_KEY", "")
        self.transport = transport or _call_param2_api
        self.sleep = sleep
        self.retry = CONFIG["retry"]
        self.last_info: dict = {}

    @property
    def is_standin(self) -> bool:
        return self.backend == BACKEND_STANDIN

    def embed(self, texts: list[str], kind: str = "query") -> np.ndarray:
        """Return float32 array (len(texts), dim). kind: 'query' | 'document'."""
        if kind not in ("query", "document"):
            raise ValueError("kind must be 'query' or 'document'")
        if not texts:
            return np.zeros((0, 0), dtype=np.float32)
        chars = sum(len(t) for t in texts)
        base = {"backend": self.backend, "kind": kind, "n_texts": len(texts), "total_chars": chars}

        if self.backend == BACKEND_STANDIN:
            t0 = time.perf_counter()
            out = np.stack([standin_vector(t) for t in texts])
            log_call({**base, "ts": _now(), "attempt": 1, "status": "ok", "model_call": False,
                      "note": "stand-in (not an AI model, not Param 2)",
                      "latency_ms": round((time.perf_counter() - t0) * 1000, 2)})
            return out

        if _api_ended():
            log_call({**base, "ts": _now(), "attempt": 0, "status": "api_ended", "model_call": False})
            raise ApiEnded("API access ended (17 Dec 2026 6 pm IST)")
        if not self.api_key:
            log_call({**base, "ts": _now(), "attempt": 0, "status": "no_key", "model_call": False})
            raise NotConfigured("BHARATGEN_API_KEY is empty")

        last: Optional[Exception] = None
        for attempt in range(1, self.retry["max_attempts"] + 1):
            t0 = time.perf_counter()
            try:
                got = self.transport(texts, kind, self.api_key, self.retry["timeout_s"])
                out, info = got if isinstance(got, tuple) else (got, {})
                self.last_info = info                          # token count and cost of this call (scripts sum it)
                ms = round((time.perf_counter() - t0) * 1000, 2)
                log_call({**base, "ts": _now(), "attempt": attempt, "status": "ok",
                          "model_call": True, "latency_ms": ms, "dim": int(out.shape[1]),
                          **{k: v for k, v in info.items() if v is not None}})
                return np.asarray(out, dtype=np.float32)
            except (NotConfigured, ApiEnded, BudgetExhausted) as e:   # never retry these
                log_call({**base, "ts": _now(), "attempt": attempt, "status": type(e).__name__,
                          "model_call": True, "error": str(e)[:200]})
                raise
            except (RateLimited, ApiUnavailable, TimeoutError, ConnectionError) as e:
                last = e
                ms = round((time.perf_counter() - t0) * 1000, 2)
                log_call({**base, "ts": _now(), "attempt": attempt, "status": type(e).__name__,
                          "model_call": True, "latency_ms": ms})
                if attempt == self.retry["max_attempts"]:
                    break
                delay = min(self.retry["max_delay_s"], self.retry["base_delay_s"] * 2 ** (attempt - 1))
                self.sleep(delay * (0.5 + random.random() / 2))
            except EmbedError as e:                            # e.g. HTTP 400: a bug on our side, never retried
                log_call({**base, "ts": _now(), "attempt": attempt, "status": type(e).__name__,
                          "model_call": True, "error": str(e)[:200]})
                raise
        if isinstance(last, RateLimited):
            raise last
        raise ApiUnavailable(str(last))


def spent(log_path: Optional[Path] = None) -> dict:
    """Sum of the API's own reported cost and tokens over the call log (our calls only; the portal is the truth)."""
    p = Path(log_path or LOG_PATH)
    tot = {"calls": 0, "texts": 0, "tokens": 0, "cost": 0.0}
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("backend") == BACKEND_PARAM2 and r.get("status") == "ok":
                tot["calls"] += 1
                tot["texts"] += r.get("n_texts", 0)
                tot["tokens"] += r.get("tokens") or 0
                tot["cost"] += r.get("cost") or 0.0
    tot["cost"] = round(tot["cost"], 4)
    return tot
