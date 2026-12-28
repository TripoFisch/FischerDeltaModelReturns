"""Resuming a saved state must not depend on other runs from that state."""
from copy import deepcopy
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.transport import Network, Transport, Water
from fdmr_plugins.transport.assimilate import snapshot
from fdmr_plugins.transport.split import JunctionSplit
from fdmr_plugins.transport.tidal_return import TidalReturn


def reversing_loop():
    net = Network(3, [0, 2, 2], [1, 1, 0], [200]*3, [0]*3, cell_length=100)
    grid = SimpleNamespace(net=net, channel_ids=[10, 20, 30])
    v = np.full(3, 200.)
    tr = Transport(net, v, conc=500., scheme="upwind")
    tr.c[:2] = 900.
    past = np.array([[100., 200., 200.], [400., 200., 200.]])
    tr.tidal_return = TidalReturn(grid, tr, past, 10, 20, 6)
    q = np.array([[1., 1.], [-1., -1.], [1., 1.]])
    return tr, [Water(20., v, q * direction) for direction in (1, -1, 0, -1, 1)]


def crossing():
    net = Network(5, [0, 2, 0, 4], [1, 0, 3, 0], [100]*4, [0]*4,
                  boundary_nodes=[1, 2, 3, 4])
    grid = SimpleNamespace(net=net, channel_ids=[10, 20, 30, 40])
    v = np.full(4, 100.)
    tr = Transport(net, v, conc=500.)
    tr.c[0] = 800.
    tr.split = JunctionSplit(grid, 10, 30, 40)
    q = np.repeat([[-3.], [7.], [3.], [-7.]], 2, axis=1)
    return tr, Water(1., v, q)


def test_resuming_a_reversal_is_order_independent():
    parent, water = reversing_loop()
    parent.step(water[0])
    original = deepcopy(parent)
    left, right = snapshot(parent), snapshot(parent)
    for branch, steps in ((left, water[1:]), (right, water[::-1])):
        fresh = deepcopy(original)
        for w in steps:
            branch.step(w)
            fresh.step(w)
            np.testing.assert_array_equal(branch.c, fresh.c)
            np.testing.assert_array_equal(branch.tidal_return.edge, fresh.tidal_return.edge)
            assert branch.mass() == pytest.approx(original.mass(), rel=1e-13)
        np.testing.assert_array_equal(parent.tidal_return.edge, original.tidal_return.edge)
        np.testing.assert_array_equal(parent.c, original.c)
        assert branch.net is parent.net


def test_split_activity_belongs_to_one_forecast():
    parent, water = crossing()
    parent.step(water)
    prior = (parent.split.seconds, parent.split.shifted)
    first, second = snapshot(parent), snapshot(parent)
    first.step(water)
    assert first.split.seconds > prior[0]
    assert (parent.split.seconds, parent.split.shifted) == prior
    assert (second.split.seconds, second.split.shifted) == prior
    second.step(water)
    np.testing.assert_array_equal(second.c, first.c)
    assert (second.split.seconds, second.split.shifted) == (first.split.seconds, first.split.shifted)

