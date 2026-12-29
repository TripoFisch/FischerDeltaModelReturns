"""Invariants for a two-reach tide passing through a mixed node."""

import numpy as np
import pytest
from fdmr_plugins.transport import Transport, Network, Water
from reach_policy import Policy


def pulse(arm, keep=(), uniform=False):
    net = Network(
        3, [0, 1], [1, 2], [500, 600], [15, 20], boundary_nodes=[0, 2], cell_length=100
    )
    volume = net.length * 30
    tr = Transport(net, volume, conc=10.0)
    if arm is not None:
        policy = Policy(tr, [0], arm, retain=keep)
    initial = tr.mass()
    series = []
    for n in range(140):
        q = 16 * np.cos(0.09 * n)
        bc = (
            np.full(3, 10.0)
            if uniform
            else np.array([40.0 if n <= 24 else 15.0, 0.0, 4.0])
        )
        w = Water(150, volume, np.full((2, 2), q), boundary_conc=bc)
        tr.step(w)
        assert abs(tr.mass() + tr.out - tr.inn - initial) / initial < 1.0e-11
        assert tr.c.min() >= 0
        if uniform:
            np.testing.assert_allclose(tr.c, 10.0, rtol=1.0e-12)
        series.append(tr.c.copy())
    if arm is not None:
        assert policy.steps >= len(series)
    return np.array(series)


@pytest.mark.parametrize(
    "arm", ["baseline", "one", "edge", "nodes", "mean", "flat", "ordered"]
)
def test_reverse(arm):
    pulse(arm, uniform=True)
    r = pulse(arm)
    if arm in ("baseline", "one"):
        np.testing.assert_array_equal(pulse(None), r)
    else:
        assert not np.array_equal(pulse(None), r)


def test_restore_selected_cell():
    before = pulse(None)
    np.testing.assert_array_equal(before, pulse("mean", range(5)))
    partial = pulse("mean", [0])
    assert not np.array_equal(before, partial)
    assert not np.array_equal(pulse("mean"), partial)
    with pytest.raises(ValueError):
        pulse("ordered", [1])
    with pytest.raises(ValueError):
        pulse("mean", [5])
