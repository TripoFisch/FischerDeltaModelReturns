"""Conservative transfer must remain bounded under inverted profiles and offsets."""

import numpy as np
import prudent
import pytest


def test_abstain_on_same_or_weak_support():
    rows = np.array(
        [[0.0, 0.01, 0.04, 0.03], [0.2, 0.1, 0.1, 0.1], [0.0, 0.0, 0.0, 0.0]]
    )
    c = prudent.contrasts(rows, 0.1)
    for k in ("resolve", "time", "minimum"):
        np.testing.assert_array_equal(c[k], np.zeros(3))
    with pytest.raises(ValueError):
        prudent.contrasts(rows, 1.0)


def test_shared_and_opposed_levels_and_temporal_change():
    rows = np.array(
        [[1.0, 0.4, 0.6, 0.5], [-1.0, -0.4, -0.6, -0.5], [0.0, -0.3, 0.4, 0.1]]
    )
    c = prudent.contrasts(rows, 0.1)
    np.testing.assert_allclose(c["resolve"], [0.5, -0.5, 0.0])
    assert c["minimum"][0] > 0 and c["minimum"][1] == -c["minimum"][0]
    np.testing.assert_array_equal(c["time"], np.zeros(3))
