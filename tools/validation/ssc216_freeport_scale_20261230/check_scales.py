import pytest
from spread_score import assess, calibrate, evaluate, select
from visit_spread import Reading


def test_rank_and_penalty():
    rows = [(str(i), (10.0, 11.0, 10.0 + i)) for i in range(1, 10)]
    fit = calibrate(rows, 0.0)
    assert fit["rank"] == 9 and fit["upper_factor"] == 9 and fit["median_factor"] == 5
    with pytest.raises(ValueError):
        calibrate(rows[:8], 1.0)
    e = evaluate([("a", (10.0, 10.0, 20.0))], fit)
    assert e["interval_score"] == 38 and e["joint_coverage"] == 0.0 and e["mae"] == 5.0


def test_dates():
    t = [Reading(float(i), float(i + 1), None, None) for i in (0, 180, 300, 301)]
    rows, excluded = select(
        {"one": t[:3][::-1], "two": t[:1] * 3, "three": t[:2] + t[-1:], "four": t}
    )
    assert rows == [("one", (1.0, 181.0, 301.0))]
    assert excluded == {"order": 1, "span": 1, "count": 1}


def test_no_validation_fit():
    z = [(str(i), (1.0 + i, 2.0 + i, 3.0 + i)) for i in range(21)]
    r = assess(z)
    z[10] = ("10", (1.0e6, 1.0, 1.0))
    s = assess(z)
    assert s["training"] == r["training"] and s["cutoff_mg_L"] == r["cutoff_mg_L"]
    assert s["scores"] != r["scores"] and s["training_n"] == 10
    assert not any(d["all"] for d in s["guards"].values())
