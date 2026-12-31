"""Synthetic controls for withholding, barriers and mixing."""
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_supply_graph_20261231 import supply


def two_basins():
    return SimpleNamespace(
        x=np.array([0., 1., 0., 1., 1.01, 1.01, 2.]),
        y=np.array([0., 0., 1., 1., 0., 1., 0.]),
        tri=np.array([[0, 1, 2], [2, 1, 3], [4, 5, 6]]),
        depth_m=np.array([1., 3., 2., 7., 10., 10., 11.]))


@pytest.mark.parametrize("power", supply.POWERS.values())
def test_no_crossing_no_self_and_constant_recovery(power):
    lap = supply.laplacian(two_basins(), power)
    np.testing.assert_allclose(lap @ np.ones(7), 0, atol=1e-12)
    graph, basins, diag = supply.reduce_graph(lap, [0, 1, 3, 4])
    assert diag["components"] == 2
    w = supply.station_weights(graph, basins, np.array([True, False, True, True]))
    np.testing.assert_allclose(w.diagonal(), 0)
    np.testing.assert_allclose(w[:, [1, 3]], 0)
    np.testing.assert_allclose(w @ np.full(4, 7.), [7, 7, 7, 0])
    assert 0 < w[1, 0] < 1 and 0 < w[1, 2] < 1
    np.testing.assert_allclose(w @ [4., 22., 15., 25.], [15., 4*w[1,0]+15*w[1,2], 4., 0.])


def test_no_unmonitored_component_in_solve():
    lap = supply.laplacian(two_basins(), 1)
    graph, basins, diag = supply.reduce_graph(lap, [0, 3])
    np.testing.assert_allclose(supply.station_weights(graph, basins, np.array([True, True])),
                               [[0, 1], [1, 0]])


def test_reject_duplicate_and_dry_edges():
    c = two_basins()
    with pytest.raises(ValueError, match="Duplicate"):
        supply.reduce_graph(supply.laplacian(c, 0), [0, 3, 3])
    c.depth_m[1] = 0.
    with pytest.raises(ValueError, match="Dry"):
        supply.laplacian(c, 1)
