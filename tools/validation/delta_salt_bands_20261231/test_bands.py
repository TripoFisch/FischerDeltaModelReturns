"""No station or archive access required."""

import numpy as np
import pytest
from band_lock import H, bins, deviations, estimate


def test_median_missing_and_boundary():
    t = np.array([-3 * H, -2 * H, -H // 2, -H // 4, 0])
    h = bins(t, np.array([7.0, 4.0, 5.0, -3.0, 1.0]))
    assert np.array_equal(h, [-1.0, 5.0, 4.0, 7.0])
    no_two = bins(t[[0, 2, 3, 4]], np.array([7.0, 5.0, -3.0, 1.0]))
    assert np.isnan(no_two[2])
    assert np.allclose(deviations(no_two, 2), [np.nan, 2.0], equal_nan=True)
    with pytest.raises(ValueError):
        deviations(h, 0)
    with pytest.raises(ValueError):
        bins(t[::-1], t)


def test_issue_boundary_and_limits():
    t = np.arange(-400, 1) * H
    x = 40.0 + np.sin(t / (2 * H))
    with pytest.raises(ValueError):
        estimate(t, x, -1, np.array([-1, H]))
    result = estimate(t, x, 0, np.arange(400) * H)
    assert result and result[H][3] == 400
    assert result[301 * H][3] == 100 and 302 * H not in result
    assert 0 not in result
