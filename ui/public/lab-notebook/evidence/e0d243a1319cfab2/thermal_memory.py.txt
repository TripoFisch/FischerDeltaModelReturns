"""Temperature predictions from information dated at or before issue.

The historical receipt audit is separate. A measured timestamp does not
establish that the sensor had reported to the forecast system by issue.
"""

import json
import os
from pathlib import Path

import numpy as np
import sunshine as sun

HERE = Path(__file__).resolve().parent
DAY, H, ISSUES = sun.DAY, sun.H, sun.ISSUES
ARMS = (*sun.METHODS, "regional", "local", "median7", "lead", "weekly", "pooled")
BASIC = len(sun.METHODS)
NOOP = "solar"


def put(name, x):
    (HERE / name).write_text(
        json.dumps(x, indent=1, default=lambda v: v.item(), allow_nan=False) + "\n"
    )


def inputs():
    groups = {
        name: [f["site"] for f in entries]
        for name, entries in sun.cycles.config().items()
    }
    src = sun.cycles.read()
    assert len(src) == 12 and set(src) == {
        item for group in groups.values() for item in group
    }
    return groups, {s: v[v[:, 0] % H == 0] for s, v in src.items()}


def past_residual(data, t, light, fit):
    prior = sun.historical(data, t, False)
    if not fit:
        return np.full(180, np.nan)
    keep, y = prior
    i = int((t - sun.DAY0) // DAY)
    j = sun.TAU.index(fit[0]["tau"])
    v = y - fit[0]["gain"] * light[i - 180 : i, j][keep]
    r = np.full(180, np.nan)
    r[keep] = v - v.mean()
    return r


def persistence(signal):
    pairs = np.isfinite(signal[:-1]) & np.isfinite(signal[1:])
    if pairs.sum() < 30:
        return None
    x, y = signal[:-1][pairs], signal[1:][pairs]
    energy = x @ x
    if energy < 1.0e-10:
        return 0.0
    return float(np.clip(x @ y / energy, 0.0, 1.0))


def memory(code, residual, peers):
    peers = [residual[s] for s in peers if s != code]
    r = residual[code]
    enough = np.isfinite(peers).sum(0) >= 3
    shared = np.full(len(r), np.nan)
    shared[enough] = np.nanmedian(np.stack(peers)[:, enough], axis=0)
    local = r - shared
    coef = [persistence(q) for q in (shared, local, r)]

    def change(y, k):
        if k is None or not np.isfinite(y[-1]):
            return np.zeros(336)
        return (k ** (sun.HOURS / 24.0) - 1.0) * y[-1]

    regional = (
        change(shared, coef[0]) + change(local, coef[1])
        if all(c is not None for c in coef[:2]) and np.isfinite(local[-1])
        else np.zeros(336)
    )
    robust = np.zeros(336)
    if np.isfinite(r[-1]) and np.isfinite(r[-7:]).sum() >= 5:
        robust[:] = np.nanmedian(r[-7:]) - r[-1]
    return np.stack((regional, change(r, coef[2]), robust), axis=1), coef


def historical(a, role, t, light):
    fit = {s: sun.coefficients(v, t, light) for s, v in a.items()}
    donors = {s: fit[s] for s in role["interior"]}
    residual = {s: past_residual(z, t, light, fit[s]) for s, z in a.items()}
    out = {}
    for s, v in a.items():
        basic = sun.predict(v, t, s, donors)
        if basic is None:
            continue
        movement, coeff = memory(s, residual, role["interior"])
        out[s] = (np.column_stack((basic, basic[:, 4, None] + movement)), coeff)
    return out


def convex(x, y):
    # Weight on the 25-hour mean. The other member is the solar forecast.
    delta = x - y
    e = np.sum(delta**2)
    if e < 1.0e-10:
        return 0.0
    return float(np.clip(-np.sum(y * delta) / e, 0.0, 1.0))


def learn(i, errors, names, groups):
    out = np.zeros((len(names), 14, 3))
    # No look-ahead. Each row must have completed even its last target.
    stop = i - 13
    if stop <= 0:
        return out
    first = max(0, stop - 28)
    assert ISSUES[stop - 1] + 14 * DAY <= ISSUES[i]
    past = errors[first:stop]
    for j in range(len(names)):
        for k in range(14):
            for h, slice_ in enumerate(
                (slice(k, k + 1), slice(k // 7 * 7, k // 7 * 7 + 7))
            ):
                u = past[:, j, slice_]
                good = u[np.isfinite(u).all(2)]
                if len(good) >= 14:
                    out[j, k, h] = convex(good[:, 0], good[:, 1])
    for sites in groups.values():
        ids = [names.index(s) for s in sites]
        rows = []
        for j in ids:
            u = past[:, j]
            good = u[np.isfinite(u).all(2)]
            if len(good) >= 14:
                rows.append(good / np.sqrt(len(good)))
        if len(rows) >= 3:
            block = np.vstack(rows)
            out[ids, :, 2] = convex(block[:, 0], block[:, 1])
    return out


def run():
    groups, data = inputs()
    n = len(data)
    names = list(data)
    table = {s: dict(z[:, :2]) for s, z in data.items()}
    light = sun.solar()
    forecast = np.full((len(ISSUES), n, 14, 24, len(ARMS)), np.nan)
    measured = np.full(forecast.shape[:-1], np.nan)
    pairs = np.full((len(ISSUES), n, 14, 2), np.nan)
    weights = []
    evidence = []
    for i, t in enumerate(ISSUES):
        t = int(t)
        prior = {s: v[v[:, 0] <= t] for s, v in data.items()}
        h = historical(prior, groups, t, light)
        c = learn(i, pairs, names, groups)
        if i % 14 == 0:
            poison = {s: v.copy() for s, v in data.items()}
            for v in poison.values():
                v[v[:, 0] > t, 1] = 1.0e6
            alt = historical(poison, groups, t, light)
            assert h.keys() == alt.keys()
            for s in h:
                np.testing.assert_array_equal(h[s][0], alt[s][0])
            noise = pairs.copy()
            noise[max(i - 13, 0) :] = [1.0e5, -1.0e6]
            np.testing.assert_array_equal(learn(i, noise, names, groups), c)
        weights.append(c)
        evidence.append({s: v[1] for s, v in h.items()})
        for j, s in enumerate(names):
            if s not in h:
                continue
            y = h[s][0].reshape(14, 24, 8)
            f = forecast[i, j]
            f[:, :, :8] = y
            f[:, :, 8:] = y[:, :, 4:5] + c[j, :, None, :] * (
                y[:, :, 1:2] - y[:, :, 4:5]
            )
            assert np.isfinite(f).all()
            truth = np.array(
                [table[s].get(k, np.nan) for k in t + sun.HOURS * H]
            ).reshape(14, 24)
            valid = np.isfinite(truth).sum(1) >= 18
            truth[~valid] = np.nan
            measured[i, j] = truth
            if valid.any():
                pairs[i, j, valid] = np.nanmean(
                    f[valid][:, :, [1, 4]] - truth[valid, :, None], axis=1
                )
    return groups, names, measured, forecast, weights, evidence


if __name__ == "__main__":
    groups, names, y, p, w, fit = run()
    np.savez_compressed(
        Path(os.environ["RESEARCH"]) / "build/heat.npz", names=names, truth=y, pred=p
    )
    np.savez_compressed(HERE / "temperature-weights.npz", names=names, w=w)
    put("temperature-fit.json", fit)
    print("issued dates", len(ISSUES), "station days", int(np.isfinite(y).any(3).sum()))
