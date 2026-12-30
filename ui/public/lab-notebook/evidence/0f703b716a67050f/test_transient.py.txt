"""Manufactured steady, reversing and unequal flow controls for the fork response."""

import numpy as np
from transient import arms


def test_unchanged_reversal():
    old = np.array([21.0, -13.0, 0.0, -4.0])
    q = np.array([-8.0, 11.0, 2.0, 0.0])
    m0 = 0.003
    r0 = 0.0005
    m = np.tile([0, 2 * m0, 2 * m0], (4, 1))
    r = np.tile([0, 4 * r0, 4 * r0], (4, 1))
    expected = m0 * (q - old) + r0 * q * abs(q)
    last = np.repeat(old[:, None] / 2, 2, axis=1)
    flow, err = arms(last, q, expected[:, None], m, r, np.full((4, 2, 2), 0.002))
    assert err < 1e-11
    np.testing.assert_allclose(
        flow, np.repeat(q[:, None] / 2, 2, axis=1), rtol=0, atol=1e-7
    )


def test_separate_heads_with_shared_approach():
    # Opposing arms, different endpoint loads, nonzero approach flow.
    target = np.array([[5.0, -3.0]])
    old = np.array([[1.0, -2.0]])
    original = np.array([-7.0])
    load = np.array([[[0.003, 0.001], [0.001, 0.004]]])
    m = np.array([[0.002, 0.005, 0.003]])
    r = np.array([[0.001, 0.002, 0.004]])
    shared = 0.002 * 3 + 0.001 * 4
    east = 0.005 * 4 + 0.002 * 25 + 0.003 * 12 - 0.001 * 3
    west = -0.003 - 0.004 * 9 + 0.001 * 12 - 0.004 * 3
    force = shared + np.array([[east, west]])
    actual, err = arms(old, original, force, m, r, load)
    assert err < 1e-11
    np.testing.assert_allclose(actual, target, rtol=0, atol=1e-8)
    np.testing.assert_array_equal(old, [[1.0, -2.0]])
