import numpy as np
import pytest
from arrival_cases import END, PREFIX, prepare
from duration import extend, ramp, regime, step


def test_plateau():
    q = np.r_[np.ones(24) * 10, np.ones(6) * 14]
    assert step(q) == 1.0
    q[-1] = 19.0
    assert step(q) == 0.0
    q[-2:] = np.nan
    assert step(q) == 0.0
    assert step(np.ones(30)) == 0.0


def test_directional():
    assert ramp(np.arange(25)) == 1.0
    assert ramp(np.arange(25) % 2) == 0.0
    q = np.arange(25, dtype=float)
    q[2] = np.nan
    assert ramp(q) == 0.0
    assert ramp(np.ones(25)) == 0.0


def test_supplemental_boundary_and_unchanged_history():
    q = {
        "u": np.arange(END, dtype=float),
        "v": np.arange(END, dtype=float) % 24,
        "y": np.ones(END) * 100,
    }
    r = {"target": "y", "dist_m": {"u": 36000.0, "v": 72000.0}}
    p = prepare("toy", r, q)
    with pytest.raises(ValueError):
        extend(p, p, {"u": 1.0})
    a = regime(p)
    assert np.array_equal(a["role"].forecast, a["transit"].forecast)
    for z in q.values():
        z[PREFIX:] = 99999
    b = regime(prepare("toy", r, q))
    for k, case in a.items():
        assert case.balance["error"] < 1.0e-12
        assert case.balance == b[k].balance
        assert np.array_equal(case.forecast, b[k].forecast)
