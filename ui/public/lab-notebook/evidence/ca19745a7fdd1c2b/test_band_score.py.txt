import pytest
from band_score import calculate, score


def test_interval_limits():
    assert score(3, 2, 1) == (0, 0, 2, 2)
    assert score(3, 5, 1) == (0, 1, 2, 22)
    assert score(3, 1, 1) == (1, 0, 2, 22)
    assert score(1, 0, 4) == (0, 0, 5, 5)
    with pytest.raises(ValueError):
        score(1, 0, -2)


def test_distinct_observations():
    rows = [(10, score(3, 0, 1)), (10, score(4, 0, 1)), (20, score(3, 3, 1))]
    assert calculate(rows, True)["coverage"] == 0.5
    assert calculate(rows, False)["coverage"] == pytest.approx(1 / 3)
    assert calculate(rows, True)["score"] == 27
