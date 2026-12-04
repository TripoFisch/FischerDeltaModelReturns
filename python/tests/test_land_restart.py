"""Stateful land must survive a transport branch without resetting or sharing salt.

These are numerical continuation checks on prescribed synthetic water, not a
validation of the fixed soil-water store or its exchange lag against nature.
"""

import copy
import json
import pickle

import numpy as np
import pytest

from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.transport import Basin, Network, Transport
from fdmr_plugins.transport import land
from fdmr_plugins.transport.assimilate import snapshot
from fdmr_plugins.transport.state import State


DT = 300
STEPS = 60
SPLIT = 27


def fixture():
    net = Network(3, [0, 1], [1, 2], [1000., 800.], [2., 5.], pools=1,
                  openings=[(0, 1)], boundary_nodes=[2], cell_length=200.,
                  basins=[Basin(1, [], [], [0], [1])])
    t = np.arange(STEPS + 1)
    river = 6. + 15. * np.sin(2 * np.pi * t / 36)
    drain = .2 + .05 * np.cos(t / 5)
    pool_flow, basin_flow = .02 * np.sin(t / 4), .03 * np.cos(t / 7)
    downstream = river + drain - .4 - pool_flow - basin_flow
    flow = np.stack((np.stack((river, river), axis=1),
                     np.stack((downstream, downstream), axis=1)), axis=1)
    pool_volume = 10_000. + DT * np.r_[0., np.cumsum(pool_flow[1:])]
    basin_volume = 1000. + DT * np.r_[0., np.cumsum(basin_flow[1:])]
    water = State(1000, DT, flow, np.full((STEPS + 1, 2), 100_000.), pool_volume[:, None],
                  pool_flow[:, None], np.stack((river, drain, np.full(t.size, -.3), np.full(t.size, -.1)), axis=1),
                  [basin_volume[:, None]], [basin_flow[:, None]])
    grid = qd.Grid(net, [101, 102, 103], [10, 20], ["pond"],
                   ["river", "dicu_drain_102", "dicu_div_102", "dicu_seep_102"],
                   np.array([0, 1, 1, 1]), np.zeros(4, dtype=bool), [],
                   np.array([1000., 800.]) / .3048, water.t0, DT)
    src = qd.Sources({"river": 20. + 2. * np.sin(t / 7), "dicu_drain_102": 80. + 20. * np.sin(t / 9)},
                     {2: 200. + 30. * np.cos(t / 5)}, [])
    return water, src, grid


def options(kind):
    return {"land": kind, "stores": {102: 1800.}, "sources": {102: .25}, "every": 1}


def assert_transport_equal(a, b):
    for name in ("c", "v", "cn", "cp", "vp", "mix_scheme", "mix_dispersion", "mix_junction"):
        np.testing.assert_array_equal(getattr(a, name), getattr(b, name))
    for name in ("cb", "vb"):
        for x, y in zip(getattr(a, name), getattr(b, name)):
            np.testing.assert_array_equal(x, y)
    for name in ("inn", "out", "added", "substeps"):
        assert getattr(a, name) == getattr(b, name)


