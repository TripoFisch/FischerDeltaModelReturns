"""Our transport block on our own solver's water, with no tidefile between
them (fdmr_plugins.transport.state, #156): water of one concentration stays
so through channels, a gate and a pool, salt from the sea is all accounted
for, and a gate's own node is one with its junction."""

import math

import numpy as np
import pytest

fdmr_py = pytest.importorskip("fdmr_py")

from fdmr_plugins.dsm2 import qual_driver  # noqa: E402
from fdmr_plugins.tidal_network import Network, Run, simulate  # noqa: E402
from fdmr_plugins.transport import state  # noqa: E402

M, STEPS, DT, THETA = 6, 288, 300.0, 0.6


def solved():
    """A river (node 100) down channel 1 to a junction (101) with a pool off it,
    through a gate into channel 2, down to the sea (103), a day of tides; a pump
    into the pool. The gate passes the river's 30 m3/s and 10 more and less on
    a three-hour swing, so the pool takes up the difference."""
    sec = ([-6.0, 6.0], [80.0, 80.0], [80.0, 92.0])
    chans = [(0, 1, 4000.0, 0.03, [sec] * M), (2, 3, 6000.0, 0.03, [sec] * M)]
    pool = (([-3.0, 3.0], [2e6, 2e6]), [(1, 40.0, 40.0, -1, [])], 0)
    t = DT * np.arange(1, STEPS + 1)
    tide = (0.8 * np.sin(2 * math.pi * t / 44_712.0)).tolist()
    gate = (30.0 + 10.0 * np.sin(2 * math.pi * t / 10_800.0)).tolist()
    river, pump = [30.0] * STEPS, [2.0] * STEPS
    net = Network(4, chans, [pool], [(1, 2)], [100, 101, ("gate", "g"), 103], [1, 2], ["pond"], ["g"])
    init = ([0.0] * 4, [([0.0] * M, [30.0] * M)] * 2, [[0.0, 0.0], [30.0]])
    qext = np.column_stack([[30.0] + river, [2.0] + pump])  # in run.qext's order: the river, then the pump
    run = Run(1_700_000_000, DT, STEPS, THETA, [(3, tide)], [(0, river)], [(0, 0, pump), (1, 0, gate)], init, qext=qext)
    _, _, e, pts = simulate(net, run, every=1, tolerance=1e-10, points=True)
    return net, run, e, pts


def carried_args(conc0=0.0, river_c=100.0, sea_c=20_000.0, cell=200.0, dtype=np.float64):
    """qual_driver.run's arguments for the solved network: its water, sources, grid, the whole
    run, three stations and the starting concentration."""
    net, run, e, pts = solved()
    water = state.from_solver(net, run, e, pts, qext_pool=[-1, 0], dtype=dtype)
    g = qual_driver.solver_grid(net, run, {1: 300.0, 2: 360.0}, [("river", 100, False), ("pump", "pond", True)], cell)
    n = STEPS + 1
    bn = g.net.boundary_nodes[0]
    src = qual_driver.Sources({"river": np.full(n, river_c), "pump": np.full(n, river_c)}, {bn: np.full(n, sea_c)}, [])
    sts = [("up", 0, 2000.0), ("down", 1, 5000.0), ("pond", "pool", 0)]
    return water, src, g, 0, STEPS, sts, conc0


def carried(conc0, river_c, sea_c, cell=200.0, dtype=np.float64):
    args = carried_args(conc0, river_c, sea_c, cell, dtype)
    return args[2], qual_driver.run(*args, every=1)


def test_a_gates_own_node_is_one_with_its_junction():
    net, run, e, pts = solved()
    g = qual_driver.solver_grid(net, run, {1: 300.0, 2: 360.0}, [("river", 100, False), ("pump", "pond", True)])
    assert g.net.nodes == 3 and g.node_ids == [100, 101, 103]
    assert g.net.down[0] == g.net.up[1] == 1 and g.net.openings == [(0, 1)] and g.net.boundary_nodes == [2]
    assert g.net.dispersion == pytest.approx([300.0 * 0.3048, 360.0 * 0.3048])
    # Operated (fdmr_plugins.dsm2.operate.setup), the link is a gate from its own node to the junction.
    net.links = []
    g2 = qual_driver.solver_grid(net, run, {1: 300.0, 2: 360.0}, [("river", 100, False), ("pump", "pond", True)],
                                 gates=[(2, 1, [], 0)])
    assert g2.node_ids == g.node_ids and list(g2.net.up) == list(g.net.up) and list(g2.net.down) == list(g.net.down)


