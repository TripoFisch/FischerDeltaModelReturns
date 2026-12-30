"""Synthetic checks of sample depth signs and the one-foot tolerance."""

import depth
import numpy as np
import pytest


def test_depth_units_and_rounding():
    v = np.array([[8.0, 59.0], [8.0, 60.0], [8.0, 61.0], [8.0, 61.01]])
    d = depth.summarize(v)
    assert d["within_1ft"] == 3
    assert d["if_surface_total_m_upper"][2] == 79 * 0.3048
    assert d["if_surface_total_m_disagreement"][0] == 0.0
    with pytest.raises(ValueError):
        depth.summarize(v[:, ::-1])
