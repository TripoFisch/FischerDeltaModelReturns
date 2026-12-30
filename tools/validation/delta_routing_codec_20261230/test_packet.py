"""Synthetic structure checks, including short day edges and empty exception sets."""

import zlib

import numpy as np
import pytest
from packet import decode, encode, reconstruct


@pytest.mark.parametrize("plane", [False, True])
@pytest.mark.parametrize("quarters", [1, 2, 17, 96])
@pytest.mark.parametrize("pattern", ["none", "all", "mixed"])
def test_day(plane, quarters, pattern):
    rng = np.random.default_rng(9)
    v = rng.normal(size=(quarters, 3, 7)).astype("f4").astype(float)
    ids = np.array([0, 1, 5, 12, 99, 110, 130])
    flags = (
        rng.random(size=(quarters, 7))
        < {"none": 0.0, "mixed": 0.5, "all": 1.0}[pattern]
    )
    for mode in ("sample", "full", "flat", "slope", "limited", "curve"):
        packet = encode(v, flags, ids, 1700000100, mode, plane)
        t, i, q = decode(packet)
        assert t == 1700000100
        np.testing.assert_array_equal(i, ids)
        if mode == "sample":
            np.testing.assert_array_equal(q, v[:, 2:3])
        elif mode == "full":
            np.testing.assert_array_equal(q, v)
        else:
            np.testing.assert_array_equal(
                q.transpose(0, 2, 1)[flags], v.transpose(0, 2, 1)[flags]
            )
            np.testing.assert_allclose(
                q.mean(axis=1, dtype=float), v.mean(axis=1), atol=2.0e-7
            )
            for k in (0, quarters - 1):
                assert np.all(np.ptp(q[k][:, ~flags[k]], axis=0) == 0)
        with pytest.raises(zlib.error):
            decode(packet[:-1])


def test_curvature_reproduces_quadratic_inside_each_day():
    t = np.arange(-10.0, 11.0).reshape(-1, 3)
    exact = 2 * t * t - 3 * t + 4
    q = reconstruct(exact.mean(axis=1)[:, None], True, True)
    np.testing.assert_allclose(q[1:-1, :, 0], exact[1:-1])


def test_zeroes_and_reversals_round_trip_with_exceptions():
    v = np.array([[[2.0, -1.0], [0.0, 1.0], [-2.0, 0.0]]])
    flags = np.array([[True, True]])
    _, _, q = decode(encode(v, flags, [0, 8], 0, "curve", True))
    np.testing.assert_array_equal(q, v)
