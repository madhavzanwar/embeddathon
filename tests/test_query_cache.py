"""Prepared questions: after the API ends, a prepared question still gets a real meaning search from the vector
Param 2 made earlier; anything else gets word search + suggestions. Live is always tried first."""
import json
import re
from pathlib import Path

import numpy as np
import pytest

import app.param2 as P
from app.query_cache import QueryCache, key
from app.search import Searcher
from scripts import cache_queries as CQ

ROOT = Path(__file__).resolve().parents[1]
CORPUS = [
    {"id": "a", "crop": "Cotton", "question": "pink bollworm in cotton", "answer": "spray emamectin", "answer_lang": "en"},
    {"id": "b", "crop": "Tomato", "question": "wilt of tomato", "answer": "drench copper oxychloride", "answer_lang": "en"},
    {"id": "c", "crop": "Onion", "question": "thrips in onion", "answer": "spray fipronil", "answer_lang": "en"},
]


@pytest.fixture()
def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "LOG_PATH", tmp_path / "calls.jsonl")
    corpus = [dict(r, embed_text=f"{r['crop']}: {r['question']}", district="D", state="S", date="2020-01-01") for r in CORPUS]
    emb = P.Embedder(backend="hash_standin")
    vec = emb.embed([r["embed_text"] for r in corpus], kind="document")
    meta = {"backend": "hash_standin", "dim": int(vec.shape[1]), "count": 3}
    (tmp_path / "vectors_meta.json").write_text(json.dumps(meta))
    S = Searcher(corpus, vec, meta, emb, {**P.CONFIG, "not_sure": {"min_top1_cosine": None}})
    return S, tmp_path, meta


def ended(self, texts, kind):
    raise P.ApiEnded()


def test_key_is_exact_after_simple_cleanup():
    assert key("  Tomato   WILT? ") == key("tomato wilt") == key("“tomato wilt।”")
    assert key("tomato wilts") != key("tomato wilt")                 # nothing fuzzy


def test_builder_writes_files_and_dedupes(setup, monkeypatch):
    S, d, meta = setup
    assert CQ.main(["--standin", "--vec-dir", str(d)]) == 0
    m = json.loads((d / "query_cache_meta.json").read_text())
    rows = [json.loads(l) for l in (d / "query_cache_questions.jsonl").read_text().splitlines()]
    assert m["count"] == len(rows) == len({r["key"] for r in rows}) and m["dim"] == meta["dim"]
    assert m["by_source"]["prepared"] > 100 and rows[0]["source"] == "prepared"
    calls = [json.loads(l) for l in (d / "calls.jsonl").read_text().splitlines()]
    assert sum(c.get("n_texts", 0) for c in calls if c.get("kind") == "query") == len(rows)   # every text logged


def test_builder_reuses_vectors_of_unchanged_questions(setup):
    S, d, meta = setup
    assert CQ.main(["--standin", "--vec-dir", str(d)]) == 0
    first = np.load(d / "query_cache_vectors.npy")
    n_calls = len((d / "calls.jsonl").read_text().splitlines())
    assert CQ.main(["--standin", "--vec-dir", str(d)]) == 0          # nothing changed: no new calls
    assert len((d / "calls.jsonl").read_text().splitlines()) == n_calls
    assert np.array_equal(np.load(d / "query_cache_vectors.npy"), first)


def test_builder_refuses_backend_mismatch(setup):
    S, d, meta = setup
    (d / "vectors_meta.json").write_text(json.dumps({**meta, "backend": "param2"}))
    assert CQ.main(["--standin", "--vec-dir", str(d)]) == 2


def test_live_first_then_prepared_vector_gives_same_results(setup, monkeypatch):
    S, d, meta = setup
    CQ.main(["--standin", "--vec-dir", str(d)])
    S.query_cache = QueryCache.load(d, meta)
    live = S.search("tomato wilt", "en")
    assert live["query_source"] == "live" and not live["degraded"]
    monkeypatch.setattr(P.Embedder, "embed", ended)
    r = S.search("Tomato wilt?", "en")
    assert r["query_source"] == "prepared" and not r["degraded"] and "prepared in advance" in r["notice"]
    assert [x["id"] for x in r["meaning"]] == [x["id"] for x in live["meaning"]]
    assert r["top1"] == pytest.approx(live["top1"], abs=2e-3)            # float16 storage


