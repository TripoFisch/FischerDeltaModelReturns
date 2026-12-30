from types import SimpleNamespace

import numpy as np
import pytest
import throughflow
from first_split import arrivals, propagate, walk


def test_duct_with_branches():
    # First branch includes a reach encoded in the opposite direction.
    g = SimpleNamespace(
        up=np.array([0, 1, 3, 3, 4, 5, 6]), down=np.array([1, 2, 2, 4, 7, 0, 4])
    )
    order, edges, terminals = walk(g, 1)
    assert order == [(5, True), (0, True), (1, True), (2, False), (3, True)]
    assert edges == [5, 4] and terminals == [[], [4, 6]]
    g.down[4] = 5
    with pytest.raises(ValueError):
        walk(g, 1)


def test_competing_withdrawals():
    a = arrivals(np.array([[2.0, 1.0, -1.0], [2.0, 1.0, -1.0]]), np.array([2.0, 5.0]))
    np.testing.assert_allclose(a, [[2 / 3, 1 / 3, 0], [1 / 3, 1 / 6, 0]])


def test_recover_simple_channel():
    v = np.full((100, 3), 220.0)
    q = np.ones((100, 5, 2))
    q[30:60] *= -1
    n = np.array([3, 2, 4])
    signal = throughflow.trace(q, v, n, 0.4)[0]
    z = propagate((q[:, 1:4], v, [np.ones((100, 1)), np.ones((100, 1))], 1, 0.4), n)[0]
    np.testing.assert_allclose(z, signal, atol=1e-12)
