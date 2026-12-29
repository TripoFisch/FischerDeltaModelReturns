"""Use common support, and make repeated forecast dates visible."""

import numpy as np
from rr_metrics import THRESHOLD
from rs_data import KEYS

from qt_options import options, transfers


def predictions(y, spring, x):
    changes, cube = options(y, x, spring)
    route, low, branch, atten = transfers(x)
    n = len(low)
    transferred = {k: route(v) for k, v in changes.items()}
    p = {}
    support = {}
    for i, k in enumerate(KEYS):
        initial = x[k][:, None]
        last = x[k + "_last"][:, None]
        ok = np.isfinite(initial + last)
        actual = (np.ones(n, bool) if i == 0 else low if i == 1 else branch) & ok[:, 0]
        support[k] = {
            "paired": ok.sum(),
            "physical": actual.sum(),
            "share": actual.mean(),
        }
        methods = {name: initial + d[i] for name, d in transferred.items()}
        methods.update(
            mean=np.broadcast_to(initial, (n, 14)), last=np.broadcast_to(last, (n, 14))
        )
        p[k] = {name: np.where(ok, v, np.nan) for name, v in methods.items()}
        for v in p[k].values():
            np.testing.assert_array_equal(np.isfinite(v), np.broadcast_to(ok, v.shape))
    paths = p["FRA25"]["mean"][None, :, :] + np.where(
        low[None, :, None], cube * atten[None, :, None], 0.0
    )
    np.testing.assert_allclose(
        paths.mean(0), p["FRA25"]["ensemble"], rtol=0, atol=1e-10
    )
    return p, paths, support


def heat(x, z, p, paths, offset):
    k = "FRA25"
    prev = x[k + "_cycle"]
    delta = np.where(np.isfinite(prev).all(1, keepdims=True), prev - x[k][:, None], 0.0)

    def event(v):
        return ((v[..., None] + delta[:, None, :]) > THRESHOLD + 1e-10).sum(-1) >= 6

    obs = z[k]["hours"]
    ok = np.isfinite(obs).all(-1) & np.isfinite(paths).all(0)
    dates = z[k]["dates"][ok]
    real = ((obs + offset) > THRESHOLD + 1e-10).sum(-1)[ok] >= 6
    rate = event(paths).mean(0)[ok]
    candidates = {code: event(v)[ok] for code, v in p[k].items()}
    candidates.update(any=rate > 0, vote=rate > 0.5, all=rate == 1)
    return {
        "n": ok.sum(),
        "dates": np.unique(dates).size,
        "events": real.sum(),
        "hot_dates": np.unique(dates[real]).size,
        "uncertain": ((rate > 0) & (rate < 1)).sum(),
        "probability_error": np.mean((rate - real) ** 2) if len(real) else None,
        "calls": {
            code: {
                "miss": (real & ~v).sum(),
                "false": (v & ~real).sum(),
                "error": np.mean(v != real) if len(real) else None,
            }
            for code, v in candidates.items()
        },
    }
