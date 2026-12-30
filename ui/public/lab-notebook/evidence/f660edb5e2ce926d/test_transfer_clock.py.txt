import numpy as np
from lunar_transfer import predict, shared
from pulse_clock import CYCLE


def test_shared():
    np.testing.assert_equal(
        shared(
            np.array([0.0, 2.0, -2.0, 4.0, -1.0]), np.array([2.0, 3.0, -1.0, -1.0, 3.0])
        ),
        [0.0, 2.0, -1.0, 0.0, 0.0],
    )


def test_no_history():
    x = np.arange(1.0, 201.0)
    for v in predict(np.full(673, np.nan), x, x, x).values():
        np.testing.assert_array_equal(v, x)


def test_same_components():
    def signal(t):
        return 20 + 5 * np.cos(4 * np.pi * t / CYCLE) + np.sin(2 * np.pi * t / CYCLE)

    x = signal(np.arange(1.0, 1001.0))
    h = signal(np.arange(-672.0, 1.0) + 4.0)
    out = predict(h, x, x, x)
    np.testing.assert_array_equal(out["direct"], out["both"])
    assert np.max(abs(out["direct"] - x)) > 1.0
    np.testing.assert_allclose(out["half"], 0.5 * (x + out["direct"]))
    np.testing.assert_allclose(out["taper"][99:], out["direct"][99:])
