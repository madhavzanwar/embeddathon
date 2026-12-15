import os
os.environ["EMBED_BACKEND"] = "hash_standin"
os.environ["VECTORS_DIR"] = "data/standin"
import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.skipif(not os.path.exists("data/standin/vectors_meta.json"), reason="stand-in vectors not built")


def client():
    from app.main import app
    return TestClient(app)


def test_status_flags_standin():
    s = client().get("/api/status").json()
    assert s["standin"] is True and s["helpline"] == "1800-180-1551"


def test_search_shape():
    r = client().post("/api/search", json={"q": "cotton pink bollworm control", "lang": "en"}).json()
    assert r["standin"] and len(r["meaning"]) == 3 and len(r["words"]) <= 3
    assert {"question", "answer", "crop", "district", "date", "answer_lang"} <= set(r["meaning"][0])


def test_bad_lang_and_empty():
    c = client()
    assert c.post("/api/search", json={"q": "wheat rust", "lang": "xx"}).json()["lang"] == "en"
    assert c.post("/api/search", json={"q": "  ", "lang": "en"}).json()["not_sure"] is True


def test_html_served():
    assert "Kisan" in client().get("/").text
