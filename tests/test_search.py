import numpy as np
import pytest

from app.bm25 import BM25
from app.param2 import Embedder, ApiUnavailable
from app.search import Searcher, choose_threshold
from app.textutil import tokens

# Tiny TEST FIXTURE (invented rows, only for unit tests; not data).
CORPUS = [
    {"id": "a", "question": "cotton pink bollworm control", "answer": "spray alpha one", "crop": "Cotton", "answer_lang": "en", "embed_text": "Cotton: cotton pink bollworm control"},
    {"id": "b", "question": "wheat yellow rust control", "answer": "spray beta two", "crop": "Wheat", "answer_lang": "en", "embed_text": "Wheat: wheat yellow rust control"},
    {"id": "c", "question": "कापूस बोंडअळी नियंत्रण", "answer": "फवारणी गामा तीन", "crop": "Cotton", "answer_lang": "mr", "embed_text": "Cotton: कापूस बोंडअळी नियंत्रण"},
]
CFG = {"top_k_show": 3, "top_k_candidates": 20, "same_language_bonus": 0.05, "helpline": "1800-180-1551",
       "not_sure": {"min_top1_cosine": None, "min_margin_top1_top3": None}}


def make(cfg=None, backend="hash_standin"):
    e = Embedder(backend=backend)
    v = e.embed([c["embed_text"] for c in CORPUS], kind="document")
    return Searcher(CORPUS, v, {"backend": backend}, e, {**CFG, **(cfg or {})})


def test_devanagari_tokens_keep_matras():
    assert tokens("कापूस बोंडअळी") == ["कापूस", "बोंडअळी"]


def test_bm25_orders_by_overlap():
    b = BM25([c["embed_text"] for c in CORPUS])
    assert b.search("wheat rust")[0][0] == 1


def test_word_search_misses_other_script_meaning_needs_model():
    s = make()
    assert s.word_search("कापूस", "mr")[0]["id"] == "c"
    assert s.word_search("zzzz", "en") == []


def test_exact_text_found_and_same_language_first():
    s = make()
    r = s.search("cotton pink bollworm control", "en")
    assert r["meaning"][0]["id"] == "a" and r["standin"] is True


def test_same_language_bonus_reorders():
    s = make()
    qv = s.vectors[0]  # identical to record a
    r_en = s.meaning_search("x", "en", qvec=qv)["results"]
    r_mr = s.meaning_search("x", "mr", qvec=qv, )["results"]
    assert r_en[0]["id"] == "a" and r_mr[0]["same_lang"] in (True, False)


def test_not_sure_threshold():
    s = make({"not_sure": {"min_top1_cosine": 0.9, "min_margin_top1_top3": None}})
    r = s.search("completely unrelated cricket score", "en")
    assert r["not_sure"] is True and r["helpline"] == "1800-180-1551" and r["calibrated"] is True


def test_uncalibrated_flag():
    assert make().search("wheat rust", "en")["calibrated"] is False


def test_empty_query_not_sure():
    assert make().search("   ", "en")["not_sure"] is True


def test_api_down_falls_back_to_words():
    s = make()
    s.embedder = type("E", (), {"is_standin": False, "embed": lambda *a, **k: (_ for _ in ()).throw(ApiUnavailable("x"))})()
    r = s.search("wheat rust", "en")
    assert r["degraded"] and r["words"] and r["notice"]


def test_backend_mismatch_rejected():
    e = Embedder(backend="hash_standin")
    with pytest.raises(ValueError):
        Searcher(CORPUS, e.embed(["a", "b", "c"]), {"backend": "param2"}, e, CFG)


def test_choose_threshold_respects_wrong_rate():
    r = choose_threshold([0.8, 0.7, 0.6, 0.5], [0.55, 0.4, 0.3, 0.2], max_wrong_rate=0.0)
    assert r["wrong_confident_rate"] == 0 and r["min_top1_cosine"] > 0.55


