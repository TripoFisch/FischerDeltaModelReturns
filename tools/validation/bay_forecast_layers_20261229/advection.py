"""Propagate the lunar and solar driver into the column and excursion analogs."""

import numpy as np

from analog import analog
from engine import N, average, backfill, emit, forecast, good, layers, physical
from sky import bodies, matrix, project, sky


def padded(w):
    t = w["t"][0] + 15 * np.arange(-50, 2 * N + 50)
    (m1, m2), (s1, s2), _ = bodies(t)
    d = m1 + 0.46 * s1
    q = m2 + 0.46 * s2
    a = matrix([m1, m2, s1, s2, d * q, q * q])
    np.testing.assert_allclose(a[50:-50], sky(w)[0]["compound"], atol=1.0e-12)
    x = w["flow"].mean(1)
    ok = good(x)
    beta = np.linalg.lstsq(a[50 : N + 50][ok], x[ok], rcond=None)[0]
    flow = a @ beta
    excursion = np.cumsum(flow) * 0.25 - flow * 0.125
    local = excursion[50:-50] - np.convolve(excursion, np.ones(101) / 101, "valid")

    def distance(n):
        return np.convolve(abs(flow), np.ones(n) * 0.25, "valid")[51 - n : -50]

    return np.column_stack(
        [
            flow[50:-50],
            np.gradient(flow, 0.25)[50:-50],
            local,
            distance(12),
            distance(48),
        ]
    )


def research(w, k):
    speed, salt, stats = forecast(w, k)
    a = sky(w)[0]["compound"]
    speed["compound"], _ = project(w["flow"], a)
    u = speed["compound"].mean(1)
    if salt:
        salt["compound"], _ = project(w["jump"], a)
    data = padded(w)
    np.testing.assert_allclose(u, data[N:, 0], atol=1e-10)
    current = np.r_[backfill(w["flow"].mean(1)), u]
    for tag, fn in [("move", lambda x: project(x, a)[0]), ("fixed", average)]:
        west, east = [
            np.clip(np.r_[backfill(w[q]), fn(w[q])], 1.0, 60000.0)
            for q in ("west", "east")
        ]
        v, c, info = physical(w, k, current, west, east)
        stats[tag] = info
        speed[tag] = v[N:]
        if salt:
            salt[tag] = c[N:]
    d = 0.5 * (w["flow"][:, 0] - w["flow"][:, 1])
    for tag, z in [("tide", data[:, :3]), ("path", data)]:
        speed[tag] = layers(u, analog(z, d)[0])
        if salt:
            salt[tag] = analog(z, w["jump"])[0]
    if salt:
        salt["blend"] = 0.5 * (salt["compound"] + salt["path"])
    return speed, salt, stats


if __name__ == "__main__":
    emit("advection", research)
