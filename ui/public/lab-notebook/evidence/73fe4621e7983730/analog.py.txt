"""Tidal state analogs drawn from distinct prelaunch days."""

import numpy as np

from engine import ALL, RATES, TRAIN, N, design, emit, good, layers
from residual import history


def space(x):
    keep = good(x)
    a = design(TRAIN[keep])
    beta = np.linalg.lstsq(a, x[keep], rcond=None)[0]
    omega = RATES
    phase = ALL[:, None] * omega
    cos = np.cos(phase)
    sin = np.sin(phase)
    fitted = design(ALL) @ beta
    accel = np.column_stack([-sin * omega, cos * omega]) @ beta[1:]
    excursion = np.column_stack([sin / omega, -cos / omega]) @ beta[1:]

    def travel(n):
        moves = np.abs(fitted)
        return np.r_[
            np.full(n - 1, np.nan), np.convolve(moves, np.ones(n) / 4.0, "valid")
        ]

    return np.column_stack([fitted, accel, excursion, travel(12), travel(48)])


def analog(z, y):
    ok = good(z[:N]) & good(y)
    scale = z[:N][ok].std(0)
    z = z / np.maximum(scale, 1.0e-8)
    choices = []
    costs = []
    for i in range(14):
        mask = (np.arange(N) // 96 == i) & ok
        if not mask.any():
            continue
        block = z[:N][mask]
        target = z[N:]
        # Distance matrix from forecast states to just one day's observations.
        dist = (
            (target * target).sum(1)[:, None]
            + (block * block).sum(1)[None, :]
            - 2.0 * target @ block.T
        )
        best = np.argmin(dist, axis=1)
        choices.append(y[mask][best])
        costs.append(dist[np.arange(N), best])
    if len(choices) < 4:
        base = np.full(N, np.nanmean(y))
        return base, base, len(choices)
    ix = np.argsort(np.array(costs), axis=0)[:4]
    x = np.take_along_axis(np.array(choices), ix, axis=0)
    return x.mean(0), np.median(x, axis=0), len(choices)


def research(w, k):
    speed, salt, stats, _path, half, jump = history(w, k)
    u = speed["lunar"].mean(1)
    z = space(w["flow"].mean(1))
    np.testing.assert_allclose(z[N:, 0], u, atol=1e-10)
    from engine import fit

    slope = fit(w["west"], ALL) - fit(w["east"], ALL)
    d = 0.5 * (w["flow"][:, 0] - w["flow"][:, 1])
    stats["days"] = {}
    for name, state in [
        ("phase", z[:, :3]),
        ("travel", z),
        ("profile", np.column_stack([z, half, jump, slope])),
    ]:
        x, y, n = analog(state, d)
        speed[name] = layers(u, x)
        speed[name + "_median"] = layers(u, y)
        stats["days"]["flow_" + name] = n
        if salt:
            a, b, n = analog(state, w["jump"])
            stats["days"]["salt_" + name] = n
            salt[name] = a
            salt[name + "_median"] = b
    return speed, salt, stats


if __name__ == "__main__":
    emit("analog", research)
