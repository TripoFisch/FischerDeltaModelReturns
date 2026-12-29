"""Assert thermal and exposure identities with artificial observations."""

from __future__ import annotations

import numpy as np

from hp_measures import event, longest
from hp_models import physics, point, ratio, residuals, uncertainty
from hp_risk import distribution
from hp_sources import save


def run():
    r = ratio(np.full(5, 100.0), np.array([100.0, 50.0, 200.0, np.nan, 0]))
    assert np.array_equal(r, [1.0, 2.0, 0.5, 1.0, 1.0])
    for mode in ("sqrt", "inverse", "exchange"):
        y = physics(np.full(5, 15.0), np.full(5, 12.0), r, mode)
        assert y[2] < 15 < y[1] and y[0] == y[3] == y[4] == 15
    rng = np.random.default_rng(1705)
    temp = rng.normal(15.0, 0.4, size=(20, 9, 14))
    flow = rng.uniform(60.0, 240.0, size=(20, 4, 14))
    cyc = 2 * np.sin(np.arange(24) * np.pi / 12)
    f = {
        "t_branch_blend": temp,
        "t_mean": temp,
        "t_hold": temp,
        "flow_mean": flow * 0.9,
        "flow_prior": flow,
        "hour_cycle_branch_blend": temp[..., None] + cyc,
    }
    known = {"temp": temp + rng.normal(size=temp.shape), "flow": flow + 1.0}
    lib = residuals(f, known)
    y, h = point(f)
    assert not np.allclose(h["range"], h["branch"])
    assert np.allclose(y["range"], y["branch"])
    s = dict(uncertainty(f, 7, lib))
    a, v = s["intact"]
    b, w = s["shuffle"]
    assert np.array_equal(a, b) and np.array_equal(
        np.sort(v, axis=1), np.sort(w, axis=1)
    )
    assert np.allclose(s["reflect"][0].mean(1), temp[:, 7])
    z = distribution(temp[:, 7], a)
    naive = (
        np.mean(abs(a - temp[:, None, 7]), axis=1)
        - np.mean(abs(a[:, None] - a[:, :, None]), axis=(1, 2)) / 2
    )
    assert np.allclose(z[..., 5], naive)
    mask = np.array([[1, 1, 0, 1], [0, 0, 0, 0], [1, 1, 1, 1]], bool)
    assert np.array_equal(longest(mask), [2, 0, 4])
    assert event(mask, ~mask, np.ones_like(mask))["miss"] == 5
    save(
        "synthetic",
        {
            "mean_identity": True,
            "inverse_and_exponential": True,
            "scramble_marginals": True,
            "crps_max_abs_diff": np.max(abs(z[..., 5] - naive)),
        },
    )


if __name__ == "__main__":
    run()