@pytest.mark.parametrize("kind", ["soil-store", "soil-store+groundwater", "salt-balance"])
@pytest.mark.parametrize("split", [SPLIT - 1, SPLIT, SPLIT + 1])
def test_midrun_snapshot_matches_continuous_channel_pool_flood_and_land(kind, split, monkeypatch):
    # Exercise a six-month-style window rollover on both sides of the branch,
    # without integrating six months merely to test continuation semantics.
    monkeypatch.setattr(land, "WINDOW_S", 9 * DT)
    water, src, grid = fixture()
    saved = {}
    drains = []
    stations = [("channel", 1, 300.), ("pond", "pool", 0)]

    def capture(record, state, *_):
        if record == split:
            saved["state"] = snapshot(state)
            saved["land"] = copy.deepcopy(saved["state"]._land_restart.model)

    rec, values, whole, check = qd.run(water, src, grid, 0, STEPS, stations, 10.,
                                       tally=capture, drains=drains, **options(kind))
    # A checkpoint from the middle of the run must not move with the live law.
    assert saved["state"]._land_restart.at == grid.t0 + split * DT
    model = saved["state"]._land_restart.model
    np.testing.assert_array_equal(model.taken, saved["land"].taken)
    if isinstance(model, land.SoilStore):
        np.testing.assert_array_equal(model.s, saved["land"].s)
    else:
        assert model.t == split * DT
        np.testing.assert_array_equal(model.ratios, saved["land"].ratios)
    # Python object persistence must not lose the attached restart.
    branch = pickle.loads(pickle.dumps(saved["state"]))
    returned = []
    r2, v2, tail, tail_check = qd.run(water, src, grid, split, STEPS, stations,
                                    start=branch, drains=returned, **options(kind))
    np.testing.assert_array_equal(r2, rec[rec > split])
    np.testing.assert_array_equal(v2, values[rec > split])
    np.testing.assert_array_equal(returned, np.asarray(drains)[rec > split])
    assert_transport_equal(tail, whole)
    a, b = tail._land_restart.model, whole._land_restart.model
    np.testing.assert_array_equal(a.taken, b.taken)
    if isinstance(a, land.SoilStore):
        for name in ("s", "returned", "added"):
            np.testing.assert_array_equal(getattr(a, name), getattr(b, name))
        assert abs(check["land_salt_unaccounted"]) < 1e-8
        assert abs(tail_check["land_salt_unaccounted"]) < 1e-8
        assert tail_check["land_salt_held_start"] == float(saved["land"].s.sum())
        for key, attr in (("land_salt_taken", "taken"), ("land_salt_returned", "returned"), ("land_salt_added", "added")):
            assert tail_check[key] == float(getattr(a, attr).sum() - getattr(saved["land"], attr).sum())
        # The retained checkpoint remains an independent branch after replay.
        np.testing.assert_array_equal(saved["state"]._land_restart.model.s, saved["land"].s)
    else:
        assert a.t == b.t and a.t > a.window_s
        for name in ("given", "ratio", "ratios"):
            np.testing.assert_array_equal(getattr(a, name), getattr(b, name))


def test_zero_step_checkpoint_preserves_deferred_soil_initialization():
    water, src, grid = fixture()
    opts = options("soil-store+groundwater")
    _, _, initial, zero = qd.run(water, src, grid, 0, 0, [], 10., store_start={102: 17.}, **opts)
    assert initial._land_restart.model.s is None
    assert zero["land_salt_held_end"] is None and zero["land_store_end"] == {}
    _, _, split, split_check = qd.run(water, src, grid, 0, STEPS, [], start=snapshot(initial), **opts)
    _, _, whole, whole_check = qd.run(water, src, grid, 0, STEPS, [], 10., store_start={102: 17.}, **opts)
    assert_transport_equal(split, whole)
    assert split_check == whole_check


def test_segment_land_budgets_sum_to_the_continuous_budget():
    water, src, grid = fixture()
    opts = options("soil-store+groundwater")
    _, _, whole, total = qd.run(water, src, grid, 0, STEPS, [], 10., **opts)
    _, _, part, head = qd.run(water, src, grid, 0, SPLIT, [], 10., **opts)
    _, _, tail, end = qd.run(water, src, grid, SPLIT, STEPS, [], start=snapshot(part), **opts)
    assert_transport_equal(tail, whole)
    for name in ("taken", "returned", "added"):
        key = "land_salt_" + name
        assert head[key] + end[key] == pytest.approx(total[key], abs=1e-9)
    assert head["land_salt_held_end"] == end["land_salt_held_start"]
    assert end["land_salt_held_end"] == total["land_salt_held_end"]


