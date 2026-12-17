import pandas as pd
import pytest

from scorecard import score_vendors


def po(vendor, delay, rejected, rate, err, n=3):
    return [{
        "vendor": vendor, "category": "Cement", "po_value": 1000,
        "promised_date": "2026-01-10",
        "delivered_date": str((pd.Timestamp("2026-01-10") + pd.Timedelta(days=delay)).date()),
        "qty_ordered": 100, "qty_rejected": rejected, "unit_rate": rate,
        "benchmark_rate": 100, "bill_error": err,
    } for _ in range(n)]


def test_perfect_vendor_gets_a():
    sc = score_vendors(pd.DataFrame(po("Good", 0, 0, 100, 0)))
    assert sc.overall_score[0] == 100
    assert sc.grade[0].startswith("A")


def test_poor_vendor_ranks_below():
    df = pd.DataFrame(po("Good", 0, 0, 100, 0) + po("Bad", 5, 8, 115, 1))
    sc = score_vendors(df)
    assert sc.vendor.tolist() == ["Good", "Bad"]
    assert sc.grade[1].startswith("D")


def test_min_pos_filter():
    df = pd.DataFrame(po("Few", 0, 0, 100, 0, n=2))
    assert score_vendors(df).empty


def test_weights_must_sum_to_one():
    with pytest.raises(ValueError):
        score_vendors(pd.DataFrame(po("X", 0, 0, 100, 0)), weights={"on_time_score": 0.5})
