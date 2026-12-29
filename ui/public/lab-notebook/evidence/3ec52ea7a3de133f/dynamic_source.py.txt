"""Genuinely issue-only predictions. No verification array is an input."""

from datetime import UTC, datetime
from functools import lru_cache

import numpy as np

from fit_source import FRACTIONS, POWERS, contact
from forcing_source import (
    DAY,
    DISCHARGE,
    FEATHER,
    NAMES,
    RANGE,
    SAC,
    normal,
    stamp,
    training,
)

CONTROLS = ("hold", "mean", "seasonal")
THERMAL = ("direct", "smooth", "fading", *FRACTIONS, *POWERS)
FLOW = (
    "repeat",
    "damp",
    "median",
    "add",
    "ratio",
    "common",
    "delay",
    "channel",
    "paired",
)


def prepare(x, fit):
    t = x["time"]
    assert len(t) > 0 and fit["history"] == NAMES
    calendar = normal(t[:, None] + DAY * np.arange(-1, 15))
    cycle = (calendar @ np.asarray(fit["annual"]).T).transpose(0, 2, 1)
    water = x["history"][:, :, -1]
    raw = x["raw"]
    ready = np.isfinite(raw) & np.isfinite(water)
    seasonal = (
        cycle[:, :, 2:]
        + (water - cycle[:, :, 1])[:, :, None]
        * np.asarray(fit["lag"])[:, None] ** RANGE
    )
    air = x["met"].mean(axis=-1)
    return {
        "curve": cycle,
        "calendar": calendar,
        "water": water,
        "ready": ready,
        "air": air,
        "normal_air": calendar[:, 1:] @ fit["air"],
        "seasonal": seasonal,
    }


def controls(x, p):
    def fill(z):
        return np.broadcast_to(z[:, :, None], p["seasonal"].shape)

    return {"hold": fill(x["raw"]), "mean": fill(p["water"]), "seasonal": p["seasonal"]}


def weather(p):
    raw = p["air"] - p["normal_air"]
    raw = raw[:, 1:]
    low = raw.copy()
    low[:, 5:] = (raw[:, 3:-2] + raw[:, 4:-1] + raw[:, 5:]) / 3
    return raw, low


def evolve(p, fit, air, kind="simple"):
    # Estimate water departures using only the evolving modeled upstream water.
    curve = p["curve"]
    z = np.empty((len(curve), 8, 15))
    z[:, :, 0] = p["water"][:, :8] - curve[:, :8, 1]
    for chain in (SAC, FEATHER):
        for pos, j in enumerate(chain):
            coeff = fit["thermal"][NAMES[j]]
            a, b = coeff["simple"]
            for d in range(14):
                start = z[:, j, d]
                future = a * start + b * air[:, d]
                if pos and kind != "simple":
                    upstream = chain[pos - 1]
                    r, s, g = coeff[kind]
                    f = FRACTIONS[kind]
                    adv = f * z[:, upstream, d] + (1 - f) * z[:, upstream, d + 1]
                    future = np.where(
                        p["ready"][:, upstream],
                        r * start + s * air[:, d] + g * adv,
                        future,
                    )
                z[:, j, d + 1] = future
    return z[:, :, 1:] + curve[:, :8, 2:]


def thermal(p, fit):
    air, low = weather(p)
    yield "direct", evolve(p, fit, air)
    sm = evolve(p, fit, low)
    yield "smooth", sm
    rate = np.array([fit["thermal"][k]["simple"][0] for k in NAMES[:8]])
    base = p["seasonal"][:, :8]
    yield "fading", base + 0.5 * rate[:, None] ** RANGE * (sm - base)
    for k in FRACTIONS:
        yield k, evolve(p, fit, low, k)
    for key, power in POWERS.items():
        w = p["water"]
        ans = sm.copy()
        for area, flow in ((SAC, 8), (FEATHER, 10)):
            j = area[0]
            ok = p["ready"][:, j] & p["ready"][:, flow] & (w[:, flow] > 0)
            ans[:, j] = np.where(ok[:, None], w[:, [j]], sm[:, j])
            for down in area[1:]:
                median, k, rate = fit["thermal"][NAMES[down]][key]
                exchange = np.minimum(1, k * contact(w[:, flow], median, power))
                eq = w[:, [j]] + exchange[:, None] * (p["air"] - w[:, [j]])
                step = eq[:, 1:] + rate**RANGE * (w[:, [down]] - eq[:, :1])
                ans[:, down] = np.where(ok[:, None], step, sm[:, down])
        yield key, ans


