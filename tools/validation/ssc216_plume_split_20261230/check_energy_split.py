import numpy as np
from energy_split import propagate
from plume import survival


def run_case(q, w):
    a = np.array([2.0])
    v = np.array([4.0])
    z = np.zeros(1)
    idx = np.array([0])
    return propagate(
        a, v, v, np.ones(1), np.array([w]), z, np.array([q]), idx, idx, 1.0
    )


def test_still():
    e, _d, b, err, n = run_case(0.0, 0.0)
    z = np.array([2.0])
    np.testing.assert_allclose(e, z * survival(z, np.array([4.0]), np.ones(1), 1.0))
    assert b == 0 and n == 1 and err < 1.0e-12


def test_split():
    e, d, b, err, n = run_case(2.0, 2.0)
    before = np.array([3.0])
    mid = before * survival(before, np.array([4.0]), np.ones(1), 0.5)
    np.testing.assert_allclose(b, 0.5 * mid[0])
    np.testing.assert_allclose(e + d + b, [4.0])
    assert n == 1 and err < 1.0e-12