def test_unprepared_question_gets_words_and_suggestions(setup, monkeypatch):
    S, d, meta = setup
    CQ.main(["--standin", "--vec-dir", str(d)])
    S.query_cache = QueryCache.load(d, meta)
    monkeypatch.setattr(P.Embedder, "embed", ended)
    r = S.search("a question nobody prepared about thrips", "en")          # names no crop: nothing to borrow
    assert r["degraded"] and r["meaning"] == [] and r["words"]
    assert r["suggestions"] and "thrips in onion" in r["suggestions"][:3]   # word overlap first


def test_stand_in_refusal_never_uses_cache(setup, monkeypatch):
    S, d, meta = setup
    CQ.main(["--standin", "--vec-dir", str(d)])
    S.query_cache = QueryCache.load(d, meta)
    def refuse(self, texts, kind):
        raise P.StandInForbidden()
    monkeypatch.setattr(P.Embedder, "embed", refuse)
    r = S.search("tomato wilt", "en")
    assert r["degraded"] and r["meaning"] == [] and "suggestions" not in r


def test_load_refuses_other_backend_or_size(setup):
    S, d, meta = setup
    CQ.main(["--standin", "--vec-dir", str(d)])
    with pytest.raises(ValueError, match="dim"):
        QueryCache.load(d, {**meta, "dim": 1024})
    with pytest.raises(ValueError, match="backend"):
        QueryCache.load(d, {**meta, "backend": "param2"})
    assert QueryCache.load(d / "nothing", meta) is None


def test_ui_examples_are_prepared():
    js = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
    block = js[js.index("const EXAMPLES"): js.index("};", js.index("const EXAMPLES"))]
    examples = re.findall(r'"([^"]+)"', block)
    prepared = {key(json.loads(l)["question"]) for l in (ROOT / "data" / "prepared_questions.jsonl").read_text(encoding="utf-8").splitlines()}
    assert len(examples) == 6 and all(key(e) in prepared for e in examples)


def test_off_topic_questions_are_never_suggested_and_filler_does_not_rank(setup, monkeypatch):
    S, d, meta = setup
    CQ.main(["--standin", "--vec-dir", str(d)])
    S.query_cache = QueryCache.load(d, meta)
    oos = {key(json.loads(l)["question"]) for l in (ROOT / "eval" / "oos_questions.jsonl").read_text(encoding="utf-8").splitlines()}
    assert {r["source"] for r in S.query_cache.rows if r["key"] in oos} == {"oos"}
    for lang in ("mr", "hi", "en"):
        assert not {key(x) for x in S.query_cache.suggestions(lang, "आज काय आहे how to what", n=200)} & oos
    top = S.query_cache.suggestions("mr", "कापसावर मावा आला आहे काय करू", n=1)[0]
    assert "मावा" in top                                                # content word wins, not "आहे"/"काय"


def test_notice_codes_and_translations(setup, monkeypatch):
    """UI request b: every notice carries a code, and app.js has Marathi and Hindi text for every code."""
    S, d, meta = setup
    CQ.main(["--standin", "--vec-dir", str(d)])
    S.query_cache = QueryCache.load(d, meta)
    monkeypatch.setattr(P.Embedder, "embed", ended)
    assert S.search("tomato wilt", "en")["notice_code"] == "Prepared"
    assert S.search("nobody prepared this", "en")["notice_code"] == "ApiEnded"
    codes = {c.__name__ for c in P.EmbedError.__subclasses__()} - {"StandInForbidden"} | {"Prepared", "Saved"}
    js = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
    for lang in ("mr", "hi"):
        line = js[js.index(f"  {lang}: {{"):]
        line = line[line.index("codes:{"): line.index("}}")]
        assert codes <= set(re.findall(r"(\w+):(?:d|\(\))=>", line)), lang