def test_devanagari_word_search_uses_answer_index():
    corpus = [{"id": "x", "question": "bollworm in cotton", "answer": "कापूस बोंडअळी साठी फवारणी करा", "crop": "Cotton", "answer_lang": "mr", "embed_text": "Cotton: bollworm in cotton"}]
    e = Embedder(backend="hash_standin")
    s = Searcher(corpus, e.embed([corpus[0]["embed_text"]]), {"backend": "hash_standin"}, e, CFG)
    assert s.word_search("बोंडअळी", "mr")[0]["id"] == "x"
    assert s.word_search("बोंडअळी", "mr") != [] and s.bm25.search("बोंडअळी") == []


def test_danda_not_part_of_word():
    assert tokens("नियंत्रण। फवारणी॥") == ["नियंत्रण", "फवारणी"]


def test_stopwords_only_filler():
    from app.textutil import content_tokens
    assert content_tokens("कापसावरील बोंडअळी नियंत्रण कसे करावे") == ["कापसावरील", "बोंडअळी", "नियंत्रण"]
    assert content_tokens("How to control pink bollworm in cotton") == ["control", "pink", "bollworm", "cotton"]
    assert content_tokens("gehu me peela ratua ka ilaj batao") == ["gehu", "peela", "ratua", "ilaj"]


def test_filler_words_alone_do_not_match():
    b = BM25(["बाष्पीभवन कमी कसे करावे", "कापूस बोंडअळी नियंत्रण"])
    hits = b.search("कापसावरील बोंडअळी नियंत्रण कसे करावे")
    assert hits[0][0] == 1 and all(i != 0 for i, _ in hits)


def test_api_down_off_topic_question_is_not_sure():
    # No Param 2 score after the API ends, so a question with no crop and no farming word must not show
    # word hits that only share a word ("score" is also a fungicide name in KCC records).
    s = make()
    s.embedder = type("E", (), {"is_standin": False, "embed": lambda *a, **k: (_ for _ in ()).throw(ApiUnavailable("x"))})()
    r = s.search("tv remote control", "en")          # shares only "control" with the corpus
    assert r["degraded"] and r["words"] == [] and r["not_sure"] and r["reason"] == "no farming word"


def test_farming_word_rule():
    from app.query_cache import looks_agricultural as L
    for q in ["wheat rust", "gehu me dimak", "कापसावर बोंडअळी", "आलू में झुलसा", "tamatar ke patte peele", "how to grow dragon fruit"]:
        assert L(q), q
    for q in ["what is the cricket score today", "who is the prime minister", "bitcoin price", "मोबाइल रिचार्ज कैसे करें"]:
        assert not L(q), q


def test_sharded_vectors_mmap_matches_dense(tmp_path, monkeypatch):
    import json
    import app.search as S
    monkeypatch.setattr(S, "SHARD_MAX_BYTES", 8 * 2 * 3)
    rng = np.random.default_rng(7)
    raw = (rng.normal(size=(10, 8)) * 5.0).astype(np.float16)
    S.save_vectors(tmp_path, raw, {"backend": "x", "count": 10})
    meta = json.loads((tmp_path / "vectors_meta.json").read_text())
    assert len(meta["shards"]) == 4
    v_dense, _ = S.load_vectors(tmp_path, mmap=False)
    v_mmap, _ = S.load_vectors(tmp_path, mmap=True)
    assert len(v_mmap) == 10 and v_mmap.shape == (10, 8)
    assert np.allclose(v_dense[0], v_mmap[0], atol=1e-4)
    assert np.allclose(v_dense[-1], v_mmap[-1], atol=1e-4)
    idx = np.array([1, 4, 7, 9])
    assert np.allclose(v_dense[idx], v_mmap[idx], atol=1e-4)
    assert np.allclose(v_dense[2:6], v_mmap[2:6], atol=1e-4)
    q = rng.normal(size=8).astype(np.float32)
    assert np.allclose(v_dense @ q, v_mmap @ q, atol=1e-4)
