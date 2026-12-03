"""Salt and parcels through flooded ground on our own solver's water (#174):
a flooded area's cells are places the transport block carries a substance
through, and parcels cross its bank into it and back."""

import math

import numpy as np
import pytest

fdmr_py = pytest.importorskip("fdmr_py")

from fdmr_plugins import flooded  # noqa: E402
from fdmr_plugins.dsm2 import qual_driver  # noqa: E402
from fdmr_plugins.tidal_network import Network, Run, simulate  # noqa: E402
from fdmr_plugins.transport import reach, state  # noqa: E402

M, STEPS, DT, THETA = 6, 288, 300.0, 0.6
N = 8  # the ground's cells a side, 100 m each


def ground_block(node: int, crest: float = 0.3) -> flooded.Block:
    """Ground 800 m square beside a junction: its bed -0.5 m falling to -0.85 m
    at its far side, a bank along its west side with its crest at `crest`
    (the tide tops it), a ditch of land across its middle with a gap."""
    bed = [-0.5 - 0.05 * (c % N) for c in range(N * N)]
    for c in range(N * N):
        i, j = c % N, c // N
        if i == 4 and j not in (1, 2):  # land across the middle, open at rows 1 and 2
            bed[c] = float("nan")
    faces = [(j * N, flooded.WEST) for j in range(N)]
    return flooded.Block(N, N, 100.0, bed, [0.035] * (N * N), [(node, faces, [crest] * N)], -121.5, 38.2, [])


def solved(with_ground: bool = True, scheme: str = "semi-implicit", crest: float = 0.3,
           ground_level: float = 0.0):
    """A river (node 100) down channel 1 to a junction (101), through channel 2 to
    the sea (102), a day of tides of 0.8 m; with ground beside the junction."""
    sec = ([-6.0, 6.0], [80.0, 80.0], [80.0, 92.0])
    chans = [(0, 1, 4000.0, 0.03, [sec] * M), (1, 2, 6000.0, 0.03, [sec] * M)]
    t = DT * np.arange(1, STEPS + 1)
    tide = (0.8 * np.sin(2 * math.pi * t / 44_712.0)).tolist()
    net = Network(3, chans, [], [], [100, 101, 102], [1, 2], [], [])
    init = ([0.0] * 3, [([0.0] * M, [30.0] * M)] * 2, [])
    if with_ground:
        net.flooded.append(ground_block(1, crest).spec())
        net.flooded_names.append("ground")
        init[2].append([ground_level])
    qext = np.full((STEPS + 1, 1), 30.0)
    run = Run(1_700_000_000, DT, STEPS, THETA, [(2, tide)], [(0, [30.0] * STEPS)], [], init, qext=qext)
    _, q, e, pts = simulate(net, run, every=1, tolerance=1e-10, points=True, flooded_scheme=scheme)
    return net, run, q, e, pts


def carried(conc0, river_c, sea_c, with_ground=True, dtype=np.float64):
    net, run, q, e, pts = solved(with_ground)
    water = state.from_solver(net, run, e, pts, dtype=dtype)
    g = qual_driver.solver_grid(net, run, {1: 300.0, 2: 360.0}, [("river", 100, False)])
    n = STEPS + 1
    src = qual_driver.Sources({"river": np.full(n, river_c)}, {g.net.boundary_nodes[0]: np.full(n, sea_c)}, [])
    sts = [("up", 0, 2000.0), ("down", 1, 3000.0)]
    return (net, run, q, water, g), qual_driver.run(water, src, g, 0, STEPS, sts, conc0, every=1)


def test_a_block_above_the_tide_stays_compact_through_transport_conversion():
    net, run, _, e, pts = solved(crest=10.0, ground_level=-1.0)
    assert pts.blocks[0].dry
    water = state.from_solver(net, run, e, pts)
    assert water.basin_volume[0].strides == (0, 0)
    assert water.basin_flow[0].strides == (0, 0)


def test_the_layout_is_the_solvers():
    net, run, *_ = solved()
    sv = fdmr_py.SaintVenant(net.nodes, net.channels, net.pools, net.links, net.flooded, run.initial, run.dt,
                             run.steps, run.theta, 1e-10, run.stage, run.inflow, run.params)
    cells, faces, bank = sv.block_layout(0)
    lay = flooded.layout(net.flooded[0])
    assert list(lay.cells) == list(cells) and len(cells) == N * N - (N - 2)
    assert [tuple(f) for f in faces] == list(zip(lay.face_a.tolist(), lay.face_b.tolist()))
    assert [(b, c, s) for b, c, s in bank] == list(zip(lay.bank_breach.tolist(), lay.bank_cell.tolist(),
                                                       lay.bank_sign.tolist()))


