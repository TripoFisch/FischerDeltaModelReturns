"""Conservation through thin shoreline cells and accepted river substeps."""

from unittest.mock import patch

import numpy as np
import pytest

from fdmr_plugins import flooded, tidal_network as river, transport as tr
from fdmr_plugins.transport import state


def static_channel(basins, inventory):
    net = tr.Network(2, [0], [1], [300.0], [0.0], boundary_nodes=[0, 1], basins=basins)
    return tr.Transport(net, np.array([50.0]), basin_volume=inventory)


def water(inventory, flows):
    return tr.Water(
        1.0,
        np.array([50.0]),
        np.zeros((1, 2)),
        boundary_conc=np.array([1.0, 0.0]),
        basin_volume=inventory,
        basin_flow=flows,
    )


@pytest.mark.parametrize("volume", [0.0, 0.001, 0.5, 2.0])
def test_rewetting_has_no_extra_water_at_the_old_concentration(volume):
    b = tr.Basin(1, [], [], [0], [0])
    block = static_channel([b], [[volume]])
    block.cb[0][:] = 0.35
    block.step(water([[volume + 1.0]], [[1.0]]))
    expected = 1.0 + 0.35 * volume
    assert block.mass() == pytest.approx(expected)
    assert block.cb[0][0] == pytest.approx(expected / (volume + 1.0))


def test_a_dry_crossing_returns_incoming_salt_to_the_next_node():
    b = tr.Basin(2, [0], [1], [0, 1], [0, 1])
    block = static_channel([b], [[0.0, 0.0]])
    block.step(water([[0.0, 0.0]], [[2.0, 2.0, -2.0]]))
    assert block.mass() == 0.0
    assert block.inn == pytest.approx(2.0)
    assert block.out == pytest.approx(2.0)
    np.testing.assert_allclose(block.cb[0], 1.0)


def test_two_dry_basins_and_a_shared_junction_pass_the_same_load():
    net = tr.Network(
        3,
        [0],
        [2],
        [300.0],
        [0.0],
        boundary_nodes=[0, 2],
        basins=[tr.Basin(1, [], [], [0, 0], [i, i + 1]) for i in [0, 1]],
    )
    block = tr.Transport(net, np.array([50.0]), basin_volume=[[0.0], [0.0]])
    w = water([[0.0], [0.0]], [[1.0, -1.0], [1.0, -1.0]])
    w.boundary_conc = np.array([1.0, 0.0, 0.0])
    block.step(w)
    assert block.out == pytest.approx(block.inn)
    np.testing.assert_allclose(block.cn, 1.0)


def test_an_empty_circulation_does_not_poison_a_filling_cell():
    b = tr.Basin(4, [0, 1, 2], [1, 2, 0], [3], [0])
    block = static_channel([b], [np.zeros(4)])
    block.step(water([[0.0, 0.0, 0.0, 1.0]], [[1.0, 1.0, 1.0, 1.0]]))
    assert block.mass() == pytest.approx(1.0)
    assert np.isfinite(block.cb[0]).all()


def test_stepped_ground_retains_accepted_channel_flow_history():
    native = pytest.importorskip("fdmr_py")
    if not hasattr(native.SaintVenant, "flow_parts"):
        pytest.skip("requires the binding with adaptive step records")
    sec = ([-4.0, 6.0], [60.0, 60.0], [60.0, 80.0])
    net = river.Network(
        3,
        [(k, k + 1, 800.0, 0.028, [sec] * 5) for k in [0, 1]],
        [],
        [],
        [100, 101, 102],
        [1, 2],
        [],
        [],
    )
    faces = [(0, flooded.WEST), (3, flooded.WEST)]
    b = flooded.Block(
        3, 2, 30.0, [-0.005] * 6, [0.04] * 6, [(1, faces)], -121.5, 38.2, []
    )
    net.flooded.append(b.spec())
    init = ([0.0] * 3, [([0.0] * 5, [0.0] * 5)] * 2, [[0.0]])
    run = river.Run(
        1700000000,
        300.0,
        3,
        0.6,
        [(2, [0.0] * 3)],
        [(0, [0.0, 100.0, 100.0])],
        [],
        init,
    )
    binding = native.SaintVenant

    def limited(*args, **kwargs):
        solver = binding(*args, **kwargs)
        solver.set_solver_options(0.002)
        return solver

    with patch.object(native, "SaintVenant", limited):
        _, _, e, pts = river.simulate(net, run, tolerance=1e-10, points=True)
    assert len(pts.flow_parts[2]) > 1
    history = state.from_solver(net, run, e, pts, dtype=np.float64)
    q = history.flow[1:]
    np.testing.assert_allclose(
        np.diff(history.volume, axis=0), run.dt * (q[:, :, 0] - q[:, :, 1]), atol=1e-6
    )
    np.testing.assert_allclose(
        np.diff(history.basin_volume[0].sum(axis=1)),
        run.dt * (q[:, 0, 1] - q[:, 1, 0]),
        atol=1e-6,
    )
