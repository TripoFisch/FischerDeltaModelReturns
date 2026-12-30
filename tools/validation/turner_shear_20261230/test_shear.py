"""Small network with one internal node, two fixed heads and no external corrections."""
import numpy as np
import pytest

from shear import advance, coefficients


def reach():
    return {"length": np.array([1200., 800.]), "area": np.array([300., 400.]),
            "width": np.array([80., 95.]), "perimeter": np.array([90., 110.]),
            "n": np.array([0.027, 0.023]), "abs_flow": np.array([55., 60.]),
            "start": np.array([0, 1]), "end": np.array([1, 2]),
            "boundary": np.array([True, False, True]), "fractions": np.array([0.5, 0.5])}


@pytest.mark.parametrize("event", ["steady", "jump", "reversal", "identity", "stagnant"])
def test_shear(event):
    net = reach()
    if event == "stagnant":
        net["abs_flow"] *= 0
    _, _, extra, weight = coefficients(net)
    if event == "identity":
        extra *= 0
    ramp = np.full(301, 45.)
    if event == "jump":
        ramp[10:] = -20.
    elif event != "steady":
        ramp *= np.cos(np.arange(301) * np.pi / 16)
    changes, checks = advance(net, np.column_stack([ramp, ramp]), np.arange(2), extra, weight)
    assert checks["continuity"] < 1e-10 and checks["momentum"] < 1e-10
    assert checks["closure"] < 1e-10
    if event in ("steady", "identity", "stagnant"):
        assert not changes.any() and checks["loss_GJ"] == 0
    else:
        assert checks["loss_GJ"] > 0 and changes.any()
        if event == "jump":
            assert np.max(abs(changes[-1])) < 1e-8
