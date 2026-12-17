"""17 Dec changes: query wording "crop: question" and rank fusion (no model besides the logged Param 2 call)."""
import numpy as np

from app import param2 as P
from app.search import Searcher, query_text, query_wording

ON = {**P.CONFIG, "query_crop_prefix": True}
OFF = {**P.CONFIG, "query_crop_prefix": False}


def test_query_text_adds_one_crop_only():
    assert query_text("pink bollworm in cotton", ON) == "Cotton (Kapas): pink bollworm in cotton"
    assert query_text("कापसावरील गुलाबी बोंडअळी", ON).startswith("Cotton (Kapas): ")
    assert query_text("cricket score today", ON) == "cricket score today"            # no crop: unchanged
    assert query_text("cotton and onion prices", ON) == "cotton and onion prices"    # two crops: unchanged
    assert query_text("pink bollworm in cotton", OFF) == "pink bollworm in cotton"
    assert query_wording(ON) == "crop_prefix_v1" and query_wording(OFF) == "as_typed"


CORPUS = [
    {"id": "a", "crop": "Cotton", "question": "pink bollworm in cotton", "answer": "spray emamectin benzoate", "answer_lang": "en"},
    {"id": "b", "crop": "Cotton", "question": "red leaves of cotton", "answer": "apply magnesium sulphate", "answer_lang": "en"},
    {"id": "c", "crop": "Onion", "question": "thrips in onion", "answer": "spray fipronil", "answer_lang": "en"},
    {"id": "d", "crop": "Tomato", "question": "wilt of tomato", "answer": "drench copper oxychloride", "answer_lang": "en"},
]


def _searcher(fusion: bool, tmp_path, monkeypatch):
    monkeypatch.setattr(P, "LOG_PATH", tmp_path / "calls.jsonl")
    corpus = [dict(r, embed_text=f"{r['crop']}: {r['question']}", district="D", state="S", date="2020-01-01") for r in CORPUS]
    vec = np.eye(4, dtype=np.float32)
    cfg = {**P.CONFIG, "rank_fusion": {"enabled": fusion, "k": 60}, "not_sure": {"min_top1_cosine": None}}
    return Searcher(corpus, vec, {"backend": "hash_standin", "dim": 4, "count": 4}, None, cfg)


def test_fusion_lifts_a_result_found_by_both_methods(tmp_path, monkeypatch):
    # meaning ranks b first (vector), words rank a first ("bollworm"); a is also 2nd by meaning -> fusion puts a first
    q = np.array([0.7, 0.9, 0.0, 0.0], dtype=np.float32)
    plain = _searcher(False, tmp_path, monkeypatch).meaning_search("pink bollworm", "en", qvec=q)
    fused = _searcher(True, tmp_path, monkeypatch).meaning_search("pink bollworm", "en", qvec=q)
    assert plain["results"][0]["id"] == "b"
    assert fused["results"][0]["id"] == "a"
    assert plain["top1"] == fused["top1"]                 # "not sure" uses the same best cosine either way


def test_fusion_never_repeats_the_same_answer(tmp_path, monkeypatch):
    q = np.array([1.0, 0.1, 0.1, 0.1], dtype=np.float32)
    r = _searcher(True, tmp_path, monkeypatch).meaning_search("pink bollworm cotton", "en", qvec=q)["results"]
    assert len({x["id"] for x in r}) == len(r)
