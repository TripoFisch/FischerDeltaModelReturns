"""Forecast gradual versus abrupt changes below the upstream releases."""

import numpy as np

from dam_source import RELEASE, WATER, archive
from forcing_source import DAY, NAMES, RANGE, normal, training
from transport_source import route, transfer

RATES = ("spread", "weekly", "fortnight")
SKILL = ("one", "three", "seven")
INPUTS = ("outlet", "volume", "departure")
FALLBACK = ("volume_safe", "season_safe", "pressure_safe")
BALANCE = ("local", "local_cycle", "local_average")
COMMON = (*RATES, *SKILL, *INPUTS)


def features(t, v, level, fit, j, k):
    # Shape [issue, two quantities, observed day].
    a = normal(t[:, None] + np.array([-7, 0]) * DAY)
    curve = (a @ np.asarray(fit["annual"])[[j, k]].T).transpose(0, 2, 1)
    b = v[:, :, -1]
    diff = b - v[:, :, -8]
    prev = b - curve[:, :, -1]
    change = diff - curve[:, :, -1] + curve[:, :, -2]
    return np.column_stack(
        [
            a[:, 1, 1:3],
            b,
            diff,
            prev,
            change,
            level[:, -1],
            (level[:, -1] - level[:, -8]) / (7 * DAY),
        ]
    )


def local(t, x, fit, ix):
    wave = normal(t[:, None] + RANGE * DAY)
    coef = np.asarray(fit["annual"])[list(ix)]
    c = (wave @ coef.T).transpose(0, 2, 1)
    start = normal(t) @ coef.T
    lag = np.asarray(fit["lag"])[list(ix)]
    return c + lag[:, None] ** RANGE * (x - start)[:, :, None]


def train(fit, clock):
    t, v, _ = training(clock)
    level = archive(clock)[0][..., 0]
    models = {}
    for r, (j, k) in enumerate(zip(WATER, RELEASE, strict=True)):
        seq = np.stack([v[..., j], v[..., k], level[..., r]], axis=-1)
        w = np.lib.stride_tricks.sliding_window_view(seq, 28, axis=1).reshape(-1, 3, 28)
        start = t[:, 13:-14].ravel()
        info = features(start, w[:, :2, :14], w[:, 2, :14], fit, j, k)
        y = w[:, :2, 14:] - w[:, :2, [13]]
        base = local(start, w[:, :2, 13], fit, (j, k)) - w[:, :2, [13]]
        store = models[NAMES[j]] = {}
        for name in INPUTS:
            count = 10 if name == "outlet" else 12
            X = info[:, :count]
            target = y - base if name == "departure" else y
            valid = np.isfinite(X).all(axis=1) & np.isfinite(target).all(axis=(1, 2))
            X, Y = X[valid], target[valid].reshape(valid.sum(), -1)
            assert len(Y) >= 100
            xm = X.mean(0)
            xs = X.std(0)
            xs[xs == 0] = 1.0
            Z = (X - xm) / xs
            b = np.linalg.solve(
                Z.T @ Z + 0.1 * len(Y) * np.eye(count), Z.T @ (Y - Y.mean(0))
            )
            store[name] = {
                "n": len(Y),
                "coef": b.tolist(),
                "avg": Y.mean(0).tolist(),
                "start": xm.tolist(),
                "scale": xs.tolist(),
                "lower": X.min(0).tolist(),
                "upper": X.max(0).tolist(),
                "min_change": y[valid].min(0).tolist(),
                "max_change": y[valid].max(0).tolist(),
            }
    return models


def pressure(x, p, fit, model, name):
    hold = p["water"]
    proposal = np.broadcast_to(hold[:, :, None], p["seasonal"].shape).copy()
    for r, (j, k) in enumerate(zip(WATER, RELEASE, strict=True)):
        params = model[NAMES[j]][name]
        features_at_issue = features(
            x["time"], x["history"][:, [j, k]], x["stored"][:, r], fit, j, k
        )
        n = len(params["start"])
        z = np.clip(features_at_issue[:, :n], params["lower"], params["upper"])
        delta = ((z - params["start"]) / params["scale"]) @ params["coef"] + params[
            "avg"
        ]
        delta = delta.reshape(len(z), 2, 14)
        if name == "departure":
            delta += p["seasonal"][:, [j, k]] - hold[:, [j, k], None]
        change = np.clip(delta, params["min_change"], params["max_change"])
        valid = p["ready"][:, j] & p["ready"][:, k] & np.isfinite(z).all(axis=1)
        proposal[:, [j, k]] += np.where(valid[:, None, None], change, 0.0)
    return proposal


