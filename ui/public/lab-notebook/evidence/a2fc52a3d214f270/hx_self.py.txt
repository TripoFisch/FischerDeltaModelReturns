"""Artificial pulse, missing hour, branch overflow and moment invariants."""

from __future__ import annotations

import numpy as np
from ph_issues import HISTORY

from hx_issue import startup
from hx_model import ALL, estimates, lengths
from hx_scores import crests, episodes, longest, probabilities
from hx_sources import save


def run():
    initial = 180.0
    q = np.zeros((356, 7, 3))
    q[:, :3] = q[:, 6:7] = initial
    q[45:85, 0:3] = np.array([300.0, 600.0, 1500.0])
    q[45:85, 6] = np.array([300.0, 600.0, 1500.0])
    q[53:90, 3:6] = np.array([3.0, 200.0, 1500.0])
    t = HISTORY + 5
    observed = np.ones((t + 356, 3)) * initial
    hist, age = startup(observed, t, q)
    observed[t - 1 :] = 8700
    assert age == [2, 2, 2] and np.array_equal(hist, startup(observed, t, q)[0])
    z, tr, ledger = estimates(q, hist)
    assert ledger["explicit"]["unmet_export_m3"] > 0
    assert not np.allclose(z["prior"], z["member"])
    repeated = q[:, :, :1].repeat(3, axis=2)
    single = estimates(repeated, hist)[0]
    assert np.allclose(single["member"], single["prior"], atol=1.0e-9)
    assert z["no_exports"].max() <= q.max()
    for k in ALL:
        assert z[k].shape == (336, 2) and np.min(z[k]) >= 0
    a = tr["member"]
    obs = z["direct"]
    crps = probabilities(obs, a)[:, :, 0]
    naive = (
        np.mean(abs(a - obs), axis=0)
        - np.mean(abs(a[:, None] - a[None, :]), axis=(0, 1)) / 2
    )
    assert np.allclose(crps, naive)
    u = np.zeros(300)
    u[65:70] = u[210:216] = 8
    v = np.ones(300, dtype=bool)
    test = episodes(u, np.roll(u, 2), 5.0, v)
    assert test["detected"] == 2 and test["missed"] == 0 and test["false"] == 0
    assert longest(u > 3) == 6
    v[67] = False
    t = episodes(u, np.roll(u, 2), 5.0, v)
    assert t["observed"] == 3
    v[67] = True
    peaks, c = crests(u, np.roll(u, 5), 5.0, v)
    assert c == 0 and len(peaks) == 2 and [p[4] for p in peaks] == [5, 5]
    late = np.roll(u, 16)
    assert episodes(u, late, 5.0, v)["missed"] == 2
    save(
        "synthetic",
        {
            "crps_absolute_error": np.max(abs(crps - naive)),
            "future_guard": "pass",
            "unavailable_export_m3": ledger["explicit"]["unmet_export_m3"],
            "matching": test,
            "durations": longest(u > 3),
            "censored": c,
            "steps": {
                k: lengths(k).tolist()
                for k in ("explicit", "advance", "retard", "slow", "fast")
            },
        },
    )


if __name__ == "__main__":
    run()
