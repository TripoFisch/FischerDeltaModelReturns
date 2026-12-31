import numpy as np
import pytest
from salinit import H, propose


def sample(age):
    issue = 2000000000
    ts = issue - age * H - H * np.arange(720)[::-1]
    h = np.arange(0.0, 72.0)
    x = 50 + 2 * np.cos((ts - issue) / H * 0.5)
    return ts, x, issue, h, 50 + np.sin(h)


def test_quarter_hour_is_not_the_same_as_six_hours():
    a, first = propose(*sample(6))
    b, extra = propose(*sample(6.25))
    assert a == "fresh" and b == "older" and "six" not in extra
    np.testing.assert_array_equal(first["period"], first["six"])
    assert "logarithmic" in extra
    assert propose(*sample(12.5)) == ("stale", {})


def test_late_gauge_and_missing_model():
    args = sample(4)
    args[0][-1] = args[2] + 1
    with pytest.raises(ValueError):
        propose(*args)
    args = sample(2)
    args[4][20] = np.nan
    assert propose(*args) == ("unsupported trajectory", {})


def test_constant_tracer_and_nonpositive_log():
    ts, x, now, h, model = sample(9)
    _, forecasts = propose(ts, np.ones_like(x) * 47, now, h, np.ones_like(model) * 50)
    for values in forecasts.values():
        np.testing.assert_allclose(values, 47, atol=1.0e-9)
    x[30] = 0
    assert "logarithmic" not in propose(ts, x, now, h, model)[1]
