from types import SimpleNamespace

import numpy as np
import pytest
from plume import Current, propagate, survival


def advance(e, a, b, first=(0,), last=(2,), clock=True, vol=(1.0, 1.0, 1.0)):
    x = np.asarray(e, dtype=float)
    v = np.asarray(vol)
    return propagate(
        x,
        v,
        v,
        np.ones_like(x),
        np.zeros_like(x),
        np.array(a),
        np.array(b),
        np.array(first),
        np.array(last),
        1.0,
        np.zeros_like(x) if clock else None,
    )


def test_signed_faces():
    net = SimpleNamespace(
        cells=5,
        first=np.array([0, 3]),
        n=np.array([3, 2]),
        channel_of=np.array([0, 0, 0, 1, 1]),
    )
    c = Current(net)
    left, right = c.outflow([[-3.0, 3.0], [1.0, 1.0]])
    np.testing.assert_allclose(left, [3, 1, 0, 0, 0])
    np.testing.assert_allclose(right, [0, 1, 3, 1, 1])


def test_two_sided_and_reversing():
    e, loss, exported, *_ = advance([0, 1, 0], [0, 0.3, 0], [0, 0.4, 0])
    np.testing.assert_allclose(e, [0.3, 0.3, 0.4])
    assert not loss.any() and not exported
    z, _, _, *_ = advance(e, [0, 0, 0.5], [0.5, 0, 0])
    np.testing.assert_allclose(z, [0.15, 0.65, 0.2])


def test_terminal_and_substeps():
    e, d, x, err, n = advance(
        [0, 1, 0], [0, 0, 0], [0, 1.0, 0], first=(0, 2), last=(1, 2)
    )
    np.testing.assert_allclose(e, [0, 0.25, 0])
    assert n == 2 and x == 0.75 and err < 1.0e-12 and not d.any()


def test_zero_volume():
    out, d, *_ = advance([1, 1, 0], [0, 0, 0], [0, 0, 0], vol=(0.0, 1.0, 1.0))
    np.testing.assert_allclose(out, [0, 1, 0])
    np.testing.assert_allclose(d, [1, 0, 0])
    with pytest.raises(ValueError):
        advance([1, 1, 0], [0, 0, 0], [1, 0, 0], vol=(0.0, 1.0, 1.0))


def test_exact_decay_when_still():
    e = np.array([2.0, 13.0, 900.0])
    v = np.full(3, 10.0)
    a = np.ones(3)
    half = e * survival(e, v, a, 150.0)
    full = e * survival(e, v, a, 300.0)
    np.testing.assert_allclose(full, half * survival(half, v, a, 150.0))
