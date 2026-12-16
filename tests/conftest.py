"""Tests never reach the network. The session's proxy adds the real Param 2 key to any request to the API host,
so an accidental real call in a test would spend real budget (it happened once, 16 Dec: one 1-word call)."""
import pytest


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    import httpx

    def refuse(*a, **k):
        raise AssertionError("a test tried to reach the network (httpx.post): use a fake")
    monkeypatch.setattr(httpx, "post", refuse)
    import urllib.request
    monkeypatch.setattr(urllib.request, "urlopen", refuse)
