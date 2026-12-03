"""Dry flooded blocks keep their layout without a whole run of stored zeros (#227)."""

from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.flooded import Block, WEST, layout
from fdmr_plugins.tidal_network import BlockWater
from fdmr_plugins.transport import state


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
def test_never_wet_block_uses_constant_storage(dtype):
    b = BlockWater.empty(10000, 3024, 6000, dtype)
    for row in (0, 1, 9999):
        b.record(row, np.zeros(3024), np.zeros(6000))
    assert b.volume.shape == (10000, 3024) and b.passed.shape == (10000, 6000)
    assert b.volume.dtype == dtype and b.passed.dtype == dtype
    assert b.volume.strides == (0, 0) and b.passed.strides == (0, 0)
    assert not b.volume[-1].any() and not b.passed[-1].any()


def test_first_wetting_keeps_the_exchange_and_earlier_dry_rows():
    b = BlockWater.empty(4, 2, 3, np.float32)
    b.record(0, [0, 0], [0, 0, 0])
    b.record(1, [0, 0], [0, 0, 0])
    b.record(2, [4, 6], [2, -1, 10])
    b.record(3, [0, 0], [-2, 1, -10])
    np.testing.assert_array_equal(b.volume, [[0, 0], [0, 0], [4, 6], [0, 0]])
    np.testing.assert_array_equal(b.passed, [[0, 0, 0], [0, 0, 0], [2, -1, 10], [-2, 1, -10]])


def test_initial_water_and_dry_ending_exchange_are_kept():
    b = BlockWater.empty(2, 1, 2)
    b.record(0, [5], [0, 0])
    b.record(1, [0], [2, -7])
    np.testing.assert_array_equal(b.volume[:, 0], [5, 0])
    np.testing.assert_array_equal(b.passed, [[0, 0], [2, -7]])
    dry = BlockWater.empty(2, 1, 2)
    dry.record(1, [0], [3, -3])
    assert dry.volume.strides == (0, 0)
    np.testing.assert_array_equal(dry.passed[1], [3, -3])


def test_transport_conversion_does_not_expand_a_dry_block():
    spec = Block(2, 1, 100.0, [0.0, 0.0], [0.03, 0.03],
                 [(0, [(0, WEST)], [1.0])], -121.5, 38.2, []).spec()
    lay = layout(spec)
    b = BlockWater.empty(3, len(lay.cells), lay.faces + len(lay.bank_cell))
    points = SimpleNamespace(blocks=[b], volume=np.ones((3, 1)), q=[np.zeros((3, 2))])
    net = SimpleNamespace(flooded=[spec], pools=[], pool_columns=[])
    run = SimpleNamespace(steps=2, dt=300.0, t0=0, theta=0.6, qext=None)
    water = state.from_solver(net, run, np.empty((2, 0)), points)
    assert water.basin_volume[0].dtype == np.float32
    assert water.basin_volume[0].strides == (0, 0)
    assert water.basin_flow[0].strides == (0, 0)
    assert not water.basin_flow[0][-1].any()
