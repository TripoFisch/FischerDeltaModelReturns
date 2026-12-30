import numpy as np
from arrival_cases import END, PREFIX, prepare
from signal_check import agreement, selective, threshold


def test_bands_and_disagreement():
    x = np.array([1.0, -3.0, 0.25])
    assert np.array_equal(threshold(x, 0.5), np.array([0.5, -2.5, 0.0]))
    votes = [np.array([4.0, -2.0, -1.0]), np.array([3.0, -4.0, 1.0])]
    assert np.array_equal(agreement(votes, x), np.array([1.0, -2.0, 0.0]))


def test_cutoff_support_and_volume():
    r = {"target": "y", "dist_m": {"x": 36000.0}}
    q = {"y": np.ones(END) * 17, "x": np.arange(END, dtype=float) % 24 + 6}
    a = selective(prepare("toy", r, q))
    for z in q.values():
        z[PREFIX:] = -1234.0
    b = selective(prepare("toy", r, q))
    for k, fore in a.items():
        assert fore.balance["error"] < 1.0e-12
        assert np.array_equal(fore.forecast, b[k].forecast)
        assert fore.balance["input"] == a["plateau"].balance["input"]
        assert fore.balance["storage_change"] == a["plateau"].balance["storage_change"]


def test_no_innovation():
    r = {"target": "y", "dist_m": {"x": 36000.0}}
    q = {"y": np.ones(END) * 13, "x": np.ones(END) * 20}
    for fore in selective(prepare("toy", r, q)).values():
        assert np.allclose(fore.forecast, 13.0)