def test_one_concentration_stays_so_on_our_solvers_water():
    # Everything at 500 and every inflow at 500: the block must keep 500 everywhere, which it
    # does only if the water it is handed balances as the solver balanced it, step by step,
    # in every channel, at every node and in the pool.
    _, (_, out, tr, check) = carried(500.0, 500.0, 500.0)
    assert np.abs(out - 500.0).max() < 1e-6 * 500.0
    assert np.abs(tr.c - 500.0).max() < 1e-6 * 500.0 and abs(tr.cp[0] - 500.0) < 1e-6 * 500.0
    # Kept in 32-bit floats, as a tidefile keeps them (a whole live run's then fits beside the
    # cycles), within a thousandth of a percent.
    _, (_, out, _, _) = carried(500.0, 500.0, 500.0, dtype=np.float32)
    assert np.abs(out - 500.0).max() < 1e-5 * 500.0


def test_salt_from_the_sea_is_all_accounted_for_on_our_solvers_water():
    _, (_, out, tr, check) = carried(0.0, 0.0, 20_000.0)
    assert out[:, 1].max() > 1.0 and check["in"] > 0  # the flood tides bring the sea's salt into channel 2
    assert abs(check["unaccounted"]) < 1e-9 * check["in"]
    assert out.min() >= -1e-9 and out.max() <= 20_000.0 + 1e-6


def test_a_flooded_block_without_its_cells_water_is_refused():
    # A flooded area is carried cell by cell (#174, test_transport_flooded): its water is needed so.
    net, run, e, pts = solved()
    net.flooded = [object()]
    with pytest.raises(ValueError, match="cell by cell"):
        state.from_solver(net, run, e, pts)


def test_one_water_then_another_carries_on_as_one():
    # The shadow's way: one water up to a record (HYDRO's tidefile), our solver's after it.
    # Joined at record 100, the run is the same as on the whole water.
    from dataclasses import replace

    net, run, e, pts = solved()
    water = state.from_solver(net, run, e, pts, qext_pool=[-1, 0], dtype=np.float64)
    tail = replace(water, t0=water.t0 + 100 * int(DT), flow=water.flow[100:], volume=water.volume[100:],
                   pool_volume=water.pool_volume[100:], opening_flow=water.opening_flow[100:], qext=water.qext[100:])
    g = qual_driver.solver_grid(net, run, {1: 300.0, 2: 360.0}, [("river", 100, False), ("pump", "pond", True)])
    n = STEPS + 1
    src = qual_driver.Sources({"river": np.full(n, 100.0), "pump": np.full(n, 100.0)},
                              {g.net.boundary_nodes[0]: np.full(n, 20_000.0)}, [])
    sts = [("down", 1, 5000.0), ("pond", "pool", 0)]
    _, whole, *_ = qual_driver.run(water, src, g, 0, STEPS, sts, 0.0, every=1)
    _, joined, *_ = qual_driver.run(qual_driver.Joined(water, tail, 100), src, g, 0, STEPS, sts, 0.0, every=1)
    assert np.array_equal(whole, joined)


def test_the_blocks_output_reads_as_quals(tmp_path):
    # Written as QUAL writes its HDF5 output, ours is read by what reads QUAL's: the published
    # `ec` and `salinity` (fdmr_plugins.dsm2.fields.write_days, qual_file).
    from contextlib import ExitStack

    from fdmr_plugins.dsm2 import fields as dsm2_fields

    args = carried_args()
    g = args[2]
    got: list = []
    _, _, tr, _ = qual_driver.run(*args, every=1, fields=got)
    t1 = g.t0 + 3 * int(DT)
    qual_driver.write_output(tmp_path / "ours.h5", t1, 900, got[2::3])  # records 3, 6, 9...: every 15 minutes
    with ExitStack() as stack:
        q = dsm2_fields._open_quality(stack, tmp_path / "ours.h5", None, None)
        ec = q.ec.get(q.ec.names.index("ec"), t1, 4, 900, 2)
        pool = q.pool_ec.get(0, t1, 4, 900, 1)
    want = np.array([f[0] for f in got[2:14:3]])
    assert ec == pytest.approx(want, rel=1e-6) and pool[:, 0] == pytest.approx([f[1][0] for f in got[2:14:3]], rel=1e-6)
    # A channel's value is its salt over its water.
    salt = np.bincount(g.net.channel_of, tr.c * tr.v, 2) / np.bincount(g.net.channel_of, tr.v, 2)
    assert got[-1][0] == pytest.approx(salt)


def test_the_variance_budget_comes_through_the_driver():
    # On our solver's water, the block's variance budget (#156): the scheme's mixing and dispersion's,
    # channel by channel, and junctions' at the nodes, all at least 0 to rounding.
    args = carried_args()
    _, _, tr, check = qual_driver.run(*args, every=1, variance=True)
    per = tr.channel_mixing()
    assert check["mixing_scheme"] == pytest.approx(per["scheme"].sum())
    assert check["mixing_dispersion"] == pytest.approx(per["dispersion"].sum()) and check["mixing_dispersion"] > 0
    assert per["scheme"].min() >= -1e-6 * max(check["mixing_scheme"], 1.0) and check["mixing_junctions"] >= -1e-6
