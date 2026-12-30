import numpy as np
import pytest
from clock_phase import PERIOD, blocks, pairs, wrap
from clock_routes import graph, paths


@pytest.mark.parametrize("lag", [-105, 0, 90])
def test_clock(lag):
    t = np.arange(480.0) * 15.0

    def wave(z):
        return (
            40 + 60 * np.cos(2 * np.pi * z / PERIOD) + 12 * np.sin(np.pi * z / PERIOD)
        )

    a = wave(t) + 0.005 * t
    b = wave(t - lag) + 0.003 * t
    z = pairs(np.column_stack([a, b]))[0]
    assert z["lag"] == pytest.approx(lag, abs=1.0e-8) and z["shift"] == lag
    assert z["stable"] and z["omission"] < 1.0e-8


def test_wrapping():
    assert wrap(PERIOD - 15) == pytest.approx(-15)
    assert wrap(-PERIOD + 15) == pytest.approx(15)
    assert set(blocks(299)) == {0, 1, 2}
    assert set(blocks(480)) == set(range(5))


def test_support():
    x = np.ones((480, 2))
    x[:96, 0] = np.nan
    y = pairs(x)[0]
    assert not y["stable"] and y["shift"] is None
    x[96, 0] = np.nan
    assert not pairs(x)


def test_pair():
    edges = graph(
        [{"id": 3, "up": 7, "down": 9, "start_m": 20.0, "end_m": 120.0}],
        [
            {"site": "A", "channel": 3, "fraction": 0.25},
            {"site": "B", "channel": 3, "fraction": 0.75},
        ],
    )
    assert paths(edges, "A")["B"] == (50.0, (3,))
    assert paths(edges, "B")["A"] == (50.0, (-3,))
