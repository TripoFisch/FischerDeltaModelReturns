import numpy as np
import pytest
from latency_clock import combine


@pytest.mark.parametrize(
    "a,b,s", [(4, 2, 2), (-7, -2, -2), (0, 1, 0), (-1, 2, 0), (3, 3, 3)]
)
def test_consensus(a, b, s):
    changes = {k: np.repeat(v, 8) for k, v in [("wave", a), ("limb", b)]}
    pred = combine(changes, {"wave": a, "limb": b})
    np.testing.assert_allclose(pred["agreement"], s)
    np.testing.assert_allclose(pred["confidence"], s * (1 - abs(a - b) / 8))
    np.testing.assert_allclose(pred["midpoint"], (a + b) / 2)
