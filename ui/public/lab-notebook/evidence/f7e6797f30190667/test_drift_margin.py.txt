import pytest
from drift_margin import DAY, assess, omission


def test_shared_reading():
    # Equal and opposite differences from the same reading cancel exactly.
    both = assess([(1, 2, 10, 0, -1), (1, 2, 10, 0, 1)])
    assert both["tie_percent"] is None and both["win_5pct"]
    assert both["reading_empty"] == 1 and not both["stable"]
    with pytest.raises(ValueError):
        assess([(1, 2, 10, 0, -1), (1, 2, 11, 0, 1)])


def test_weighting_and_days():
    sample = [(1, 2, 10, 0, 1)] * 6 + [(1, DAY + 2, 10, -2, 0)]
    v = assess(sample)
    assert v["mse_gain"] > 0 and v["distinct_gain"] < 0
    assert v["reading_min_gain"] == -4 and v["three_dates_empty"] == 2
    assert omission([1, 20, 30], [1.0, 5.0, -1.0], 3) == (0.0, 18, 0)
    assert omission([1], [1.0], 3) == (None, None, 3)


def test_tie_and_stable():
    v = assess([(i * DAY, i * DAY + 1, 100, 0, -6) for i in range(10)])
    assert v["tie_offset"] == -3 and v["tie_absolute"] == v["tie_percent"] == 3
    assert v["stable"] and v["win_2pct"] and not v["win_5pct"]
    with pytest.raises(ValueError):
        assess([])