@lru_cache(maxsize=2)
def shifts(clock):
    _, v, _ = training(clock)
    z = v[:, :, 8:]
    n = z.shape[1]
    # Stack all earlier candidate days near the same annual date.
    start = np.arange(n)[:, None] + np.arange(-7, 8)
    ago = np.take(z, np.clip(start, 0, n - 1), axis=1)
    target = start[:, :, None] + RANGE
    later = np.take(z, np.clip(target, 0, n - 1), axis=1)
    both = ((start >= 0)[:, :, None] & (target < n))[None, :, :, :, None]
    change = np.where(both, later - ago[:, :, :, None, :], np.nan)
    relative = np.where(
        both & (ago[:, :, :, None, :] > 0),
        later / np.maximum(1e-10, ago[:, :, :, None, :]),
        np.nan,
    )

    def prior(a):
        flat = a.transpose(1, 4, 3, 0, 2).reshape(n, 4, 14, -1)
        ok = np.isfinite(flat).sum(-1) >= 10
        vals = np.full(ok.shape, np.nan)
        vals[ok] = np.nanmedian(flat[ok], axis=-1)
        return vals

    return prior(change), prior(relative)


def flow(x, p, fit, clock):
    h = x["history"][:, 8:]
    start = h[:, :, -1:]
    calendar = p["calendar"]
    repeat = np.tile(h[:, :, -7:], (1, 1, 2))
    yield "repeat", np.where(np.isfinite(repeat), repeat, start)
    changes = np.diff(h, axis=2)
    retention = np.asarray(fit["rise"])
    yield (
        "damp",
        start
        + np.nan_to_num(changes[:, :, -1:])
        * np.cumsum(retention[:, None] ** RANGE, axis=-1),
    )
    median = np.nan_to_num(np.median(changes[:, :, -3:], axis=-1, keepdims=True))
    yield "median", start + median * np.cumsum(np.exp(-RANGE / 3))
    prior, relative = shifts(clock)
    reference = stamp(
        str(datetime.fromtimestamp(int(x["time"][0]), UTC).year) + "-05-13"
    )
    i = (x["time"] - reference) // DAY
    add = np.nan_to_num(prior[i])
    percentage = np.nan_to_num((relative[i] - 1) * start)
    combo = start + np.where(
        add * percentage > 0, np.sign(add) * np.minimum(abs(add), abs(percentage)), 0.0
    )
    yield "add", start + add
    yield "ratio", start + percentage
    yield "common", combo
    for name, method in (
        ("delay", np.broadcast_to(start, combo.shape)),
        ("channel", p["seasonal"][:, 8:]),
        ("paired", combo),
    ):
        out = method.copy()
        for a, b in DISCHARGE:
            coeff = fit["routing"][NAMES[b]]
            w = coeff["fraction"]
            season = calendar[:, 1:] @ coeff["curve"]
            mem = coeff["lag"]
            inlet = a - 8
            down = b - 8
            up = np.concatenate(
                [h[:, inlet, -2:], np.maximum(0.0, method[:, inlet])], axis=1
            )
            guess = w * up[:, :-1] + (1 - w) * up[:, 1:] + season
            proposed = guess[:, 1:] + mem**RANGE * (start[:, down] - guess[:, :1])
            enough = np.isfinite(h[:, inlet, -2]) & p["ready"][:, a]
            out[:, down] = np.where(enough[:, None], proposed, p["seasonal"][:, b])
        yield name, out


def forecast(x, fit, clock):
    p = prepare(x, fit)
    models = controls(x, p)
    for k, v in thermal(p, fit):
        q = p["seasonal"].copy()
        q[:, :8] = v
        models[k] = q
    for k, v in flow(x, p, fit, clock):
        q = p["seasonal"].copy()
        q[:, 8:] = v
        models[k] = q
    from dam_source import conditional

    models.update(conditional(x, p, fit, fit["extra"], clock))
    from state_source import combined

    models.update(combined(x, p, fit, models))
    for k, v in models.items():
        safe = np.where(p["ready"][:, :, None], v, np.nan)
        safe[:, :8] = np.clip(safe[:, :8], 0.5, 35)
        safe[:, 8:] = np.maximum(0.0, safe[:, 8:])
        assert np.array_equal(
            np.isfinite(safe), np.broadcast_to(p["ready"][:, :, None], v.shape)
        )
        models[k] = safe
    return models
