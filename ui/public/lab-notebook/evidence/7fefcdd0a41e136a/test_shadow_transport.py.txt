"""HYDRO warm-up, conservative restart and our solver's own water (#227)."""

import h5py
import numpy as np
import pytest

from fdmr_plugins import tidal_network
from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.dsm2.network import CFS, FT
from fdmr_plugins.transport import Basin, Network, Transport
from fdmr_plugins.transport.state import State


def grid(ids, channels, up, down, lengths, pools=(), basins=()):
    net = Network(len(ids), up, down, lengths, [0] * len(up), len(pools), [], [ids.index(2)], 100,
                  list(basins))
    return qd.Grid(net, ids, channels, list(pools), ["creek"], np.array([ids.index(1)]),
                   np.array([False]), [], np.array(lengths) / FT, 0, 300)


RIVER = ("river", "creek", 1)


def test_restart_conserves_each_common_channel_and_pool_by_identity():
    from fdmr_plugins.dsm2.shadow_transport import transfer

    before = grid([1, 2, 3], [10, 20], [0, 1], [1, 2], [200, 200], ["a", "b"])
    warm = Transport(before.net, [20, 50], [3, 4])
    warm.c[:] = [1, 7, 2, 8]
    warm.cp[:] = [3, 9]
    warm.cn[:] = [7, 5, 2]
    # Pool and channel reordering, different starting water, and 2 -> 3 cells.
    basin = Basin(2, [0], [1], [0], [1])
    after = grid([2, 1, 3, ("river", "creek")], [20, RIVER, 10], [0, 3, 1], [2, 1, 0],
                 [200, 200, 300], ["b", "a"], [basin])
    water = State(0, 300, np.zeros((1, 3, 2)), np.array([[50, 8, 40]]), np.array([[2, 6]]),
                  np.empty((1, 0)), np.zeros((1, 1)), [np.array([[6, 0]])], [np.zeros((1, 2))])
    resumed, check = transfer(before, warm, after, water, {"creek": 1})
    np.testing.assert_allclose(resumed.channel_conc(2), [0.5, 2, 3.5])
    np.testing.assert_allclose(resumed.channel_conc(0), [2, 8])
    np.testing.assert_allclose(resumed.cp, [18, 1.5])
    np.testing.assert_allclose(resumed.cn, [5, 7, 2, 7])
    np.testing.assert_allclose(resumed.channel_conc(1), [7, 7])
    np.testing.assert_allclose(resumed.cb[0], [7, 0])
    assert resumed.mass() == pytest.approx(warm.mass() + 7 * (8 + 6))
    assert check["river_mass"] == 56 and check["ground_mass"] == 42
    assert abs(check["unaccounted"]) < 1e-10

    # A warm reach cannot silently disappear in a later network.
    after.channel_ids[0] = 99
    with pytest.raises(ValueError, match="20"):
        transfer(before, warm, after, water, {"creek": 1})


def write_tidefile(tidefile, flows):
    with h5py.File(tidefile, "w") as f:
        inp = f.create_group("hydro/input")
        inp["channel"] = np.array([(10, 1, 2, 200 / FT, 5.0)],
                                  dtype=[("chan_no", "i4"), ("upnode", "i4"), ("downnode", "i4"),
                                         ("length", "f8"), ("dispersion", "f8")])
        inp["reservoir_vol"] = np.empty(0, dtype=[("res_name", "S8"), ("elev", "f8"), ("area", "f8")])
        geo = f.create_group("hydro/geometry")
        geo["reservoir_names"] = np.empty(0, dtype="S8")
        geo["reservoir_node_connect"] = np.empty(0, dtype=[("res_name", "S8"), ("ext_node_no", "i4")])
        geo["stage_boundaries"] = np.array([(2,)], dtype=[("ext_node_no", "i4")])
        geo["qext"] = np.array(flows,
                               dtype=[("name", "S8"), ("attached_obj_type", "i4"), ("attach_obj_name", "S8")])
        d = f.create_group("hydro/data")
        d["channel flow"] = np.ones((2, 1, 2)) / CFS
        d["channel flow"].attrs["start_time"] = [b"1969-12-31 16:00:00"]  # UTC epoch in DSM2's PST
        d["channel flow"].attrs["interval"] = [b"5min"]
        d["channel avg area"] = np.full((2, 1), 3000 / (200 * FT**2))
        d["reservoir height"] = d["reservoir flow"] = np.empty((2, 0))
        d["qext flow"] = np.ones((2, len(flows))) / CFS


