"""Mechanical limits and orientation checks independent of sediment data."""

import numpy as np
import shapely as sh
from power import allocate, toward_ends


def test_reversing_an_axis():
    p = sh.LineString([(0.0, 0.0), (100.0, 0.0), (150.0, 10.0)])
    a = toward_ends(p)
    b = toward_ends(sh.reverse(p))
    for d, q in a.items():
        np.testing.assert_allclose(q, b[d][::-1])
    np.testing.assert_allclose(a[50][0], [-1, 0])


def kinetic(q, heads, A=None):
    return allocate(
        np.zeros(len(q), int),
        np.array(heads),
        np.array(q),
        np.ones(len(q)) if A is None else A,
        np.array([True]),
    )


def test_bounds():
    h = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
    power, share, ok = kinetic([1.0, 1.0, -0.5, -1.5], h)
    assert ok[0]
    np.testing.assert_allclose(power[:, 0], [0, 500, 1000])
    np.testing.assert_allclose(share, [0, 0, 0.25, 0.75])
    p, _, _ = kinetic([1.0, 1.0, 0.0, -1.0], h)
    np.testing.assert_allclose(p, power * 0.5)
    p, _, _ = kinetic([1.0, -1.0, 0.0, 0.0], h)
    assert not p.any()
    p, _, _ = kinetic([1.0, 1.0, -2.0, 0.0], h, np.array([1, 1, 0, 1]))
    assert not p.any()


def test_identical_and_opposed():
    a = [[1.0, 0.0], [1.0, 0.0], [-1.0, 0.0]]
    p, _, _ = kinetic([1, 1, -2], a)
    assert p[1, 0] == 0
    a[1] = [-1.0, 0.0]
    p, _, _ = kinetic([1, 1, -2], a)
    assert p[1, 0] == p[2, 0]