@pytest.mark.parametrize("change,match", [
    ("store", "store volumes"), ("source", "source rates"), ("source name", "law"),
    ("unit", "concentration_unit"), ("land law", "law"), ("time", "time"),
    ("dt", "timestep"), ("scheme", "scheme"), ("variance", "variance"),
    ("node IDs", "grid"), ("channel IDs", "grid"), ("pool IDs", "grid"),
    ("qext order", "grid"), ("cell geometry", "grid"), ("basin geometry", "grid"),
    ("transport grid", "transport grid"), ("water volume", "water inventory"),
    ("water time", "water time"), ("inventory", "salt inventory"),
    ("missing inventory", "salt inventory"), ("transport counter", "transport counters"),
    ("version", "version"), ("store_start", "store_start"),
])
def test_incompatible_restart_is_rejected_before_advancing(change, match):
    water, src, grid = fixture()
    opts = options("soil-store+groundwater")
    _, _, state, _ = qd.run(water, src, grid, 0, SPLIT, [], 10., **opts)
    saved = snapshot(state)
    # A Python snapshot intentionally shares its immutable network; create a
    # distinct candidate grid so the mismatch does not alter the saved grid.
    grid = copy.deepcopy(grid)
    if change == "store": opts["stores"] = {102: 1801.}
    elif change == "source": opts["sources"] = {102: .26}
    elif change == "source name": opts["land"] = "soil-store+peat"
    elif change == "unit": opts["concentration_unit"] = "limiting-conductance-kappa"
    elif change == "land law": opts["land"] = "prescribed"
    elif change == "time": saved._land_restart.at += DT
    elif change == "dt": grid.dt += 1
    elif change == "scheme": opts["scheme"] = "upwind"
    elif change == "variance": opts["variance"] = True
    elif change == "node IDs": grid.node_ids[1] = 999
    elif change == "channel IDs": grid.channel_ids.reverse()
    elif change == "pool IDs": grid.pool_names[0] = "other"
    elif change == "qext order": grid.qext_names[2], grid.qext_names[3] = grid.qext_names[3], grid.qext_names[2]
    elif change == "cell geometry": grid.net.length[0] += 1
    elif change == "basin geometry": grid.net.basins[0].bank_node[0] = 2
    elif change == "transport grid": saved.net = copy.deepcopy(saved.net); saved.net.dispersion[0] += 1
    elif change == "water volume": water.volume[SPLIT, 0] += 1
    elif change == "water time": water.t0 += DT
    elif change == "inventory": saved._land_restart.model.s[0] = np.nan
    elif change == "missing inventory": saved._land_restart.model.s = None
    elif change == "transport counter": saved.inn = np.nan
    elif change == "version": saved._land_restart.version = 999
    elif change == "store_start": opts["store_start"] = {102: 1.}
    before = state.mass(), state._land_restart.model.s.copy(), state._land_restart.at
    with pytest.raises(ValueError, match=match):
        qd.run(water, src, grid, SPLIT, STEPS, [], start=saved, **opts)
    assert state.mass() == before[0] and state._land_restart.at == before[2]
    np.testing.assert_array_equal(state._land_restart.model.s, before[1])


@pytest.mark.parametrize("kind", ["salt-balance", "soil-store"])
def test_legacy_transport_snapshot_cannot_invent_land_history(kind):
    water, src, grid = fixture()
    state = Transport(grid.net, water.volume[0], water.pool_volume[0], basin_volume=[water.basin_volume[0][0]])
    with pytest.raises(ValueError, match="legacy.*prescribed.*complete land restart"):
        qd.run(water, src, grid, 0, STEPS, [], start=state, **options(kind))


def test_prescribed_land_retains_legacy_snapshot_behavior():
    water, src, grid = fixture()
    _, _, whole, _ = qd.run(water, src, grid, 0, STEPS, [], 10., every=1)
    _, _, first, _ = qd.run(water, src, grid, 0, SPLIT, [], 10., every=1)
    assert not hasattr(first, "_land_restart")
    _, _, tail, _ = qd.run(water, src, grid, SPLIT, STEPS, [], start=snapshot(first), every=1)
    assert_transport_equal(tail, whole)


def test_land_inventory_ledger_can_be_archived_as_json():
    water, src, grid = fixture()
    _, _, _, check = qd.run(water, src, grid, 0, STEPS, [], 10., **options('soil-store'))
    # The pass/fail flag in an archive must be a Python bool, not numpy.bool_.
    passed = abs(check['land_salt_unaccounted']) < 1e-8
    decoded = json.loads(json.dumps({'check': check, 'passed': passed}, allow_nan=False))
    assert decoded['passed'] is True