def test_warmup_without_any_external_flow_columns(tmp_path):
    tf = tmp_path / "sea.h5"
    write_tidefile(tf, [])
    g = qd.grid(tf)
    src = qd.Sources({}, {}, [])
    _, _, tr, check = qd.run(tf, src, g, 0, 1, [], conc0=0)
    assert tr.mass() == 0 and check["unaccounted"] == 0


def test_solver_samples_at_window_start_and_carries_load_from_the_river_head(tmp_path, monkeypatch):
    from fdmr_plugins.dsm2 import shadow_transport

    tidefile = tmp_path / "warm.h5"
    write_tidefile(tidefile, [(b"creek", 2, b"1")])
    monkeypatch.setattr(qd, "qual_start", lambda _: (0, 0.0))
    monkeypatch.setattr(qd, "stations_from", lambda _, g: [("MOUTH", g.channel_ids.index(10), 200)])

    def sources(_, g, times, tool):
        return qd.Sources({"creek": times / 300.0 * 9.0}, {}, ["creek"])

    monkeypatch.setattr(qd, "sources", sources)
    ch = [(0, 1, 200, 0.03, []), (2, 0, 200, 0.03, [])]
    net = tidal_network.Network(3, ch, [], [], [1, 2, ("river", "creek")], [10, RIVER], [], [])
    # Two one-cell blocks at the sea, one taking water each step and one never wet.
    net.flooded = [(1, 1, 10.0, [0.0], [0.03], [(1, [(0, 0)])])] * 2
    run = tidal_network.Run(300, 300, 3, 0.6, [(1, [0] * 3)], [(2, [1] * 3)],
                            qext=np.ones((4, 1)), qext_names=["creek"])
    z = [np.array([[i, 99., i + 2] for i in range(4)]), np.zeros((4, 2))]
    points = tidal_network.Points(z, [np.ones((4, 2))] * 2, np.zeros((4, 2, 2)), np.full((4, 2), 3000.0))
    points.blocks = [tidal_network.BlockWater(np.array([[50], [125], [200], [275]]), np.array([[0], [75], [75], [75]])),
                     tidal_network.BlockWater.empty(4, 1, 1)]
    args = tidefile, 1, net, run, np.empty((3, 0)), points, [], None, None
    kwargs = {"rivers": [{"reach": "creek", "node": 1}]}
    prepared = shadow_transport.prepare(*args, **kwargs)
    initial_mass = prepared.initial.mass()
    assert prepared.water.records == 4
    assert initial_mass == pytest.approx(prepared.checks["transfer"]["mass_start"])
    assert prepared.stations[0][0] == "MOUTH"
    result = shadow_transport.solve(*args, **kwargs)
    # An off-quarter warm restart is retained. Publication takes exact UTC quarters.
    np.testing.assert_equal(result.times, [300, 900])
    np.testing.assert_equal(result.channel_level, [[1., 0.], [3., 0.]])
    assert result.channel_ec.shape == (2, 2) and result.pool_ec.shape == (2, 0)
    np.testing.assert_allclose(result.channel_ec[0], [0.9, 9])
    assert result.grid.node_ids[result.grid.qext_at[0]] == ("river", "creek")
    np.testing.assert_allclose(result.grid.net.dispersion, [5 * FT, 5 * FT])
    flowing, dry = result.basin_ec
    assert flowing[0, 0] == 0 and flowing[-1, 0] > 0
    assert dry.shape == flowing.shape and dry.strides == (0, 0) and dry.max() == 0
    assert result.stations[0][0] == "MOUTH" and result.station_ec.shape == (2, 1)
    assert result.station_ec[0, 0] == 0 and result.station_ec[-1, 0] > 0
    assert result.channel_ec[-1, 1] > 9
    assert result.checks["solver"]["in"] == pytest.approx(300 * (18 + 27 + 36))
    assert abs(result.checks["solver"]["unaccounted"]) < 1e-6
    assert prepared.initial.mass() == initial_mass
    np.testing.assert_allclose(prepared.initial.cb[0], [0.])
    run.qext_names = ["another inflow"]
    with pytest.raises(ValueError, match="order"):
        shadow_transport.solve(*args, **kwargs)
