"""USP 2 tests: consensus grouping, ranking maths, dose chip, recency. Invented fixture rows, not data."""
import numpy as np
import pytest

from app.consensus import advice_tokens, group_candidates, has_dose, rank_groups
from app.param2 import Embedder
from app.search import Searcher

CC = {"enabled": True, "max_gap_from_top1": 0.10, "min_jaccard": 0.35, "bonus_per_member": 0.01, "member_bonus_cap": 4,
      "recency_bonus_max": 0.02, "recency_from_year": 2015, "recency_span_years": 8, "max_members_shown": 5}
CFG = {"top_k_show": 3, "top_k_candidates": 20, "same_language_bonus": 0.05, "helpline": "1800-180-1551",
       "not_sure": {"min_top1_cosine": None, "min_margin_top1_top3": None}, "consensus": CC}


def row(i, answer, lang="en", date="2020-01-01"):
    return {"id": f"r{i}", "question": f"q{i}", "answer": answer, "crop": "Cotton", "answer_lang": lang, "date": date}


# ---- advice words and dose chip
def test_advice_tokens_ignore_numbers_units_and_generic_verbs():
    a = advice_tokens("Spray Emamectin benzoate 5 SG 4 gm per 10 litre water")
    b = advice_tokens("spray emamectin benzoate 5sg @ 5 gram in 10 liter water")
    assert a == b == {"emamectin", "benzoate"}


def test_advice_tokens_devanagari():
    assert advice_tokens("इमामेक्टिन बेंजोएट 4 ग्राम प्रति 10 लीटर पानी में घोलकर छिड़काव करें") >= {"इमामेक्टिन", "बेंजोएट"}
    assert not ({"ग्राम", "लीटर", "पानी", "छिड़काव"} & advice_tokens("इमामेक्टिन 4 ग्राम 10 लीटर पानी छिड़काव"))


@pytest.mark.parametrize("text,expect", [
    ("spray 2 ml per litre", True), ("use 2.5ml/l", True), ("apply 25 kg urea", True), ("copper oxychloride 0.3%", True),
    ("३० मिली प्रति १० लिटर", True), ("4 ग्राम 10 लीटर", True), ("२५ किलो युरिया", True),
    ("contact KVK", False), ("sow in 2019 season", False), ("call 1800-180-1551", False), ("variety GW 322", False),
])
def test_dose_detection(text, expect):
    assert has_dose(text) is expect


@pytest.mark.parametrize("text,expect", [
    ("सोयाबीन पिकातील शेंग पोखरणारी अळी नियंत्रणासाठी - फ्लुबेंडामाइन 6 ग्रॅम", {"फ्लुबेंडामाइन"}),
    ("कांदा पिकावरील करपा नियंत्रण :- मॅंकोझेब ३० ग्रॅम", {"मॅंकोझेब"}),
    ("कपास में रस चूसक कीट नियंत्रण के लिए ऐसीटामेप्रीड 4 ग्राम", {"ऐसीटामेप्रीड"}),
    ("For control of stem borer spray chlorpyriphos 2 ml", {"chlorpyriphos"}),
])
def test_problem_description_is_cut_before_comparing(text, expect):
    assert advice_tokens(text) == expect


def test_no_cut_when_dose_comes_before_marker():
    assert "ऐसीटामेप्रीड" in advice_tokens("ऐसीटामेप्रीड 4 ग्राम प्रति एकड़ के लिए छिड़काव करें")


def test_same_problem_different_chemicals_do_not_group():   # the bug found on real data, 15 Dec
    corpus = [row(0, "सोयाबीन पिकातील शेंग पोखरणारी अळी नियंत्रणासाठी - फ्लुबेंडामाइन 20 % डब्ल्यू.जी. - 6 ग्रॅम", "mr"),
              row(1, "सोयाबीन पिकातील शेंगा पोखरणारी अळी नियंत्रणासाठी - क्लोरअॅनट्रानिलीप्रोल 15.8% ईसी- 5 मिली", "mr")]
    assert len(group_candidates([(0, .9), (1, .9)], corpus, 0.35)) == 2


def test_different_crop_labels_do_not_group():
    a, b = row(0, "spray emamectin benzoate"), row(1, "spray emamectin benzoate")
    b["crop"] = "Maize"
    assert len(group_candidates([(0, .9), (1, .9)], [a, b], 0.35)) == 2


# ---- grouping
def test_same_advice_groups_different_advice_splits():
    corpus = [row(0, "spray emamectin benzoate 4 gm"), row(1, "Emamectin benzoate 5 gm per 10 litre spray"),
              row(2, "spray profenofos 2 ml")]
    g = group_candidates([(0, .9), (1, .88), (2, .87)], corpus, 0.35)
    assert [[i for i, _ in x] for x in g] == [[0, 1], [2]]


def test_groups_never_mix_languages():
    corpus = [row(0, "spray emamectin benzoate"), row(1, "spray emamectin benzoate", lang="hi")]
    assert len(group_candidates([(0, .9), (1, .9)], corpus, 0.35)) == 2


