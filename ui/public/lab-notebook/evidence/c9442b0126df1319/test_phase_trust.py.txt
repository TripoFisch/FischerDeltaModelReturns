import numpy as np

from phase_trust import support, rolling, apply
from partition import fading


def test_anticorrelated_and_flat_signals_do_not_authorize_more_amplitude():
    x = np.arange(100.0)
    assert support(x, -x, x) == (0.0, 0.0)
    assert support(x, x * 0, x) == (0.0, 0.0)
    np.testing.assert_allclose(support(x, x * 2, x), [1.0, 1.0])
    np.testing.assert_allclose(support(x, x * 1.5 + 5.0, x), [1.0, 0.5])


def test_flat_water_remaining_flat():
    x = np.arange(100.0)
    pairs = [(x, 2 * x), (x, 3 * x)]
    np.testing.assert_array_equal(rolling(pairs, np.ones(300)), 0.0)
    raw = np.r_[x, np.full(200, x[-1])]
    np.testing.assert_array_equal(rolling(pairs, raw)[149:], 0.0)


def test_timing_check_reversals_and_no_sites():
    x = np.tile(np.arange(100.0), 7)[:, None]
    y = 2.0 * x[::-1]
    out, _ = apply(y, x, *fading(y, x))
    for key in ("continuous", "coherent", "projection"):
        np.testing.assert_allclose(out[key], 49.5)
    z = np.full_like(y, np.nan)
    out, _ = apply(z, x, *fading(z, x))
    for a in out.values():
        np.testing.assert_array_equal(a, 0.0)
