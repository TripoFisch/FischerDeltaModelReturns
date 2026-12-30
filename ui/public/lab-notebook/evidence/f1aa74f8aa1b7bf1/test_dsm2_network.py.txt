"""DWR's Delta read from a finished HYDRO run for our own solver
(fdmr_plugins.dsm2.network): HYDRO's grid as HYDRO computes on it (#143),
and its external flows at each record's time (#138)."""

import numpy as np
import pytest

h5py = pytest.importorskip("h5py")

from fdmr_plugins.dsm2 import network  # noqa: E402
from fdmr_plugins.tidal_network import Network, Run, hydro_grid, refine  # noqa: E402

FT, CFS = network.FT, network.CFS
N = 6  # records


def tidefile(path, theta=0.6):
    """A small HYDRO tidefile: channel 5 from node 1 to node 2, 2000 ft, with
    two reaches (five virtual sections, three computational points); the
    level held at node 2; a river into node 1; a pond at node 2, with a
    pump straight out of it."""
    rng = np.random.default_rng(3)
    with h5py.File(path, "w") as f:
        h = f.create_group("hydro")
        i = h.create_group("input")
        i["scalar"] = np.array([(b"theta", str(theta).encode())], dtype=[("name", "S32"), ("value", "S32")])
        i["channel"] = np.array([(5, 2000, 0.03, 1, 2)],
                                dtype=[("chan_no", "<i4"), ("length", "<i4"), ("manning", "<f8"), ("upnode", "<i4"), ("downnode", "<i4")])
        i["gate"] = np.zeros(0, dtype=[("name", "S32"), ("from_obj", "S32"), ("from_identifier", "S32"), ("to_node", "<i4")])
        i["reservoir_vol"] = np.array([(b"pond", -10.0, 100.0), (b"pond", 10.0, 120.0)],
                                      dtype=[("res_name", "S32"), ("elev", "<f8"), ("area", "<f8")])
        i["reservoir_connection"] = np.array([(b"pond", 2, 500.0, 400.0)],
                                             dtype=[("res_name", "S32"), ("node", "<i4"), ("coef_in", "<f8"), ("coef_out", "<f8")])
        g = h.create_group("geometry")
        rows = []
        for v, width in enumerate([100.0, 60.0, 90.0, 40.0, 80.0]):  # the middles (2nd, 4th) narrower
            for e in (-10.0, 10.0):
                rows.append((1, v + 1, e, width, width + 2.0 * (e + 10.0)))
        g["virtual_xsect"] = np.array(rows, dtype=[("chan_no", "<i4"), ("vsecno", "<i4"), ("elevation", "<f8"),
                                                   ("width", "<f8"), ("wet_p", "<f8")])
        g["hydro_comp_point"] = np.array([(1, 1, 0.0), (2, 1, 1000.0), (3, 1, 2000.0)],
                                         dtype=[("comp_index", "<i4"), ("channel", "<i4"), ("distance", "<f8")])
        g["channel_bottom"] = np.array([[-10.0], [-10.0]], dtype=np.float32)  # (2, channels) ft
        g["reservoir_names"] = np.array([b"pond"])
        g["reservoir_node_connect"] = np.array([(b"pond", 2, b"node")],
                                               dtype=[("res_name", "S32"), ("ext_node_no", "<i4"), ("connection_type", "S32")])
        g["qext"] = np.array([(b"river", b"1", 2), (b"pump", b"pond", 3)],
                             dtype=[("name", "S32"), ("attach_obj_name", "S32"), ("attached_obj_type", "<i4")])
        g["node_flow_connections"] = np.array([(b"qext", 1, 1)],
                                              dtype=[("flow_type", "S32"), ("ext_node_no", "<i4"), ("flow_index", "<i4")])
        g["stage_boundaries"] = np.array([(b"tide", 1, 2)], dtype=[("name", "S32"), ("index", "<i4"), ("node", "<i4")])
        d = h.create_group("data")
        shapes = {"channel flow": (1, 2), "channel stage": (1, 2), "reservoir flow": (1,), "reservoir height": (1,),
                  "inst qext flow": (2,), "qext flow": (2,), "inst water surface": (3,), "inst flow": (3,)}
        for name, shape in shapes.items():
            ds = d.create_dataset(name, data=rng.normal(5.0, 1.0, (N, *shape)).astype(np.float32))
            ds.attrs["start_time"] = np.array([b"2026-08-01 00:00:00"])
            ds.attrs["interval"] = np.array([b"5min"])


def test_hydros_grid_is_its_computational_points_and_its_reaches_middles(tmp_path):
    tidefile(tmp_path / "hydro.h5")
    net, run = network.read(tmp_path / "hydro.h5", 1, 3)
    (_, _, length, _, secs), = net.channels
    assert length == pytest.approx(2000 * FT)
    # Points at the 1st, 3rd and 5th virtual sections; the 2nd and 4th at the reaches' middles.
    assert [s[1][0] for s in secs] == pytest.approx([100 * FT, 90 * FT, 80 * FT])
    assert [s[1][0] for s in net.midpoints[0]] == pytest.approx([60 * FT, 40 * FT])
    # The start: HYDRO's own level and flow at each computational point.
    with h5py.File(tmp_path / "hydro.h5") as f:
        ws, q = f["hydro/data/inst water surface"][1], f["hydro/data/inst flow"][1]
    zs, qs = run.initial[1][0]
    assert zs == pytest.approx(ws * FT) and qs == pytest.approx(q * CFS)