# ---- closest prepared question (after the API ends; rules only)
from app.query_cache import _same_word, split_words  # noqa: E402


def small_cache(questions):
    rows = [{"key": key(q), "question": q, "lang": lang, "source": src} for q, lang, src in questions]
    return QueryCache(rows, np.eye(len(rows), 4, dtype=np.float32), {"created": "2026-12-16T00:00:00"})


QS = [("कांदा पिकावर करपा रोग नियंत्रण कसे करावे", "mr", "generated"),
      ("टोमॅटो पिकावर करपा रोग नियंत्रण कसे करावे", "mr", "generated"),
      ("how to control thrips in onion", "en", "generated"),
      ("PM Kisan installment status", "en", "prepared"),
      ("आज क्रिकेट सामन्याचा स्कोअर काय आहे", "mr", "oos")]


def test_word_rules():
    assert _same_word("कांद्यावर", "कांदा") and _same_word("उसा", "उसाला") and _same_word("tomato", "tomatoes")
    assert _same_word("controlling", "control")
    assert not _same_word("apply", "apple")                       # English needs a long common start
    assert split_words("कापसावरील गुलाबी बोंडअळी")[0] == frozenset({"Cotton (Kapas)"})
    assert split_words("how to apply for pm kisan")[0] == frozenset()


def test_closest_needs_the_same_crop_and_a_problem_word():
    c = small_cache(QS)
    assert c.closest("टोमॅटोवर करपा रोग आला आहे", "mr")[0]["question"].startswith("टोमॅटो")   # not the onion one
    assert c.closest("my onion crop has thrips", "en")[0]["question"] == "how to control thrips in onion"
    assert c.closest("onion storage tips", "en") is None              # same crop, no problem word in common
    assert c.closest("कांदा उपाय सांगा", "mr") is None                 # only generic words besides the crop
    assert c.closest("how to control thrips in onion", "hi") is None  # other language


def test_closest_never_uses_off_topic_questions():
    c = small_cache(QS)
    assert c.closest("क्रिकेट सामन्याचा स्कोअर", "mr") is None


def test_similar_question_is_used_and_named(setup, monkeypatch):
    S, d, meta = setup
    q = "how to control thrips in onion"
    v = S.embedder.embed([q], kind="query")
    S.query_cache = QueryCache([{"key": key(q), "question": q, "lang": "en", "source": "generated"}], v,
                               {"created": "2026-12-16T10:00:00", "query_wording": S.query_wording})
    monkeypatch.setattr(P.Embedder, "embed", ended)
    r = S.search("my onion has thrips, what to do", "en")
    assert r["query_source"] == "similar" and r["notice_code"] == "Similar" and r["notice_question"] == q
    assert r["meaning"] and r["meaning"][0]["id"] == "c" and q in r["notice"]
    r2 = S.search("my tomato has thrips", "en")                       # other crop: no borrowing
    assert r2["degraded"] and r2["notice_code"] == "ApiEnded" and not r2["meaning"]


def test_similar_notice_is_translated():
    js = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
    assert js.count("Similar:(d,q)=>") == 2 and "tr(last.notice_date, last.notice_question)" in js


def test_saved_vectors_with_other_wording_are_never_used(setup, monkeypatch):
    S, d, meta = setup
    q = "how to control thrips in onion"
    v = S.embedder.embed([q], kind="query")
    other = "as_typed" if S.query_wording != "as_typed" else "crop_prefix_v1"
    S.query_cache = QueryCache([{"key": key(q), "question": q, "lang": "en", "source": "generated"}], v,
                               {"created": "2026-12-16T10:00:00", "query_wording": other})
    monkeypatch.setattr(P.Embedder, "embed", ended)
    r = S.search(q, "en")
    assert r.get("query_source") != "prepared" and r["degraded"]