def test_empty_advice_never_groups():
    corpus = [row(0, "spray 2 ml per litre water"), row(1, "spray 3 ml per litre water")]   # no advice word at all
    assert len(group_candidates([(0, .9), (1, .9)], corpus, 0.35)) == 2


def test_group_head_is_best_cosine_member():
    corpus = [row(0, "neem oil spray"), row(1, "neem oil 5 ml spray")]
    g = group_candidates([(0, .9), (1, .8)], corpus, 0.35)
    assert g[0][0] == (0, .9)


# ---- ranking maths (exact)
def test_rank_score_exact():
    cfg = {"same_language_bonus": 0.05, "consensus": CC}
    corpus = [row(0, "a", date="2023-05-01"), row(1, "a", date="2015-01-01"), row(2, "a", date="2019-01-01")]
    (score, _), = rank_groups([[(0, .8), (1, .7), (2, .7)]], corpus, "en", cfg)
    # 0.8 + 0.05 (same lang) + 2 extra members * 0.01 + recency (2023-2015)/8 = 1.0 * 0.02
    assert score == pytest.approx(0.8 + 0.05 + 0.02 + 0.02)


def test_member_bonus_capped_and_recency_clamped():
    cfg = {"same_language_bonus": 0.0, "consensus": CC}
    corpus = [row(i, "a", date="2010-01-01") for i in range(10)]
    (score, _), = rank_groups([[(i, .5) for i in range(10)]], corpus, "en", cfg)
    assert score == pytest.approx(0.5 + 4 * 0.01 + 0.0)   # cap 4 members, recency below 2015 -> 0


def test_missing_date_does_not_crash():
    cfg = {"same_language_bonus": 0.0, "consensus": CC}
    r = row(0, "a"); r["date"] = None
    assert rank_groups([[(0, .5)]], [r], "en", cfg)[0][0] == pytest.approx(0.5)


def test_consensus_can_outrank_a_lone_slightly_better_match():
    cfg = {"same_language_bonus": 0.0, "consensus": CC}
    corpus = [row(0, "x", date="2018-01-01")] + [row(i, "y", date="2018-01-01") for i in range(1, 5)]
    ranked = rank_groups([[(0, .80)], [(i, .78) for i in range(1, 5)]], corpus, "en", cfg)
    assert ranked[0][1][0][0] == 1        # 0.78 + 3*0.01 = 0.81 > 0.80


# ---- through the Searcher (controlled vectors, no embedding of the query)
def searcher(corpus, cos_by_row, cfg=CFG):
    v = np.zeros((len(corpus), 2), dtype=np.float32)
    for i, c in enumerate(cos_by_row):
        v[i] = [c, np.sqrt(max(1 - c * c, 0))]          # unit rows: cosine with [1,0] is exactly c
    return Searcher(corpus, v, {"backend": "hash_standin"}, Embedder(backend="hash_standin"), cfg), np.array([1.0, 0.0])


def test_searcher_groups_and_reports_size_years_members():
    corpus = [row(0, "spray emamectin benzoate 4 gm", date="2019-02-01"),
              row(1, "emamectin benzoate 5 gm spray", date="2021-07-01"),
              row(2, "spray profenofos 2 ml"), row(3, "use pheromone traps")]
    s, q = searcher(corpus, [.90, .88, .86, .50])
    out = s.meaning_search("x", "en", qvec=q)
    r = out["results"]
    assert [x["id"] for x in r] == ["r0", "r2", "r3"]   # far row r3 still shown (alone) so 3 cards stay
    assert r[0]["group_size"] == 2 and r[0]["group_years"] == ["2019", "2021"] and r[0]["has_dose"]
    assert r[0]["members"][0]["date"] == "2021-07-01"
    assert r[2]["group_size"] == 1 and not r[2]["has_dose"]
    assert out["top1"] == pytest.approx(0.90)


def test_far_candidate_never_joins_a_group():
    corpus = [row(0, "spray emamectin benzoate"), row(1, "spray emamectin benzoate 4 gm")]
    s, q = searcher(corpus, [.90, .60])                  # same advice, but 0.30 below the best
    r = s.meaning_search("x", "en", qvec=q)["results"]
    assert [x["group_size"] for x in r] == [1, 1]


def test_far_exact_duplicate_answer_joins_instead_of_second_card():   # seen in the 15 Dec screenshot
    corpus = [row(0, "Spray mancozeb 30 g / 15 L."), row(1, "spray mancozeb 30 g/15 l"), row(2, "neem oil")]
    s, q = searcher(corpus, [.90, .60, .55])
    r = s.meaning_search("x", "en", qvec=q)["results"]
    assert [x["id"] for x in r] == ["r0", "r2"] and r[0]["group_size"] == 2


def test_disabled_gives_old_behaviour():
    corpus = [row(0, "spray emamectin benzoate"), row(1, "emamectin benzoate spray 4 gm"), row(2, "neem oil")]
    s, q = searcher(corpus, [.9, .88, .87], {**CFG, "consensus": {**CC, "enabled": False}})
    r = s.meaning_search("x", "en", qvec=q)["results"]
    assert len(r) == 3 and all(x["group_size"] == 1 for x in r)
