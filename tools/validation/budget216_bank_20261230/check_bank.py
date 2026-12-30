import numpy as np
import pytest
from arrival_cases import END, PREFIX, prepare
from bank_test import FACTOR, MODES, side, stored


def test_steady_and_signed():
    for anchor in (-3.0, 0.0, 14.0):
        for mode in MODES:
            q = np.full(96, anchor)
            y, record = side(q, q, anchor, 24, mode)
            assert np.allclose(y, q)
            assert record["start"] == pytest.approx(record["end"])


def test_pulse_collected_and_released():
    q = np.full(300, 20.0)
    q[0] += 20
    for mode in MODES:
        y, b = side(q, np.full(300, 20.0), 20.0, 3.0, mode)
        assert y[0] < q[0] and y[1] > q[1]
        assert np.sum(y) == pytest.approx(np.sum(q))
        assert b["end"] == pytest.approx(b["start"], abs=1.0e-12)
        assert b["captured"] == pytest.approx(b["released"])


def test_no_borrowing_or_overflow():
    q = np.array([5.0, 50.0, 5.0, 5.0])
    y, b = side(q, np.ones(4) * 15.0, 10.0, 4.0, "valve")
    assert y[0] == 5 and y[1] == 46
    assert y[2] == 9 and y[3] == 5.0
    assert b["maximum"] == pytest.approx(4.0 * FACTOR)
    assert b["end"] == 0.0


def test_exchange_identical():
    r = {"target": "y", "dist_m": {"x": 36000.0}}
    q = {"x": np.arange(END, dtype=float) % 24 + 10.0, "y": np.full(END, 10.0)}
    a = stored(prepare("toy", r, q))
    for v in q.values():
        v[PREFIX:] = 1.0e10
    b = stored(prepare("toy", r, q))
    for k in MODES:
        assert np.array_equal(a[k].forecast, b[k].forecast)
        for m in ("gain", "loss", "input"):
            assert a[k].balance[m] == a["plateau"].balance[m]
        assert a[k].balance["error"] < 1.0e-10
