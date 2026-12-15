"""'Not sure' gap: three tiers, tier calibration, crop/state filters and chips. Invented fixture rows, not data."""
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.param2 import Embedder
from app.search import Searcher, choose_tiers
from scripts.evalcore import calibration_rows, heldout_hit
from app.textutil import tokens

BASE = {"top_k_show": 3, "top_k_candidates": 20, "same_language_bonus": 0.0, "helpline": "1800-180-1551", "max_facets": 6}


def row(i, crop="Cotton", state="Maharashtra", answer=None, lang="en"):
    return {"id": f"r{i}", "question": f"q{i}", "answer": answer or f"advice{i} spray", "crop": crop, "state": state,
            "answer_lang": lang, "date": "2020-01-01", "district": "D"}


def searcher(corpus, cos, not_sure=None):
    v = np.zeros((len(corpus), 2), dtype=np.float32)
    for i, c in enumerate(cos):
        v[i] = [c, np.sqrt(max(1 - c * c, 0))]
    cfg = {**BASE, "not_sure": not_sure or {"min_top1_cosine": None}}
    return Searcher(corpus, v, {"backend": "hash_standin"}, Embedder(backend="hash_standin"), cfg), np.array([1.0, 0.0])


# ---- tiers
NS = {"min_top1_cosine": 0.80, "weak_min_top1_cosine": 0.70, "min_margin_top1_top3": None}

@pytest.mark.parametrize("top1,tier", [(0.80, "sure"), (0.95, "sure"), (0.7999, "weak"), (0.70, "weak"), (0.6999, "none"), (0.0, "none")])
def test_tier_boundaries(top1, tier):
    s, _ = searcher([row(0)], [0.5], NS)
    d = s.decide_not_sure(top1, None)
    assert d["tier"] == tier and d["not_sure"] == (tier == "none")


def test_uncalibrated_shows_cards():
    s, _ = searcher([row(0)], [0.5])
    assert s.decide_not_sure(0.01, None) == {"not_sure": False, "tier": "uncalibrated", "calibrated": False, "reason": None}


def test_no_weak_cutoff_means_two_tiers():
    s, _ = searcher([row(0)], [0.5], {"min_top1_cosine": 0.8, "weak_min_top1_cosine": None})
    assert s.decide_not_sure(0.79, None)["tier"] == "none"


def test_small_margin_demotes_sure_to_weak_never_to_none():
    s, _ = searcher([row(0)], [0.5], {**NS, "min_margin_top1_top3": 0.05})
    assert s.decide_not_sure(0.9, 0.01)["tier"] == "weak"
    assert s.decide_not_sure(0.9, 0.10)["tier"] == "sure"
    assert s.decide_not_sure(0.6, 0.01)["tier"] == "none"


# ---- choose_tiers (exact)
def test_choose_tiers_exact():
    rows = [(0.95, True)] * 9 + [(0.90, False)] + [(0.75, True)] * 3 + [(0.75, False)] * 2 + [(0.50, False)] * 5
    r = choose_tiers(rows, max_wrong_sure=0.10, max_wrong_weak=0.50, min_band=5)
    assert r["min_top1_cosine"] == 0.90       # >=0.90: 10 rows, 1 wrong = 10%; >=0.75 would be 3/15 = 20%
    assert r["weak_min_top1_cosine"] == 0.75  # [0.75,0.90): 5 rows, 2 wrong = 40%; [0.50,0.90) = 7/10 = 70%
    assert r["sure_wrong_rate"] == 0.1 and r["weak_wrong_rate"] == 0.4 and r["n"] == 20


def test_choose_tiers_lowest_cutoff_that_meets_the_rule():
    rows = [(0.95, True)] * 9 + [(0.90, False)] + [(0.75, True)] * 3      # >=0.75: 1/13 wrong = 7.7%
    assert choose_tiers(rows)["min_top1_cosine"] == 0.75


def test_choose_tiers_band_too_small_gives_no_weak_tier():
    rows = [(0.9, True)] * 10 + [(0.7, False)] * 2 + [(0.3, False)] * 5   # >=0.7: 2/12 wrong
    r = choose_tiers(rows, min_band=5)
    assert r["weak_min_top1_cosine"] == r["min_top1_cosine"] == 0.9


def test_choose_tiers_nothing_good_enough_answers_nothing():
    r = choose_tiers([(0.9, False), (0.8, False)])
    assert r["min_top1_cosine"] > 0.9 and r["sure_share"] == 0.0     # was 0.9 by rounding: top wrong row became "sure"


def test_choose_tiers_empty():
    assert choose_tiers([])["min_top1_cosine"] == 1.0


