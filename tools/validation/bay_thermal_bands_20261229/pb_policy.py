"""Frozen 2023 trajectory bank. Never apply a post-launch residual."""

import numpy as np
from forcing_source import DAY

LEADS = (1, 7, 14)
NOMINAL = (0.5, 0.8, 0.9)
METHODS = (
    "fixed",
    "expanding",
    "recent",
    "calendar",
    "movement",
    "weather",
    "thermal",
    "rapid",
    "tapered",
    "analogue",
    "analogue_rapid",
)
PATHS = ("point", "all", "season", "analogue", "shuffle", "adjusted")


def scale(x):
    # Current and past forecasts get their own scales at issue. Use no
    # current-season verification value when computing these features.
    p = x["past"]
    daily = np.abs(np.diff(p, axis=-1))
    n = np.isfinite(daily).sum(-1)
    s = np.where(n >= 6, np.nansum(daily, -1) / np.maximum(n, 1), 0.2)
    air = x["air"]
    front = air[:, -7:].mean(-1) - air[:, 0]
    spread = np.std(air, axis=1)
    predicted = x["mean"]
    drift = predicted[:, :, -7:].mean(-1) - predicted[:, :, 0]
    dv = np.where(np.isfinite(drift), drift, 0.0)
    weather = np.broadcast_to(0.15 + 0.1 * spread[:, None], s.shape)
    return {
        "movement": np.hypot(0.15, s),
        "weather": weather,
        "thermal": np.sqrt(
            0.15**2 + s**2 + (0.2 * dv) ** 2 + (0.05 * front[:, None]) ** 2
        ),
        "drift": dv,
        "front": np.broadcast_to(front[:, None], s.shape),
    }


def quantile(e):
    a = np.sort(np.abs(e[np.isfinite(e)]))
    if len(a) < 20:
        return np.full(3, np.nan)
    ranks = np.ceil(np.asarray(NOMINAL) * (len(a) + 1)).astype(int) - 1
    return a[np.minimum(len(a) - 1, ranks)]


def precompute(data):
    return {
        "features": scale(data),
        "errors": data["truth"] - data["mean"],
        "launch": data["issue"],
        "target": data["target"],
    }


def recent_ratio(old, new, i, g):
    # Exactly one short-lead residual per verifying calendar date.
    valid = new["target"][:, 2] <= new["launch"][i] - DAY
    fresh = new["errors"][valid, g, 2]
    prior = old["errors"][:, g, 2]
    recent = fresh[np.isfinite(fresh)][-14:]
    if len(recent) < 8:
        return 1.0
    a = np.sqrt(0.1**2 + np.mean(recent**2))
    b = np.sqrt(0.1**2 + np.nanmean(prior**2))
    return np.clip(a / b, 0.5, 2.0)


def candidates(old, new, i, g):
    pos = np.arange(len(old["launch"]))
    e = old["errors"][:, g]
    good = np.isfinite(e).all(-1)
    a = old["features"]
    b = new["features"]
    distance = ((pos - i) / 21.0) ** 2
    for key, sigma in (("movement", 0.3), ("drift", 1.0), ("front", 4.0)):
        distance += ((a[key][:, g] - b[key][i, g]) / sigma) ** 2
    idx = np.argsort(distance, kind="stable")
    analog = idx[good[idx]][:24]
    season = pos[good & (np.abs(pos - i) <= 21)]
    return analog, season


def radii(old, new, i, g, r, near):
    values = np.full((len(METHODS), 3, 3), np.nan)
    base = old["errors"][:, g]
    current = new["errors"][:, g]
    for k, lead in enumerate(LEADS):
        j = lead - 1
        good = new["target"][:, j] <= new["launch"][i] - DAY
        earlier = current[good, j]
        active = earlier[np.isfinite(earlier)]
        fixed = base[:, j]
        q = quantile(fixed)
        calendar = np.abs(np.arange(len(fixed)) - i) <= 21
        rows = {
            "fixed": q,
            "expanding": quantile(active),
            "recent": quantile(active[-20:]),
            "calendar": quantile(fixed[calendar]),
            "rapid": q * r,
            "tapered": q * (1 + (r - 1) * np.exp(-lead / 7)),
            "analogue": quantile(fixed[near]),
            "analogue_rapid": quantile(fixed[near]) * r,
        }
        for key in ("movement", "weather", "thermal"):
            fraction = np.clip(
                new["features"][key][i, g] / old["features"][key][:, g], 0.5, 2.0
            )
            rows[key] = quantile(fixed * fraction)
        for s, m in enumerate(METHODS):
            values[s, k] = rows[m]
    return values


def forecast(old, new, i, g):
    assert old["target"].max() < new["launch"][i]
    a, b = candidates(old, new, i, g)
    scale = recent_ratio(old, new, i, g)
    ranges = radii(old, new, i, g, scale, a)
    e = old["errors"][:, g]
    original = e[np.isfinite(e).all(-1)]
    similar = e[a]
    # Reorder the trajectory identities independently by lead. Each
    # marginal distribution at that lead stays exactly the same.
    shuffled = np.empty_like(similar)
    rng = np.random.default_rng(7513 + i * 8 + g)
    for j in range(14):
        shuffled[:, j] = rng.permutation(similar[:, j])
    np.testing.assert_array_equal(np.sort(similar, axis=0), np.sort(shuffled, axis=0))
    paths = {
        "point": np.zeros((1, 14)),
        "all": original,
        "season": e[b],
        "analogue": similar,
        "shuffle": shuffled,
        "adjusted": similar * scale,
    }
    return ranges, paths


def masked(data, i):
    # Retain the issued forecasts through i, destroy all later observations
    # and weather features. No score is available on the launch day itself.
    pred = {k: v.copy() for k, v in data.items() if k != "features"}
    pred["features"] = {k: v.copy() for k, v in data["features"].items()}
    pred["errors"] = np.where(
        pred["target"][:, None] >= pred["launch"][i], np.nan, pred["errors"]
    )
    for v in pred["features"].values():
        v[i + 1 :] = np.nan
    return pred
