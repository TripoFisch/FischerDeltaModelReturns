import numpy as np
from lunar_duration import predict
from pulse_clock import CYCLE


def test_duration():
    def signal(t):
        return 40 + np.cos(4 * np.pi * t / CYCLE) + np.sin(2 * np.pi * t / CYCLE)

    h = signal(np.arange(-672.0, 1.0) + 4)
    t = np.arange(1.0, 600.0)
    x = signal(t)
    z = predict(h, x, x, x)
    assert np.max(abs(z["direct"] - x)) > 0.05
    np.testing.assert_allclose(
        z["short"] - x, (z["direct"] - x) * np.exp(t / 480.0 - t / CYCLE), atol=1.0e-12
    )
    np.testing.assert_allclose(z["gentle"], 0.5 * (x + z["short"]))
    h[:-300] = np.nan
    z = predict(h, x, x, x)
    for field in ("prior", "overlap"):
        np.testing.assert_array_equal(z[field], x)
