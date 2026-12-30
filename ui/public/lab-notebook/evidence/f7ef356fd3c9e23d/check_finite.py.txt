import numpy as np
import pytest
from arrival_cases import END, PREFIX, prepare
from finite_boundary import MODES, continued, delays, future, paths, trial


def case(clock=3600.0 * 7.0, pulse=0.0):
    r = {"target": "y", "dist_m": {"x": clock}}
    x = np.ones(END) * 10.0
    x[PREFIX - 5 : PREFIX] = 10.0 + pulse
    return r, {"x": x, "y": np.ones(END) * 8.0}


def test_constant_flow():
    r, q = case()
    for value in trial(prepare("toy", r, q)).values():
        assert np.allclose(value.forecast, 8.0)
        assert value.balance["error"] < 1.0e-12


def test_stop_releases_only_existing_volume():
    r, q = case(3600.0 * 9.0, 4.0)
    p = prepare("toy", r, q)
    d = delays(p)
    w = np.array([0.0, 0.5, 0.5])
    alt = continued(p, w, d, "stop")
    seq = paths(alt, w, d).a
    assert np.allclose(seq[PREFIX + 4 : PREFIX + 9], 12.0)
    assert np.allclose(seq[PREFIX + 13 : PREFIX + 18], 12.0)
    assert np.allclose(seq[PREFIX + 18 :], 10.0)
    assert abs(np.sum(seq[PREFIX:] - 10.0) - 20.0) < 1.0e-11


def test_boundary_recovery():
    _r, q = case(3600.0 * 9.0, 4.0)
    for law in ("transit", "stop"):
        out = future(q["x"], PREFIX - 1, 10.0, 9.0, law)
        assert np.isclose(out[-1], 10.0)
    with pytest.raises(ValueError):
        future(q["x"], PREFIX - 1, 10.0, 9.0, "undocumented")


def test_cutoff_invariant():
    r, q = case(pulse=3.0)
    items = trial(prepare("toy", r, q))
    for v in q.values():
        v[PREFIX:] = 2.0e5
    alt = trial(prepare("toy", r, q))
    for m in MODES:
        assert np.array_equal(items[m].forecast, alt[m].forecast)
        assert items[m].balance == alt[m].balance


def test_missing_slow_path_reverts():
    r, q = case(clock=30.0 * 3600.0)
    q["x"][119:130] = np.nan
    p = prepare("toy", r, q)
    details = trial(p)["persistent"].balance["details"]
    assert details.get("one_path")