# ---- calibration labels
def test_calibration_rows_labels():
    res = {"top1": 0.8, "results": [{"crop": "Cotton", "question": "pink bollworm", "answer": "spray emamectin benzoate now"}]}
    mf = lambda q, l: res
    q = [{"question": "x", "lang": "en", "expect_crops": ["Cotton"], "expect_terms": ["bollworm"]},
         {"question": "y", "lang": "en", "expect_crops": ["Wheat"], "expect_terms": ["rust"]}]
    oos = [{"question": "z", "lang": "en"}]
    held = [{"question": "h", "answer_lang": "en", "crop": "Cotton", "answer": "spray emamectin benzoate"}]
    got = calibration_rows(q, oos, held, mf, tokens)
    assert [(ok, s) for _, ok, s in got] == [(True, "draft"), (False, "draft"), (False, "oos"), (True, "heldout")]


def test_heldout_hit_needs_same_crop():
    h = {"crop": "Wheat", "answer": "spray emamectin benzoate"}
    assert not heldout_hit({"crop": "Cotton", "answer": "spray emamectin benzoate"}, h, tokens)


# ---- filters and chips
def corpus6():
    return [row(0, "Cotton", "Maharashtra"), row(1, "Onion", "Maharashtra"), row(2, "Cotton", "Gujarat"),
            row(3, "Others", "Maharashtra"), row(4, "Onion", "Bihar"), row(5, "Wheat", "Bihar")]


def test_crop_filter_restricts_meaning_and_keeps_raw_top1():
    s, q = searcher(corpus6(), [.9, .8, .7, .6, .5, .4])
    m = s.meaning_search("x", "en", qvec=q, crop="Onion")
    assert [r["id"] for r in m["results"]] == ["r1", "r4"] and m["top1"] == pytest.approx(0.8)


def test_crop_and_state_filter_together():
    s, q = searcher(corpus6(), [.9, .8, .7, .6, .5, .4])
    assert [r["id"] for r in s.meaning_search("x", "en", qvec=q, crop="Onion", state="Bihar")["results"]] == ["r4"]


def test_unknown_filter_value_gives_empty_not_crash():
    s, q = searcher(corpus6(), [.9, .8, .7, .6, .5, .4])
    m = s.meaning_search("x", "en", qvec=q, crop="Mango")
    assert m["results"] == [] and m["top1"] == 0.0


def test_facets_from_unfiltered_candidates_without_others():
    s, q = searcher(corpus6(), [.9, .8, .7, .6, .5, .4])
    f = s.meaning_search("x", "en", qvec=q, crop="Onion")["facets"]
    assert [x["value"] for x in f["crop"]] == ["Cotton", "Onion", "Wheat"]        # 2,2,1; ties by name; no "Others"
    assert f["crop"][0]["n"] == 2 and f["state"][0] == {"value": "Maharashtra", "n": 3}


def test_word_search_filter():
    c = [row(0, "Cotton", answer="pink bollworm spray"), row(1, "Onion", answer="pink bollworm spray onion")]
    c[0]["question"] = c[1]["question"] = "pink bollworm"
    s, _ = searcher(c, [.5, .5])
    assert [r["id"] for r in s.word_search("pink bollworm", "en", 3, crop="Onion")] == ["r1"]


def test_filtered_search_reports_filter_and_tier():
    s, q = searcher(corpus6(), [.9, .8, .7, .6, .5, .4], NS)
    s.embedder.embed = lambda texts, kind: np.array([q])
    out = s.search("cotton pest", "en", crop="Onion")
    assert out["filter"] == {"crop": "Onion", "state": None} and out["tier"] == "sure" and out["facets"]["crop"]


def test_facets_skip_labels_without_letters():
    c = [row(0, "0"), row(1, "10702"), row(2, "Onion")]
    s, q = searcher(c, [.9, .8, .7])
    assert [x["value"] for x in s.meaning_search("x", "en", qvec=q)["facets"]["crop"]] == ["Onion"]


def test_api_ignores_unknown_filter_values(monkeypatch):
    import app.main as M
    s, q = searcher(corpus6(), [.9, .8, .7, .6, .5, .4])
    s.embedder.embed = lambda texts, kind: np.array([q])
    monkeypatch.setitem(M.state, "searcher", s)
    r = TestClient(M.app).post("/api/search", json={"q": "pest", "lang": "en", "crop": "<script>", "state": "Bihar"}).json()
    assert r["filter"] == {"crop": None, "state": "Bihar"} and {x["state"] for x in r["meaning"]} == {"Bihar"}
