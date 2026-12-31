import numpy as np
import pytest
from trust_delta import H, adapt, blocks, confidence, rate_and_variance, scale


def test_ridge_and_gaps():
    x = np.arange(24.0)
    b = {i: (0.5 * x + i, x) for i in (0, 1, 5)}
    assert scale(b) == pytest.approx(0.625)
    assert scale({1: b[1]}) == 1
    assert rate_and_variance(b, 0.5) == (1.5, 0.0)
    assert rate_and_variance({1: b[1]}, 0.5) == (None, None)
    assert scale({i: (4 * x, x) for i in range(3)}) == 2
    assert scale({i: (-3 * x, x) for i in range(3)}) == 0


def test_blocks_require_span_and_trust_requires_support():
    t = np.arange(-149.0, 1.0)
    assert len(blocks(t * H, t, t, 0)) == 6
    assert not blocks(t[-12:] * H, t[-12:], t[-12:], 0)
    h = np.arange(48.0)
    assert confidence(h, h, h + 2, 4) == 0.5
    assert confidence(h, h, h, 0) == 0
    assert confidence(h, h, h + 2, None) == 0
    assert confidence(h[:12], h[:12], h[:12] + 2, 4) == 0


def test_conservation_of_constant_and_clocks():
    t = -np.arange(720.0)[::-1] * H - H * 6.25
    x = np.ones_like(t) * 50
    h = np.arange(300.0)
    model = np.ones_like(h) * 50
    status, ctrl, curves, info = adapt(t, x, 0, h, model)
    assert status == "older" and info["blocks"] == 6 and "six" not in ctrl
    for signal in curves.values():
        np.testing.assert_allclose(signal, 50, atol=1e-8)
    assert adapt(t - 7 * H, x, 0, h, model) == ("stale", {}, {}, {})
    with pytest.raises(ValueError):
        adapt(t + 7 * H, x, 0, h, model)
