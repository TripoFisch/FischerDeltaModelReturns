from unittest.mock import patch

import check_plume
import numpy as np
import pytest
from plume import propagate as earlier
from precise import propagate


def test_overspent():
    one = np.array([3.0e-320])
    volume = np.array([10000.0])
    zero = np.zeros(1)
    face = np.array([0])
    args = (
        one,
        volume,
        volume,
        np.ones(1),
        zero,
        zero,
        np.array([7500.0]),
        face,
        face,
        1.0,
        zero,
    )
    with pytest.raises(ValueError, match="Energy imbalance"):
        earlier(*args)
    e, d, x, err, n = propagate(*args)
    assert (
        e[0] > 0 and d[0] == 0 and x > 0 and x + e[0] == one[0] and n == 1 and err == 0
    )


@pytest.mark.parametrize(
    "case",
    [
        check_plume.test_signed_faces,
        check_plume.test_two_sided_and_reversing,
        check_plume.test_terminal_and_substeps,
        check_plume.test_zero_volume,
        check_plume.test_exact_decay_when_still,
    ],
)
def test_earlier_guards(case):
    with patch.object(check_plume, "propagate", propagate):
        case()


def test_ordinary():
    rng = np.random.default_rng(216)
    for _ in range(50):
        v = rng.uniform(50, 100, size=5)
        q = rng.uniform(-10, 10, size=6)
        params = (
            rng.uniform(1.0, 1.0e6, size=5),
            v,
            v + rng.uniform(-5, 5, size=5),
            rng.random(5),
            rng.random(5),
            np.maximum(-q[:-1], 0),
            np.maximum(q[1:], 0),
            np.array([0]),
            np.array([4]),
            10.0,
        )
        for a, b in zip(earlier(*params), propagate(*params), strict=True):
            np.testing.assert_allclose(a, b, rtol=1.0e-12, atol=1.0e-12)
