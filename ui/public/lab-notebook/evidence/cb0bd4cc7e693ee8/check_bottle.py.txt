"""Verify ratios cancel gains only when both heights have the same units."""

import bottle
import numpy as np
import offsets
import pytest


def test_forward_reverse_and_common_brightness_gain():
    a = offsets.split([[2.0, 4.0], [2.0, 4.0]])
    for reverse in (True, False):
        target, pred = bottle.estimates([[10.0, 20.0]], [a], reverse)
        np.testing.assert_allclose(pred["as_sampled"], target)
        np.testing.assert_allclose(pred["joint_mean"], target)
        checks = bottle.errors(target, pred, np.ones(1, bool))["results"]
        assert checks["as_sampled"]["wins"] == 1
        assert checks["same_concentration"]["ties"] == 1


def test_source_or_target_missing():
    with pytest.raises(ValueError):
        bottle.estimates([[10.0, 0.0]], [[0.5, 0.5, 0.5, 0.0]])
    with pytest.raises(ValueError):
        bottle.estimates([[10.0, np.nan]], [[0.5, 0.5, 0.5, 0.0]])
