"""Timing separation preserves relative optical units."""

import numpy as np
import offsets
import pytest


def test_optical_identity_and_units():
    x = np.array([[10.0, 20.0], [15.0, 30.0]])
    np.testing.assert_allclose(offsets.split(x), np.log([3.0, 2.0, 2.0, 1.5]))
    np.testing.assert_allclose(offsets.split(40 * x), offsets.split(x))
    np.testing.assert_allclose(
        offsets.split(x[::-1]), np.log([4.0 / 3, 2.0, 2.0, 2.0 / 3])
    )


def test_time_can_reverse_apparent_gradient():
    m = offsets.split([[20, 25], [5, 6]])
    data = offsets.describe(
        [{"present": 4, "matrix": m, "logratio": np.log(0.5), "difference": -1.0}]
    )
    assert data["optical"]["timing_changes_sign"] == 1
    assert data["hypothetical_lab"]["1.0"]["higher"] == 1
    assert data["observed"]["higher"] == 0
    assert offsets.describe([]) == {"visits": 0}
    with pytest.raises(ValueError):
        offsets.split([[1, 2], [4, np.nan]])
