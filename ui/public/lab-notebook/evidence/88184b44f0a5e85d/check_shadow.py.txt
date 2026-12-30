"""Standalone tests for the shadow. Only NumPy and pytest required."""

import numpy as np
import pytest
from tide_wake import predict


def setup():
    clock = np.arange(-7 * 86400, 3 * 86400, 300)
    phase = clock * 2 * np.pi / (745 * 60)
    q = 300 * np.sin(phase) + 50 * np.cos(0.52 * phase)
    j = (clock <= 0) & (clock % 900 == 0)
    y = np.column_stack([30.0 + 0.01 * q[j], 45.0 - 0.015 * q[j]])
    t = clock[j]
    return clock, q, t, t.copy(), y


def test_recovers_linear_current_and_shared_mean():
    clock, q, t, receipts, y = setup()
    x = predict(0, clock, q, t, receipts, y)
    np.testing.assert_allclose(x[:, 0], 30.0 + 0.01 * q[clock > 0], atol=1e-8)
    np.testing.assert_allclose(x[:, 1], 45.0 - 0.015 * q[clock > 0], atol=1e-8)
    shared = predict(0, clock, q, t, receipts, y, style="shared")
    np.testing.assert_allclose(x.mean(axis=1), shared.mean(axis=1))
    ratio = predict(0, clock, q, t, receipts, y, style="relative")
    np.testing.assert_allclose(np.ptp(ratio[:, 1] / ratio[:, 0]), 0.0, atol=1e-10)


def test_no_receipt_leak_and_future_disallowed():
    clock, q, t, r, y = setup()
    r[-8:] = 900
    x = predict(0, clock, q, t, r, y)
    y[-8:] = 1e8
    np.testing.assert_array_equal(x, predict(0, clock, q, t, r, y))
    with pytest.raises(ValueError):
        predict(0, clock, q, np.r_[t, 900], np.r_[r, 900], np.vstack([y, y[-1]]))
    with pytest.raises(ValueError):
        predict(0, clock, q, t, np.full_like(r, 900), y)
    with pytest.raises(ValueError):
        predict(0, clock, q, t, t - 60, y)


def test_no_hidden_fallback():
    clock, q, t, r, y = setup()
    with pytest.raises(ValueError):
        predict(0, clock, np.zeros_like(q), t, r, y)
    with pytest.raises(ValueError):
        predict(0, clock, q, t[:-32], r[:-32], y[:-32])
    with pytest.raises(ValueError):
        predict(0, clock, q, t, r, np.zeros_like(y), style="relative")
    y[8, 1] = np.nan
    with pytest.raises(ValueError):
        predict(0, clock, q, t, r, y)


def test_clock_and_flow_sign():
    clock, q, t, r, y = setup()
    forward = predict(0, clock, q, t, r, y)
    np.testing.assert_allclose(predict(0, clock, -q, t, r, y), forward)
    with pytest.raises(ValueError):
        predict(0, clock[:-1], q, t, r, y)
    with pytest.raises(ValueError):
        predict(0, clock, q, t[::-1], r[::-1], y[::-1])
    with pytest.raises(ValueError):
        predict(0, clock, q, t, r, y, style="unknown")
