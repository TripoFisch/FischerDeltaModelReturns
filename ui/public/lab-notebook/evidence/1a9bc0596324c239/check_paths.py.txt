import numpy as np
import pytest
from arrival_cases import END, PREFIX, prepare, routed
from split_paths import FIXED, fit, mixture, parallel


def test_weight_fallback():
    for n in (20, 40):
        w, fallback = fit(np.zeros((n, 3)), np.arange(n, dtype=float))
        assert fallback
        assert np.array_equal(w, FIXED)


def test_constrained_simplex():
    x = np.tile(np.eye(3), (20, 1))
    w, fallback = fit(x, x[:, 1] * 5)
    assert not fallback
    assert np.allclose(w, [0.0, 1.0, 0.0])
    w, fallback = fit(x, x @ FIXED)
    assert np.allclose(w, FIXED)


def prefix():
    r = {"dist_m": {"x": 3600.0 * 10.5}, "target": "y"}
    q = np.arange(END, dtype=float) % 24
    return r, {"x": q, "y": np.roll(q, 8)}


def test_same_inputs_and_reproduced_mixture():
    r, q = prefix()
    p = prepare("toy", r, q)
    a = routed(p)
    b = mixture([a, a, a], FIXED)
    assert np.array_equal(a.a, b.a, equal_nan=True)
    with pytest.raises(ValueError):
        mixture([a, a, a], np.array([-1.0, 2.0, 0.0]))


def test_no_postcutoff_data():
    r, q = prefix()
    a = parallel(prepare("toy", r, q))
    for seq in q.values():
        seq[PREFIX:] = -1.0e9
    b = parallel(prepare("toy", r, q))
    for key, item in a.items():
        assert np.array_equal(item.forecast, b[key].forecast)
        assert item.balance == b[key].balance
        assert item.balance["error"] < 1.0e-12
