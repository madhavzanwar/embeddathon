"""Human-judgement calibration helpers (pure functions; no data files, no network)."""
from scripts.calibrate_human import hit_table, judged_queries


def row(qid, method, rank, judge, lang="mr", script="devanagari"):
    return {"qid": qid, "question": f"question {qid}", "lang": lang, "script": script,
            "method": method, "rank": str(rank), "judge_0_1_2": judge}


def full(qid, meaning, words, **kw):
    return [row(qid, "meaning", i + 1, j, **kw) for i, j in enumerate(meaning)] + \
           [row(qid, "words", i + 1, j, **kw) for i, j in enumerate(words)]


def test_incomplete_questions_are_skipped():
    rows = full("q1", ["2", "0", "0"], ["0", "0", "0"]) + full("q2", ["2", "", "0"], ["0", "0", "0"]) \
        + full("q3", ["x", "0", "0"], ["0", "0", "0"])
    qs, incomplete = judged_queries(rows)
    assert list(qs) == ["q1"] and incomplete == ["q2", "q3"]


def test_hit_at_1_and_3_per_method():
    qs, _ = judged_queries(full("q1", ["0", "2", "0"], ["2", "0", "0"]))
    assert qs["q1"]["hit"] == {"meaning": {1: False, 3: True}, "words": {1: True, 3: True}}


def test_partly_right_counts_only_when_accepted():
    rows = full("q1", ["1", "0", "0"], ["0", "0", "0"])
    assert judged_queries(rows, accept=2)[0]["q1"]["hit"]["meaning"][3] is False
    assert judged_queries(rows, accept=1)[0]["q1"]["hit"]["meaning"][3] is True


def test_hit_table_groups_by_language_and_script():
    rows = full("q1", ["2", "0", "0"], ["0", "0", "0"]) + full("q2", ["0", "0", "0"], ["0", "0", "2"]) \
        + full("q3", ["0", "0", "0"], ["0", "0", "0"], lang="en", script="english")
    t = {(x["lang"], x["script"]): x for x in hit_table(judged_queries(rows)[0])}
    mr = t[("mr", "devanagari")]
    assert (mr["n"], mr["meaning1"], mr["meaning3"], mr["words1"], mr["words3"]) == (2, 50, 50, 0, 50)
    assert t[("en", "english")]["meaning3"] == 0
