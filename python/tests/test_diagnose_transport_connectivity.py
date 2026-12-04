"""Closed-end covariance preserves open routes and cannot infer missing as zero."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.transport import Network
from fdmr_plugins.transport.assimilate import along_channels

PATH = Path(__file__).resolve().parents[2] / "tools/validation/assimilation/diagnose_transport_connectivity.py"
SPEC = importlib.util.spec_from_file_location("diagnose_transport_connectivity", PATH)
graph = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(graph)


def fixture():
    net = Network(3, [0, 0, 1], [1, 2, 2], [1000.] * 3, [0.] * 3, cell_length=500.)
    return net, [("A", 0, 500.), ("B", 1, 500.)]


def test_open_graph_matches_existing_geometry_and_gate_cut_keeps_parallel_route():
    net, points = fixture()
    opened = np.zeros((3, 2), dtype=bool)
    old = along_channels(net, [(p[1], p[2]) for p in points])
    new = graph.distances(net, points, opened, [])
    for key in old:
        np.testing.assert_array_equal(new[key], old[key])
    opened[1, 0] = True  # Close only B's end at the already collapsed shared junction.
    cut = graph.distances(net, points, opened, [])
    assert cut["points"][0, 1] == 2000.  # Alternate open branch remains.
    assert cut["nodes"][0, 0] == 500.  # A's open connection at the same node stays.
    opened[1, 1] = True
    isolated = graph.distances(net, points, opened, [])
    assert np.isinf(isolated["points"][0, 1])
    np.testing.assert_array_equal(isolated["cells"][1, net.first[1]:net.first[1] + net.n[1]], [250., 250.])


def test_pool_openings_are_separate_and_gauge_interpolation_is_guarded():
    net, points = fixture()
    pool_net = Network(3, [0, 1], [1, 2], [1000.] * 2, [0.] * 2,
                       pools=1, openings=[(0, 0), (0, 2)], cell_length=500.)
    near = [("A", 0, 500.)]
    values = graph.distances(pool_net, near, np.zeros((2, 2), bool), [True, False])
    assert values["pools"][0, 0] == pytest.approx(1500.000001, abs=1e-10)
    closed = np.zeros((3, 2), bool)
    closed[1, 0] = True
    _, receipt = graph.gain(net, [("at_gate", 1, 0.)], closed, np.array([], bool), 10000., .25)
    assert not receipt["graph_changed"]
    assert receipt["observer_guards"] == [{"gauge": "at_gate", "channel_index": 1, "side": 0}]


def test_only_complete_finite_preorigin_flow_can_close_a_connection():
    flow = np.zeros((8, 3, 2))
    flow[2, 1, 0] = np.nan
    flow[1:4, 2, 1] = 2.
    water = SimpleNamespace(flow=flow, opening_flow=np.zeros((8, 1)))
    masks, report = graph.history_masks(water, 3, 3, 1e-6)
    assert not masks["channel_ends"][1, 0] and not masks["channel_ends"][2, 1]
    assert report["channel_ends"]["unknown"] == [[1, 0]]
    flow[4:] = 1e9  # Future flows cannot change pre-origin connectivity.
    changed, _ = graph.history_masks(water, 3, 3, 1e-6)
    np.testing.assert_array_equal(changed["channel_ends"], masks["channel_ends"])
    incomplete, report = graph.history_masks(water, 1, 3, 1e-6)
    assert not incomplete["channel_ends"].any() and report["channel_ends"]["expected_records"] == 3
