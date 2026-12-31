import numpy as np
from turnover import changes, excess, smooth


def test_threshold():
    np.testing.assert_allclose(
        excess(np.full(4, 9.0), 10.0, np.array([0.0, 1.0, 2.0, -4.0]), 1.0),
        [9.0, 9.0, 10.5, 6.75],
    )
    np.testing.assert_allclose(
        excess(np.ones(2), 2.0, np.array([0.0, 5.0]), 0.0), [1.0, 7.0]
    )


def test_causality():
    np.testing.assert_allclose(
        smooth(np.array([0, 5, 25, 50]), np.array([0, 0, 0, 2]), 25.0),
        [0.0, 0.0, 0.0, 2 * (1 - np.exp(-1))],
    )


def test_turnover():
    ts = np.arange(-699, 1) * 3600
    t = np.array([0, 24, 49]) * 3600
    ref = np.full(3, 20.0)
    f = {
        "envelope_steady": ref,
        "level": ref,
        "agree": [20, 20, -3],
        "held": [20, 20, 10],
    }
    r = {"sites": [{"lag": 2}, {"lag": None}], "blocks": 28, "age": 0}
    assert all(
        np.array_equal(z, ref) for z in changes(f, t, 0, ts, ts * 0.0, r).values()
    )
    r["sites"][1]["lag"] = 1
    y = changes(f, t, 0, ts, ts * 0.0, r)
    assert all((v[:2] == 20).all() for v in y.values())
    assert y["addition"][-1] == 0 == y["excess"][-1]
    assert 0 < y["residence"][-1] < y["delay"][-1] < 20
