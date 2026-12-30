"""Controls for station-only earlier-evidence requirements."""

import numpy as np
from cycle import GATES, forecast, repeated


def tide():
    phase = np.arange(190) * 2 * np.pi / 49.7
    x = np.column_stack((np.abs(np.sin(phase)) ** 3, 1.2 + np.cos(phase)))
    return x, 17 + 2 * x[:100, 0] + x[:100, 1]


def test_limited_cycle():
    x, y = tide()
    assert repeated(x[:76, 0])
    assert not repeated(x[:25, 0])
    assert not repeated(np.arange(76))
    assert not repeated(np.ones(90))
    for gate in GATES:
        forecast_values, meta = forecast(y, x, 24, gate)
        assert meta["state"] == "active"
        np.testing.assert_allclose(
            forecast_values["power"], 17 + 2 * x[100:, 0] + x[100:, 1]
        )


def test_no_future_gate_or_delayed_sensor_dependency():
    x, y = tide()
    y2 = y.copy()
    y2[76:] = -1e6
    x2 = x.copy()
    x2[100:] *= 2
    for gate in GATES:
        a, meta = forecast(y, x, 24, gate)
        b, m = forecast(y2, x, 24, gate)
        c, n = forecast(y2, x2, 24, gate)
        assert meta == m and m["checks"] == n["checks"]
        for k in a:
            np.testing.assert_array_equal(a[k], b[k])
        assert not np.allclose(a["power"], c["power"])


def test_reject_unvarying_input_without_losing_observations():
    x, y = tide()
    x[:, 0] = 1.0
    out, meta = forecast(y, x, 8, "joint")
    assert meta["state"] != "active"
    np.testing.assert_array_equal(out["feature"], np.full(90, y[91]))
