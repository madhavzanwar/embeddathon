"""Pure helpers of the report-only experiments script (no API, no data files)."""
from scripts.experiments import fmt_p, rrf, sign_test


def test_rrf_rewards_items_in_both_lists():
    assert rrf([[1, 2, 3], [3, 4]])[0] == 3


def test_rrf_keeps_order_of_single_list():
    assert rrf([[5, 6, 7]]) == [5, 6, 7]


def test_sign_test():
    assert sign_test(0, 0) == 1.0
    assert sign_test(5, 5) == 1.0
    assert abs(sign_test(10, 0) - 2 / 1024) < 1e-12
    assert fmt_p(0.0001) == "<0.001" and fmt_p(0.3) == "0.30"
