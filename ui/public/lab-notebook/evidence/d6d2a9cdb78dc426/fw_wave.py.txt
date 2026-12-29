"""A high-risk transfer of the downstream survey law to an upstream branch."""

import numpy as np
from gl_flags import windows
from gl_motion import FIT, transit
from gl_source import H
from gl_uncert import options

from fw_source import put

MEMORY = 16
EXTRA = 5 * 1609.344


def timing(x, fixed, span):
    before = x[:, :-1]
    now = x[:, 1:]
    lower, upper = FIT["flow_bounds"]
    valid = (before >= lower) & (now >= lower) & (before <= upper) & (now <= upper)
    fallback = np.full(before.shape, fixed)
    if valid.any():
        fallback[valid] = transit(before[valid], now[valid], span / FIT["length_m"])
    return fallback, ~valid


def packet(x, tau, triangular=True):
    # Every signed change is transported once. The step response is
    # the integral of two adjacent hourly bins, optionally broadened.
    assert np.all(tau > 0.0) and np.all(tau < MEMORY - 1)
    lead = np.arange(MEMORY + 1)
    age = lead[None, None, :] + np.arange(MEMORY - 1, -1, -1)[None, :, None]
    adj = tau[:, :, None]

    def fraction(dt):
        return np.clip(age - adj - dt + 1.0, 0.0, 1.0)

    if triangular:
        # Keep lags above zero and below the memory bound.
        spread = np.minimum(1.0, 0.9 * adj)
        response = (
            0.25 * fraction(-spread) + 0.5 * fraction(0.0) + 0.25 * fraction(spread)
        )
    else:
        response = fraction(0.0)
    return x[:, :1] + np.sum(response * np.diff(x, axis=1)[:, :, None], axis=1)


def responses(a):
    grid = windows(a["total"], MEMORY + 1)
    river = windows(a["low"], MEMORY + 1)
    good = (np.isfinite(grid + river) & (grid >= 0.0) & (river >= 0.0)).all(axis=1)
    total = grid[good]
    low = river[good]
    first, up_bad = timing(low, 1.5, EXTRA)
    last, down_bad = timing(total, 3.0, FIT["length_m"])
    signals = {}

    def take(name, y):
        v = np.full((len(grid), MEMORY + 1), np.nan)
        v[good] = y
        signals[name] = v

    fixed = np.full(last.shape, 3.0)
    fast = packet(total, fixed, False) - packet(low, fixed, False)
    take("triangle", fast + packet(low, fixed + 1.5))
    take("upper", fast + packet(low, fixed + first))
    take("edges", fast + packet(low, fixed + first, False))
    take("both", packet(total - low, last) + packet(low, last + first))
    near = good.copy()
    near[good] = ~(up_bad | down_bad).any(axis=1)
    return (
        signals,
        {
            "valid_histories": good.sum(),
            "unborrowed": near.sum(),
            "low_fallback_pairs": up_bad.sum(),
            "total_fallback_pairs": down_bad.sum(),
            "repeated_intervals": up_bad.size,
        },
        near,
    )


def matrices(a, i, age, leads):
    paths, b, old = options(a, i, age, leads)
    state, stats, strict = responses(a)
    p = i + age - old
    ok = p >= 0
    for key, seq in state.items():
        start = np.where(ok, seq[p, 0], np.nan)
        future = seq[i[:, None], np.minimum(MEMORY, leads + age)]
        update = future - start[:, None] + b
        paths[key] = np.maximum(0.0, update)
        stats[key + "_negative"] = (update < 0).sum()
    return paths, b, old, stats, strict[i] & ok & strict[p]


def synthetic():
    out = {"survey": FIT, "length_extra_m": EXTRA}
    for low, delta in ((65.0, 37.0), (24.0, -6.0), (750.0, 500.0)):
        initial = np.full(115, low)
        pulse = initial.copy()
        pulse[33:47] += delta

        def solve(u):
            return responses({"total": u + 75, "low": u})[0]

        base = solve(initial)
        got = solve(pulse)
        test = {}
        for k, p in got.items():
            v = p[:, 0]
            r = base[k][:, 0]
            np.testing.assert_allclose(r[MEMORY:], low + 75.0, atol=1e-9, rtol=0)
            total = np.nansum(v - r) * H
            assert abs(total - 14 * delta * H) < 1.0e-6
            assert np.nanmin(v) > 0.0
            test[k] = {"in": 14 * delta * H, "out": total, "min": np.nanmin(v)}
        out[str(low)] = test
    return out


if __name__ == "__main__":
    put("synthetic", synthetic())