def relative(numerator, denominator):
    return np.divide(
        numerator, denominator, out=np.zeros_like(numerator), where=denominator > 0
    )


def adaptive(x, p, fit):
    h = x["history"]
    t = x["time"]
    B = normal(t[:, None] + DAY * np.arange(-13, 1))
    prior = (B @ np.asarray(fit["annual"]).T).transpose(0, 2, 1)
    anomaly = h - prior
    daily = np.diff(h, axis=-1)

    def avg(z):
        n = np.isfinite(z).sum(-1)
        return np.nansum(z, axis=-1) / np.maximum(n, 1)

    enough = (np.isfinite(h).sum(-1) >= 10) & (np.isfinite(daily).sum(-1) >= 7)
    dist = avg(anomaly) ** 2
    var = avg((h - avg(h)[:, :, None]) ** 2)
    energy = avg(daily**2)
    for name, v in zip(RATES, (var, energy * 7, energy * 14), strict=True):
        yield name, np.where(enough, relative(v, v + dist), 0.0)
    for name, d in zip(SKILL, (1, 3, 7), strict=True):
        forecast = (
            prior[:, :, d:]
            + np.asarray(fit["lag"])[None, :, None] ** d * anomaly[:, :, :-d]
        )
        future = h[:, :, d:]
        old = (h[:, :, :-d] - future) ** 2
        new = (forecast - future) ** 2
        valid = np.isfinite(old).sum(-1) >= 5
        yield name, np.where(valid, relative(avg(old), avg(old + new)), 0.0)


def balance(x, p, fit):
    h = x["history"]
    first = p["seasonal"].copy()
    second = first.copy()
    third = first.copy()
    model = route(x, p, fit, p["seasonal"])
    for src, down in zip(RELEASE, (9, 11), strict=True):
        par = fit["routing"][NAMES[down]]
        weight = par["fraction"]
        up = np.concatenate([h[:, src, -2:], np.maximum(0.0, first[:, src])], axis=1)
        signal = weight * up[:, :-1] + (1 - weight) * up[:, 1:]
        diff = signal[:, 1:] - signal[:, 0:1]
        seasonal = p["calendar"][:, 1:] @ par["curve"]
        change = seasonal[:, 1:] - seasonal[:, :1]
        ok = p["ready"][:, src] & np.isfinite(h[:, src, -2])
        hold = h[:, down, -1:]
        first[:, down] = np.where(ok[:, None], hold + diff, hold)
        second[:, down] = np.where(ok[:, None], hold + diff + change, hold)
        third[:, down] = np.where(
            ok[:, None], 0.5 * (first[:, down] + model[:, down - 8]), hold
        )
    yield from zip(BALANCE, (first, second, third), strict=True)


def combined(x, p, fit, previous):
    # If outlet flow is missing, the heating multiplier has its neutral
    # reference value. This never inserts a synthetic comparison discharge.
    hold = np.broadcast_to(p["water"][:, :, None], p["seasonal"].shape)
    water = p["water"].copy()
    ready = p["ready"].copy()
    for s, j in zip((1, 6), RELEASE, strict=True):
        q0 = fit["thermal"][NAMES[s]]["root"][0]
        mask = ~ready[:, j] | (water[:, j] <= 0)
        water[mask, j] = q0
        ready[:, j] = True
    guarded = dict(p, water=water, ready=ready)
    extra = fit["extra"]

    def carry(source, with_flow=True):
        mix = hold.copy()
        water_only = hold.copy()
        water_only[:, WATER] = source[:, WATER]
        mix[:, :8] = transfer(guarded, fit, extra, water_only)
        if with_flow:
            mix[:, 8:] = route(x, p, fit, source)
        return mix

    result = {}
    for key, weight in adaptive(x, p, fit):
        source = hold + weight[:, :, None] * (p["seasonal"] - hold)
        result[key] = carry(source)
    for key in INPUTS:
        result[key] = carry(pressure(x, p, fit, fit["pressure"], key))
    for name, original in zip(
        FALLBACK, ("reservoir", "season", "proportion"), strict=True
    ):
        z = previous[original].copy()
        for j, k in zip(WATER, RELEASE, strict=True):
            z[:, j] = np.where(p["ready"][:, [k]], z[:, j], hold[:, j])
        result[name] = carry(z, False)
    result.update(balance(x, p, fit))
    return result
