"""USP 3 board: volumes from counts, theme gating, API input checks. Invented fixture rows/counts, not data."""
import numpy as np
from fastapi.testclient import TestClient

from app.board import Board

CFG = {"themes": {"pair_quantile": 0.9, "min_size": 3, "max_themes": 8, "min_selected": 6}}
COUNTS = {"source": "test", "note": "test", "total_calls": 0, "created": "2026-12-15",
          "month": [["Maharashtra", "Nasik", 2020, 10, 50], ["Maharashtra", "Nasik", 2020, 11, 30],
                    ["Maharashtra", "Pune", 2020, 10, 7], ["Maharashtra", "Nasik", 2019, 10, 5], ["Bihar", "Patna", 2020, 1, 9]],
          "crop": [["Maharashtra", "Nasik", 2020, "Onion", 60], ["Maharashtra", "Nasik", 2020, "Grapes", 20],
                   ["Maharashtra", "Pune", 2020, "Onion", 7]],
          "query_type": [["Maharashtra", "Nasik", 2020, "Plant Protection", 80]]}


def rows(n, district="Nasik", date="2020-10-05", crop="Onion"):
    return [{"id": f"{district}{i}", "question": "onion purple blotch spray", "answer": "a", "state": "Maharashtra",
             "district": district, "date": date, "crop": crop} for i in range(n)]


def board(vectors=True):
    c = rows(8) + rows(3, "Pune")
    v = np.tile([1.0, 0.0], (len(c), 1)) + np.random.default_rng(0).normal(scale=0.01, size=(len(c), 2))
    return Board(c, v if vectors else None, COUNTS, CFG), c


def test_volumes_exact():
    b, _ = board()
    v = b.view("Maharashtra", "Nasik", "2020")["volumes"]
    assert v["total_calls"] == 80 and v["monthly"] == [("2020-10", 50), ("2020-11", 30)]
    assert v["top_crops"] == [("Onion", 60), ("Grapes", 20)] and v["top_query_types"] == [("Plant Protection", 80)]
    assert b.view("Maharashtra")["volumes"]["total_calls"] == 92        # all districts, all years; Bihar excluded


def test_themes_need_enough_records():
    b, _ = board()
    out = b.view("Maharashtra", "Pune")
    assert out["themes"] is None and "Only 3 sample records" in out["themes_note"]
    assert b.view("Maharashtra", "Nasik")["themes"]["n_selected"] == 8


def test_no_vectors_no_themes_but_volumes():
    b, _ = board(vectors=False)
    out = b.view("Maharashtra")
    assert out["themes"] is None and out["volumes"]["total_calls"] == 92


def test_no_counts_file():
    c = rows(8)
    b = Board(c, None, None, CFG)
    assert b.view("Maharashtra")["volumes"] is None


def test_options():
    b, _ = board()
    o = b.options("Maharashtra")
    assert o["districts"][0] == {"value": "Nasik", "n": 8} and o["years"] == ["2020"] and o["crops"][0]["value"] == "Onion"


def test_api_rejects_unknown_state_and_ignores_unknown_filters(monkeypatch):
    import app.main as M
    b, _ = board()
    monkeypatch.setitem(M.state, "board", b)
    cl = TestClient(M.app)
    assert cl.get("/api/board", params={"state_name": "Atlantis"}).status_code == 400
    r = cl.get("/api/board", params={"state_name": "Maharashtra", "district": "<b>x</b>", "year": "1900", "crop": "Onion"}).json()
    assert r["filter"] == {"state": "Maharashtra", "district": None, "year": None, "crop": "Onion"}
    assert cl.get("/board").status_code == 200


def test_missing_place_is_not_zero_calls():
    b, _ = board()
    v = b.view("Maharashtra", "Nasik", "2015")["volumes"]
    assert v["available"] is False and v["total_calls"] is None and "not the same as zero" in v["note"]
    assert b.view("Maharashtra", "Nasik")["volumes"]["available"] is True


def test_board_source_is_a_public_name_not_a_path():
    """UI request c: officers see the source under the chart."""
    import json
    from pathlib import Path
    from scripts.aggregate_calls import public_source
    p = Path(__file__).resolve().parents[1] / "data" / "call_counts.json"
    src = json.loads(p.read_text(encoding="utf-8"))["source"]
    assert "data/raw" not in src and "parquet" not in src and "Kisan Call Centre" in src and "GODL-India" in src
    assert public_source([2017, 2021], 1000) == src


def test_board_lazy_path_counts_and_cache(tmp_path):
    import json
    p = tmp_path / "call_counts.json"
    p.write_text(json.dumps(COUNTS), encoding="utf-8")
    b = Board(rows(8), None, p, CFG)
    assert b.counts is None and b._state_cache == {}
    v = b.view("Maharashtra", "Nasik", "2020")["volumes"]
    assert v["total_calls"] == 80 and v["source"] == "test" and "Maharashtra" in b._state_cache
    for i in range(5):
        b._state_counts(f"State{i}")
    assert len(b._state_cache) == 4
