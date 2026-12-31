import numpy as np
import pytest
from gauge_clock import H, align, fraction, propose


def test_brackets_one_result_per_reading():
    rows = [
        (0, 0, H, 2, 4),
        (0, 0, 2 * H, 4, 6),
        (20, 30, H, 4, 3),
        (20, 30, 2 * H, 6, 5),
    ]
    actual = align(rows, {0: 1, H: 10, 3 * H // 2: 10, 3 * H: 10}, 2 * H)
    assert actual == [(H, 20, 6, -1, True), (3 * H // 2, 20, 5, -1, False)]
    with pytest.raises(ValueError):
        align(rows + rows, {}, 2 * H)


def test_no_gaps_leaks_or_brackets_before_release():
    assert align([(1, 2, H, 1, 1), (1, 2, 3 * H, 1, 1)], {2 * H: 1}, 4 * H) == []
    assert (
        align([(1, 2, H, 1, 1), (1, 2, 2 * H, 1, 1)], {3 * H // 2: 1}, 7 * H // 4) == []
    )
    assert align([(1, H, H, 1, 1), (1, H, 2 * H, 1, 1)], {3 * H // 2: 1}, 2 * H) == []


def test_absolute_loss_fit_and_fade():
    rows = [(i * H, i % 2, -1 if i else 50, -4, True) for i in range(13)]
    assert fraction(rows) == 0.25 and fraction(rows[1:]) is None
    assert fraction([(i, 0, e, d, m) for i, _, e, d, m in rows]) is None
    targets = np.array([0, 24, 30, 49, 50, 60]) * H + 12 * H
    base = np.ones(6) * 10
    candidate = np.ones(6) * 6
    result, active, gain = propose(12 * H, targets, base, candidate, rows, rows)
    assert gain == 0.25 and active
    np.testing.assert_allclose(result["calibrated"], [9, 9, 8.4, 6.12, 6, 6])
    assert np.array_equal(
        propose(12 * H, targets, base, candidate, [], [])[0]["calibrated"], candidate
    )
