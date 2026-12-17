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
    # These tests check the live-API code path, so they pin the clock to "before the API end time".
    # Without this they all fail after 17 Dec 2026, 6 pm IST. test_api_ended sets it back to True.
    monkeypatch.setattr(param2, "_api_ended", lambda: False)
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


# ---- real backend, against a fake server (tests never reach the network: tests/conftest.py)
class FakeResp:
    def __init__(self, status, body=None, text=None, headers=None):
        self.status_code, self._body = status, body
        self.text = text if text is not None else json.dumps(body)
        self.headers = headers or {}

    def json(self):
        return self._body


def fake_post(monkeypatch, resp, seen=None):
    import httpx

    def post(url, headers=None, json=None, timeout=None):
        if seen is not None:
            seen.update(url=url, headers=headers, json=json, timeout=timeout)
        if isinstance(resp, Exception):
            raise resp
        return resp(json) if callable(resp) else resp
    monkeypatch.setattr(httpx, "post", post)


def ok_body(req):
    n = len(req["input"])
    data = [{"object": "embedding", "index": i, "embedding": [float(i + 1)] * 4} for i in reversed(range(n))]
    return FakeResp(200, {"model": "param2-embedding", "object": "list", "data": data,
                          "usage": {"prompt_tokens": 7 * n, "total_tokens": 7 * n, "cost": 0.0007 * n}},
                    headers={"X-Ratelimit-Team_member-Remaining-Requests": "500"})


def test_real_backend_request_format_and_order(monkeypatch, _log):
    seen = {}
    fake_post(monkeypatch, ok_body, seen)
    v = Embedder(backend="param2", api_key="k").embed(["a", "b", "c"], kind="document")
    assert seen["url"] == param2.CONFIG["param2"]["url"]
    assert seen["json"] == {"model": "param2-embedding", "input": ["a", "b", "c"]}      # no prefix, kind not sent
    assert seen["headers"]["Authorization"] == "Bearer k" and seen["headers"]["User-Agent"].startswith("kisan-sawal")
    assert v[:, 0].tolist() == [1.0, 2.0, 3.0]                                           # sorted by index
    rec = lines(_log)[-1]
    assert rec["status"] == "ok" and rec["tokens"] == 21 and rec["cost"] == pytest.approx(0.0021)
    assert rec["ratelimit_remaining"] == "500" and "input" not in rec and "texts" not in rec   # never the text
    assert param2.spent(_log)["tokens"] == 21


@pytest.mark.parametrize("resp,err,attempts", [
    (FakeResp(429, text="rate limited"), RateLimited, 4),
    (FakeResp(503, text="down"), ApiUnavailable, 4),
    (FakeResp(400, text='{"error":{"message":"Budget has been exceeded! Current cost: 100.1"}}'), param2.BudgetExhausted, 1),
    (FakeResp(401, text="Authentication Error"), NotConfigured, 1),
    (FakeResp(403, text="error code: 1010"), NotConfigured, 1),
    (FakeResp(400, text="bad input"), param2.EmbedError, 1),
])
def test_real_backend_error_mapping(monkeypatch, _log, resp, err, attempts):
    fake_post(monkeypatch, resp)
    with pytest.raises(err):
        Embedder(backend="param2", api_key="k", sleep=lambda s: None).embed(["x"])
    recs = lines(_log)
    assert len(recs) == attempts and all(r["model_call"] for r in recs)                # every attempt logged


def test_real_backend_timeout_is_unavailable(monkeypatch, _log):
    import httpx
    fake_post(monkeypatch, httpx.ReadTimeout("slow"))
    with pytest.raises(ApiUnavailable):
        Embedder(backend="param2", api_key="k", sleep=lambda s: None).embed(["x"])


def test_wrong_vector_count_is_refused(monkeypatch, _log):
    fake_post(monkeypatch, FakeResp(200, {"data": [{"index": 0, "embedding": [1.0]}], "usage": {}}))
    with pytest.raises(ApiUnavailable):
        Embedder(backend="param2", api_key="k", sleep=lambda s: None).embed(["x", "y"])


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