def test_each_cell_changes_by_what_its_faces_passed():
    net, run, q, e, pts = solved()
    b, lay = pts.blocks[0], flooded.layout(net.flooded[0])
    net_in = np.zeros_like(b.volume)
    np.add.at(net_in.T, lay.face_a, -b.passed[:, :lay.faces].T)
    np.add.at(net_in.T, lay.face_b, b.passed[:, :lay.faces].T)
    np.add.at(net_in.T, lay.bank_cell, (b.passed[:, lay.faces:] * lay.bank_sign).T)
    held = np.diff(b.volume, axis=0)
    assert np.abs(held - net_in[1:]).max() < 1e-6
    assert b.volume[-1].sum() > 0 and np.abs(b.passed).max() > 0  # the tide went over the bank
    # The bank's faces pass what the network gave the ground, as the element's unknowns say.
    bank = (b.passed[1:, lay.faces:] * lay.bank_sign).sum(axis=1)
    given = DT * (THETA * e[:, 0] + (1 - THETA) * np.concatenate([[0.0], e[:-1, 0]]))
    assert np.abs(bank - given).max() < 1e-6 * np.abs(given).max()


def test_one_concentration_stays_so_through_flooded_ground():
    # Everything at 500 and every inflow at 500: the block keeps 500 everywhere, the ground's
    # cells too, only if the water it is handed balances cell by cell and at the junction.
    (_, _, _, water, g), (_, out, tr, check) = carried(500.0, 500.0, 500.0)
    assert len(g.net.basins) == 1 and g.net.basins[0].cells == N * N - (N - 2)
    assert np.abs(out - 500.0).max() < 1e-6 * 500.0
    assert np.abs(tr.c - 500.0).max() < 1e-6 * 500.0
    assert np.abs(tr.cb[0] - 500.0).max() < 1e-6 * 500.0
    _, (_, out, _, _) = carried(500.0, 500.0, 500.0, dtype=np.float32)
    assert np.abs(out - 500.0).max() < 1e-4 * 500.0


def test_salt_carried_onto_flooded_ground_is_all_accounted_for():
    # The river brings salt (1,000) into fresh water (0): over its bank, the tide carries it onto the ground.
    (_, _, _, water, g), (_, out, tr, check) = carried(0.0, 1000.0, 0.0)
    assert check["in"] > 0 and abs(check["unaccounted"]) < 1e-9 * check["in"]
    assert (tr.cb[0] * tr.vb[0]).sum() > 1e6, "the flood tides carry salt onto the ground"
    assert tr.cb[0].max() > 5.0  # the river's water reaches the junction late in the day
    assert tr.cb[0].min() >= -1e-9 and tr.cb[0].max() <= 1000.0 + 1e-6
    # Behind the land across its middle, the far cells get their salt through the gap, later.
    lay = flooded.layout(solved()[0].flooded[0])
    near = np.isin(lay.cells % N, [0, 1])
    assert tr.cb[0][near].mean() > 0 and tr.cb[0][~near].mean() >= 0


def test_the_ground_changes_the_salt_in_the_channel_its_flow_changed():
    _, (_, with_g, _, _) = carried(0.0, 1000.0, 0.0, with_ground=True)
    _, (_, without, _, _) = carried(0.0, 1000.0, 0.0, with_ground=False)
    assert np.abs(with_g[:, 1] - without[:, 1]).max() > 10.0


def test_without_its_cells_water_a_flooded_area_is_refused():
    net, run, q, e, pts = solved()
    pts.blocks = []
    with pytest.raises(ValueError, match="cell by cell"):
        state.from_solver(net, run, e, pts)


def test_parcels_cross_the_bank_into_the_ground_and_back(tmp_path):
    (net, run, _, water, g), _ = carried(0.0, 0.0, 0.0)
    lay = reach.write(g.net, water, tmp_path, g.qext_at, g.qext_pool)
    assert lay.pools == g.net.basins[0].cells and lay.nodes == g.net.nodes + g.net.basins[0].face_a.size
    e = reach.tracer(lay, tmp_path, water.t0, seed=7, dispersion=10.0)
    # Released in channel 2 just below the junction on a rising tide, half a day in.
    t0 = water.t0 + 0.4 * 86_400
    e.set_time(t0)
    e.add_release(1, 0.02, t0, 1.0, 2000)
    in_ground, most = [], 0
    for k in range(1, 61):
        e.step_to(t0 + 600.0 * k)
        where, _ = e.parcels()
        n = int((np.asarray(where) >= lay.channels).sum())
        in_ground.append(n)
        most = max(most, n)
    assert most > 20, "parcels go over the bank onto the ground"
    assert in_ground[-1] < most, "and come back off it as the tide falls"
    assert abs(e.mass_in_water() - 1.0) < 1e-9 or e.mass_in_water() < 1.0  # none made, some to sea
