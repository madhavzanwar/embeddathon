"""USP 3 tests: selection, greedy grouping (exact), labels. Invented fixture rows, not data."""
from collections import Counter

import numpy as np

from app.themes import doc_freq, group, label_words, select, themes


def vec(deg):
    a = np.deg2rad(deg)
    return [np.cos(a), np.sin(a)]


def test_group_exact_on_angles():
    # cos >= 0.95 <=> angle <= ~18.2 deg. Rows 0-3 within 10 deg of each other; 4-5 near 90 deg; 6 alone.
    v = np.array([vec(0), vec(5), vec(10), vec(3), vec(90), vec(95), vec(200)])
    g = group(v, tau=0.95, min_size=2)
    assert [sorted(x) for x in g] == [[0, 1, 2, 3], [4, 5]]
    assert g[0][0] == 0                           # all four have 4 neighbours: tie -> lowest index


def test_group_min_size_and_empty():
    v = np.array([vec(0), vec(90), vec(180)])
    assert group(v, 0.95, 2) == [] and group(np.zeros((0, 2)), 0.9, 2) == []


def test_group_deterministic_and_block_independent():
    rng = np.random.default_rng(0)
    v = rng.normal(size=(300, 8))
    assert group(v, 0.5, 3) == group(v, 0.5, 3, block=7)


def test_group_rows_assigned_once():
    rng = np.random.default_rng(1)
    v = rng.normal(size=(200, 4))
    flat = [i for g in group(v, 0.6, 2) for i in g]
    assert len(flat) == len(set(flat))


def row(i, state="Maharashtra", district="Nashik", date="2020-10-01", crop="Onion", q="onion blight spray"):
    return {"id": f"r{i}", "question": q, "answer": "a", "state": state, "district": district, "date": date, "crop": crop}


def test_select_filters():
    c = [row(0), row(1, district="Pune"), row(2, date="2019-01-01"), row(3, crop="Wheat"), row(4, state="Bihar")]
    assert select(c, "Maharashtra").tolist() == [0, 1, 2, 3]
    assert select(c, "Maharashtra", district="Nashik", year="2020", crop="Onion").tolist() == [0]


def test_label_words_prefers_distinctive():
    corpus_q = ["onion purple blotch spray"] * 3 + ["wheat spray urea"] * 20 + ["onion thrips spray"] * 2
    df = Counter(t for s in corpus_q for t in set(s.split()))
    w = label_words(["onion purple blotch spray"] * 3, df, len(corpus_q))
    assert w[:2] == ["blotch", "purple"] and "spray" not in w[:2]


def test_themes_output_shape_and_counts():
    c = [row(i, q="onion purple blotch spray") for i in range(4)] + [row(10 + i, q="cotton pink bollworm", crop="Cotton") for i in range(3)]
    v = np.array([vec(i) for i in range(4)] + [vec(90 + i) for i in range(3)])
    t = themes(c, v, select(c, "Maharashtra"), 0.95, 2, doc_freq(c))
    assert t["n_selected"] == 7 and t["n_grouped"] == 7 and [x["size"] for x in t["themes"]] == [4, 3]
    assert t["themes"][0]["crop"] == "Onion" and t["themes"][1]["crop"] == "Cotton" and t["themes"][1]["share"] == round(3 / 7, 3)
    assert t["themes"][0]["years"] == ["2020", "2020"] and t["themes"][0]["top_months"] == ["10"]


def test_call_counts_normalise_like_cleaner():
    import pandas as pd
    from scripts.aggregate_calls import count_frames
    f1 = pd.DataFrame({"StateName": ["MAHARASHTRA", "MAHARASHTRA"], "DistrictName": ["NASIK", "NASIK"], "Crop": ["Onion", "Onion"],
                       "QueryType": ["\tPlant Protection\t", "Plant Protection"], "year": [2020, 2020], "month": [10, 10]})
    f2 = pd.DataFrame({"StateName": ["BIHAR", None], "DistrictName": ["PATNA", "X"], "Crop": ["Wheat", "Wheat"],
                       "QueryType": ["Seeds", "Seeds"], "year": [2019, None], "month": [1, 1]})
    c = count_frames([f1, f2])
    assert c["month"] == {("Maharashtra", "Nasik", 2020, 10): 2, ("Bihar", "Patna", 2019, 1): 1}
    assert c["crop"] == {("Maharashtra", "Nasik", 2020, "Onion"): 2, ("Bihar", "Patna", 2019, "Wheat"): 1}
    assert c["query_type"][("Maharashtra", "Nasik", 2020, "Plant Protection")] == 2      # tabs trimmed, merged
    assert all(type(k[2]) is int for k in c["month"])


def test_tau_from_quantile():
    from app.themes import tau_from_quantile
    v = np.array([vec(0), vec(0), vec(90), vec(180)])      # pair cosines: 1, 0, -1, 0, -1, 0
    assert tau_from_quantile(v, 1.0) == 1.0 and tau_from_quantile(v, 0.0) == -1.0
    assert tau_from_quantile(v[:1], 0.99) == 1.0
    big = np.random.default_rng(0).normal(size=(3000, 5))
    assert tau_from_quantile(big, 0.99) == tau_from_quantile(big, 0.99)          # deterministic sample


def test_label_words_skip_generic_and_crop():
    corpus_q = ["onion thrips attack control"] * 3 + ["wheat urea dose"] * 20
    df = Counter(t for s in corpus_q for t in set(s.split()))
    assert label_words(["onion thrips attack control"] * 3, df, len(corpus_q), skip=frozenset({"onion"})) == ["thrips"]
