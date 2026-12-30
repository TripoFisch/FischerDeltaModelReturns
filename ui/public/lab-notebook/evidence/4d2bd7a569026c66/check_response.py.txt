import numpy as np
from response_clock import concentration, reverse


def test_known_geometric_donor_and_slack():
    n = 36
    q = np.full((n, 1, 2), 0.5)
    volume = np.full((n, 1), 300.0)
    shares = [np.ones((n, 1)), np.zeros((n, 1))]
    data = (q, volume, shares, 0, 0.5)
    g, initial, other, error = reverse(
        data, np.ones(1, dtype=int), [20, 30], np.ones((n, 1))
    )
    assert error < 1.0e-12 and not other.any()
    for j, t in enumerate((20, 30)):
        np.testing.assert_allclose(g[0, j, 0, 1 : t + 1], 0.5 ** np.arange(t, 0, -1))
        assert not g[:, j, 1, :].any() and not g[:, j, :, t + 1 :].any()
        assert initial[0, j] == 0.5**t
        w = concentration(g[0, j, 0], t, 12.0)
        assert np.isclose(w["hour"], 1.0 - 0.5**12)
        assert np.isclose(g[2, j, 0, t], 0.5 * np.exp(-0.00025 * 300))
    q[:] = 0
    blocked, start, _, _ = reverse(data, np.ones(1, dtype=int), [20], np.ones((n, 1)))
    assert not blocked.any() and start[0, 0] == 1