def test_external_flows_are_kept_at_each_records_time(tmp_path):
    # #138: `run.qext` holds HYDRO's "inst qext flow" from the window's start.
    # A flow at a node is handed over at each step's end, as HYDRO adds it
    # (netbnd.f90); one into a reservoir weighted theta at the step's end and
    # 1 - theta at its start, as HYDRO's reservoirs take it (reservoirs.f90).
    theta = 0.6
    tidefile(tmp_path / "hydro.h5", theta)
    net, run = network.read(tmp_path / "hydro.h5", 1, 3)
    with h5py.File(tmp_path / "hydro.h5") as f:
        inst = f["hydro/data/inst qext flow"][1:5].astype(float) * CFS
    assert run.theta == theta
    assert run.qext == pytest.approx(inst)
    (node, river), = run.inflow
    assert net.node_ids[node] == 1 and river == pytest.approx(inst[1:, 0])
    pump = next(s for e, k, s in run.params if e == 0 and k == net.pools[0][2])
    assert pump == pytest.approx(theta * inst[1:, 1] + (1 - theta) * inst[:-1, 1])


def test_hydro_grid_takes_every_other_virtual_section():
    pts, mid = hydro_grid(list("abcde"))
    assert pts == ["a", "c", "e"] and mid == ["b", "d"]
    with pytest.raises(ValueError, match="odd number"):
        hydro_grid(list("abcd"))


def _channel(widths):
    return [([-5.0, 5.0], [w, w], [w, w + 20.0]) for w in widths]


def test_refining_puts_the_middles_among_the_points():
    # A refined channel is mixed from all its sections in order along it,
    # middles among points; one left as it is keeps its middles.
    net = Network(3, [(0, 1, 1000.0, 0.03, _channel([100.0, 80.0])), (1, 2, 200.0, 0.03, _channel([50.0, 50.0]))],
                  [], [], [1, 2, 3], [1, 2], [], [], midpoints=[_channel([20.0]), _channel([40.0])])
    run = Run(0, 300.0, 1, 0.6, initial=([0.0] * 3, [([0.0, 0.0], [1.0, 3.0]), ([0.0, 0.0], [0.0, 0.0])], []))
    net2, run2 = refine(net, run, max_dx=250.0)
    secs = net2.channels[0][4]
    assert [s[1][0] for s in secs] == pytest.approx([100.0, 60.0, 20.0, 50.0, 80.0])
    assert run2.initial[1][0][1] == pytest.approx([1.0, 1.5, 2.0, 2.5, 3.0])
    assert net2.midpoints == [[], _channel([40.0])]


def test_the_solver_takes_middles_for_every_channel_or_none():
    import fdmr_py

    chan = (0, 1, 1000.0, 0.03, _channel([50.0, 50.0]))
    args = (2, [chan], [], [], [], ([1.0, 1.0], [([1.0, 1.0], [0.0, 0.0])], []), 300.0, 2, 1, 0.6, 1e-8,
            [(1, [1.0, 1.0])], [(0, [10.0, 10.0])], [])
    plain = fdmr_py.saint_venant_run(*args, points=True)[3]
    narrow = fdmr_py.saint_venant_run(*args, points=True, midpoints=[_channel([10.0])])[3]
    # The water held at the start, 6 m deep: the reach's area a quarter of
    # each end's (300 m2) and half its middle's (60 m2), over 1000 m.
    assert plain[0][-1] == pytest.approx(1000.0 * 300.0)
    assert narrow[0][-1] == pytest.approx(1000.0 * (0.25 * 300.0 * 2 + 0.5 * 60.0))
    with pytest.raises(ValueError, match="middle section"):
        fdmr_py.saint_venant_run(*args, midpoints=[_channel([10.0, 10.0])])


def test_replayed_pump_carries_the_hydraulic_weights_through_refinement(tmp_path):
    from types import SimpleNamespace

    from fdmr_plugins.transport import state

    tidefile(tmp_path / "hydro.h5", theta=0.7)
    net, run = network.read(tmp_path / "hydro.h5", 1, 3)
    # Changing the channel scheme does not change already supplied pool forcing.
    net, run = refine(net, run, max_dx=1e5, substeps=1, theta=0.9)
    expected = next(s for e, k, s in run.params if e == 0 and k == net.pools[0][2])
    points = SimpleNamespace(q=[np.ones((4, 2))], volume=np.ones((4, 1)))
    water = state.from_solver(net, run, np.ones((3, 3)), points, qext_pool=[-1, 0], dtype=np.float64)
    np.testing.assert_allclose(water.qext[1:, 1], expected)
    np.testing.assert_allclose(water.qext[1:, 0], 0.9 * run.qext[1:, 0] + 0.1 * run.qext[:-1, 0])
