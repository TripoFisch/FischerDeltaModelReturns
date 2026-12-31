import math

import numpy as np
import pytest
from spread import channels, harmonic, storage, transfer


def test_equal_and_unequal_forks():
    g = [(-1, 1, 1.0), (-2, 1, 3.0), (-3, 1, 2.0)]
    w = harmonic(g, {"a": 1, "b": 2, "c": 3, "d": 4})
    assert w["d"] == {}
    assert w["a"] == pytest.approx({"b": 0.6, "c": 0.4})
    assert transfer(w["a"], {"b": 2.0, "c": 2.0}) == 2.0
    assert transfer(w["a"], {"b": 1.0, "c": 6.0}) == pytest.approx(3.0)


def test_stop_at_first_observed_station():
    g = [(-1, 1, 1.0), (-2, 1, 1.0), (-2, 2, 1.0), (-3, 2, 1.0), (-4, 3, 1.0)]
    w = harmonic(g, {"a": 1, "b": 2, "c": 3, "d": 4})
    assert w["a"] == {"b": 1.0} and w["d"] == {}
    assert transfer(w["a"], {}) is None
    with pytest.raises(ValueError):
        harmonic(g, {"a": 1, "alias": 1})


def test_pool_limit_excludes_gates_and_subcells():
    pools = [
        {"id": "open", "nodes": [1, 2]},
        {"id": "wet:1", "nodes": [3, 4]},
        {"id": "gate", "nodes": [2, 3]},
    ]
    geo = {
        "elements": [
            {
                "id": n,
                "width_m": 10,
                "bottom_m": [-2, -2],
                "dispersion_m": 4,
                "start_m": 0,
                "end_m": 20,
                "up": n,
                "down": n + 4,
            }
            for n in range(1, 5)
        ],
        "pools": pools,
        "gates": [{"pool": "gate"}, {"channel": 4}],
    }
    graph, names = channels(geo, True)
    assert names == ["open"] and len(graph) == 6
    assert graph[0] == (-1, 1, 8)
    assert harmonic(graph, {"a": 1, "b": 2, "c": 3})["a"] == {"b": 1.0}
    assert not harmonic(channels(geo, False)[0], {"a": 1, "b": 2})["a"]


def test_exact_store_and_gaps():
    hours = np.arange(1.0, 13.0)
    expected = hours - 25.0 * (1.0 - np.exp(-hours / 25.0))
    np.testing.assert_allclose(storage(hours, hours), expected)
    assert storage([6, 12], [6.0, 12.0])[-1] == pytest.approx(expected[-1])
    with pytest.raises(ValueError):
        storage([1, 8], [2.0, 4.0])
    assert math.isclose(storage([1, 2], [0.0, 0.0])[-1], 0.0)
