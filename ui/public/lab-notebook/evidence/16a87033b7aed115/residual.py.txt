"""Prelaunch moment and tidal residual corrections at an individual gauge."""

import numpy as np

from engine import N, backfill, emit, fit, forecast, good, layers, physical


def history(w, k):
    speed, salt, stats = forecast(w, k)
    u = w["flow"].mean(1)
    future = speed["lunar"].mean(1)
    path = np.r_[backfill(u), future]
    a, b = [
        np.clip(np.r_[backfill(w[t]), fit(w[t])], 1.0, 60000.0)
        for t in ("west", "east")
    ]
    v, j, _ = physical(w, k, path, a, b)
    np.testing.assert_allclose(v[N:], speed["column"], atol=1e-9)
    if salt:
        np.testing.assert_allclose(j[N:], salt["column"], atol=1e-6)
    return speed, salt, stats, path, 0.5 * (v[:, 0] - v[:, 1]), j


def design(q):
    vec = np.lib.stride_tricks.sliding_window_view(q, 5)
    prev = np.exp(-np.arange(4, -1, -1) / 2.0)
    x = np.tanh(vec @ (prev / prev.sum()) / 0.35)
    acc = (vec[:, -1] - vec[:, -2]) / 15.0
    return np.pad(
        np.column_stack([np.ones(len(x)), vec[:, -1], acc, x, acc * abs(x)]),
        ((4, 0), (0, 0)),
        constant_values=np.nan,
    )


def corrections(y, full, trajectory):
    y0 = full[:N]
    y1 = full[N:]
    err = y - y0
    keep = good(y)
    center = y[keep].mean()
    out = {"offset": y1 + err[keep].mean(), "spectrum": y1 + fit(err)}
    s = y0[keep].std()
    if s > 1.0e-9:
        z = (y0[keep] - y0[keep].mean()) / s
        slope = (z @ (y[keep] - center)) / (z @ z + 1.0)
        out["projected"] = center + slope * (y1 - y0[keep].mean()) / s
    else:
        out["projected"] = np.full(N, center)
    for tag, X in [
        ("history", trajectory),
        ("hybrid", np.column_stack([trajectory, full])),
    ]:
        ok = keep & good(X[:N])
        beta = np.linalg.lstsq(X[:N][ok], y[ok], rcond=None)[0]
        out[tag] = X[N:] @ beta
    return out


def research(w, k):
    speed, salt, stats, path, half, jump = history(w, k)
    trajectory = design(path)
    u = path[N:]
    y = 0.5 * (w["flow"][:, 0] - w["flow"][:, 1])
    for tag, x in corrections(y, half, trajectory).items():
        speed[tag] = layers(u, x)
        np.testing.assert_allclose(speed[tag].mean(1), u, atol=1e-11)
    if salt:
        salt.update(corrections(w["jump"], jump, trajectory))
        salt["nonnegative"] = np.maximum(0.0, salt["hybrid"])
    return speed, salt, stats


if __name__ == "__main__":
    emit("residual", research)
