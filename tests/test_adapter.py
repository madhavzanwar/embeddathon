import json
import numpy as np
import pytest

from app import param2
from app.param2 import (Embedder, ApiEnded, ApiUnavailable, NotConfigured, RateLimited,
                        StandInForbidden, standin_vector)


@pytest.fixture(autouse=True)
def _log(tmp_path, monkeypatch):
    monkeypatch.setattr(param2, "LOG_PATH", tmp_path / "calls.jsonl")
    monkeypatch.delenv("SUBMISSION_MODE", raising=False)
    return tmp_path / "calls.jsonl"


def lines(p):
    return [json.loads(x) for x in p.read_text().splitlines()]


def test_standin_deterministic_and_unit():
    a, b = standin_vector("गेहूं में कीड़े"), standin_vector("गेहूं में कीड़े")
    assert np.array_equal(a, b) and abs(np.linalg.norm(a) - 1) < 1e-5


def test_standin_logged_as_not_model_call(_log):
    Embedder(backend="hash_standin").embed(["hello"])
    rec = lines(_log)[0]
    assert rec["model_call"] is False and rec["backend"] == "hash_standin"
    assert "hello" not in json.dumps(rec)        # text never logged


def test_submission_mode_refuses_standin(monkeypatch):
    monkeypatch.setenv("SUBMISSION_MODE", "1")
    with pytest.raises(StandInForbidden):
        Embedder(backend="hash_standin")


def test_real_backend_without_key():
    with pytest.raises(NotConfigured):
        Embedder(backend="param2", api_key="").embed(["x"])


def test_real_backend_format_is_todo():
    with pytest.raises(NotConfigured):
        Embedder(backend="param2", api_key="k").embed(["x"])


def test_retry_then_success(_log):
    calls = {"n": 0}

    def flaky(texts, kind, key, timeout):
        calls["n"] += 1
        if calls["n"] < 3:
            raise RateLimited("429")
        return np.ones((len(texts), 4), dtype=np.float32)

    slept = []
    out = Embedder(backend="param2", api_key="k", transport=flaky, sleep=slept.append).embed(["a", "b"])
    assert out.shape == (2, 4) and len(slept) == 2
    recs = lines(_log)
    assert [r["status"] for r in recs] == ["RateLimited", "RateLimited", "ok"]
    assert all(r["model_call"] for r in recs)


def test_gives_up(_log):
    def down(*a):
        raise ConnectionError("x")
    with pytest.raises(ApiUnavailable):
        Embedder(backend="param2", api_key="k", transport=down, sleep=lambda s: None).embed(["a"])
    assert len(lines(_log)) == 4


def test_api_ended(monkeypatch):
    monkeypatch.setattr(param2, "_api_ended", lambda: True)
    with pytest.raises(ApiEnded):
        Embedder(backend="param2", api_key="k", transport=lambda *a: None).embed(["a"])


def test_key_not_logged(_log):
    Embedder(backend="param2", api_key="SECRET123",
             transport=lambda t, k, key, to: np.ones((len(t), 2))).embed(["a"])
    assert "SECRET123" not in _log.read_text()
