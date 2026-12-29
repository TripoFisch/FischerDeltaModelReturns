"""Earlier seasonal normals and archived pressure on incoming water.

Supply the predictors with just a launch history and a dated weather forecast.
The scoring half is private to the evaluator.
"""

import json
from datetime import UTC, datetime

import numpy as np

from collect_source import CHALLENGE, DEV, FIT, HERE
from source_hours import DAY, GROUPS, H, clock, stamp

HY = HERE.parent / "bay_hybrid_20261228"
NAMES = [s + "25" for s in (*GROUPS["sac-temp"], *GROUPS["feather-temp"])] + [
    "KWK20",
    "BND20",
    "THA85",
    "GRL20",
]
N_TEMP = 8
SAC = np.arange(5)
FEATHER = np.arange(5, 8)
AREAS = {
    "sac-temp": SAC,
    "feather-temp": FEATHER,
    "sac-flow": np.array([8, 9]),
    "feather-flow": np.array([10, 11]),
}
DISCHARGE = ((8, 9), (10, 11))
RANGE = np.arange(1, 15)
SEASONS = ("spring", "summer")


def prior(name):
    return json.loads((HY / name).read_bytes())


def normal(t):
    x = 2 * np.pi * (t - stamp("2000-01-01") - DAY / 2) / (365.2425 * DAY)
    return np.stack(
        [np.ones_like(x), np.cos(x), np.sin(x), np.cos(2 * x), np.sin(2 * x)], axis=-1
    )


def air_sample(record, t, days):
    assert record["source_issue"] == t - 20 * H and t == record["start"]
    if not record["complete"]:
        return np.full((days, 3), np.nan)
    keys = [str(j * 24 + k) for j in range(days) for k in (6, 12, 18)]
    fields = [record["checks"][k] for k in keys]
    for k, v in zip(keys, fields, strict=True):
        assert v["status"] == "supported" and int(k) == v["lead"]
        assert max(v["field"]["modified"], v["index"]["modified"]) <= t
    return np.array([f["air"] for f in fields]).reshape(days, 3)


def daykey(t):
    return datetime.fromtimestamp(int(t), UTC).strftime("%Y%m%d")


def issued(year, season, times):
    if season == "spring":
        raw = prior("spring-inputs.json" if year == 2026 else f"may-air-{year}.json")
    else:
        raw = prior(f"air-daily-{year}.json")
        more = prior(f"air-extra-{year}.json")
        for k, v in raw.items():
            assert more[k]["source_issue"] == v["source_issue"] and more[k]["complete"]
            v["checks"].update(more[k]["checks"])
    values = np.array([air_sample(raw[daykey(t)], t, 15) for t in times])
    assert np.isfinite(values).all()
    return values


def observed(year, variant="main", names=NAMES):
    assert year in (*FIT, DEV, *CHALLENGE)
    with np.load(HERE / f"water-{year}.npz", allow_pickle=False) as raw:
        t = raw["hours"]
        assert np.array_equal(t, clock(year))
        h = np.stack([raw[k].reshape(-1, 24) for k in names], axis=1)
    embargo = np.zeros_like(t, dtype=bool)
    if variant == "civil":
        from clock_source import autumn

        pivot = int(autumn(year).replace(tzinfo=UTC).timestamp()) + 9 * H
        # Before 01 PST on the repeated morning, assign daylight labels one
        # hour earlier. Do not invent a reading in the unlabelled repeated hour.
        daylight = t < pivot
        idx = np.searchsorted(t, t - daylight * H)
        valid = (idx > 0) | (t - daylight * H == t[0])
        h2 = np.full_like(h, np.nan).transpose(0, 2, 1).copy().reshape(len(t), -1)
        h2[idx[valid]] = h.transpose(0, 2, 1).reshape(len(t), -1)[valid]
        h = h2.reshape(len(t) // 24, 24, -1).transpose(0, 2, 1)
        embargo[idx[valid]] = daylight[valid]
    elif variant == "embargo":
        embargo[:] = True
    else:
        assert variant == "main"
    n = np.isfinite(h).sum(-1)
    daily = np.where(n >= 18, np.nansum(h, axis=-1) / np.maximum(1, n), np.nan)
    # History never obtains a final hour beyond the standard primary cutoff.
    h[embargo[23::24], :, -1] = np.nan
    m = np.isfinite(h).sum(-1)
    launch_day = np.where(m >= 18, np.nansum(h, axis=-1) / np.maximum(1, m), np.nan)
    last = np.where(
        np.isfinite(h[:, :, -1]),
        h[:, :, -1],
        np.where(np.isfinite(h[:, :, -2]), h[:, :, -2], h[:, :, -3]),
    )
    return t[23::24], daily, last, n, launch_day


def training(variant="main"):
    air = prior("air-history.json")
    samples = []
    for y in FIT:
        t, daily, _, _, _ = observed(y, variant)
        at = np.asarray([air_sample(air[daykey(u)], u, 1)[0] for u in t])
        samples.append((t, daily, at))
    return tuple(map(np.stack, zip(*samples, strict=True)))


def launch(year, season, variant="main"):
    dates, y, last, n, day = observed(year, variant)
    start, count = ("05-26", 22) if season == "spring" else ("07-01", 142)
    t = stamp(f"{year}-{start}") + np.arange(count) * DAY
    i = np.searchsorted(dates, t)
    assert np.array_equal(t, dates[i])
    past = i[:, None] + np.arange(-13, 1)
    future = i[:, None] + RANGE
    assert (
        past.min() >= 0
        and future.max() < len(dates)
        and np.all(dates[future] > t[:, None])
    )
    history = y[past].transpose(0, 2, 1)
    history[:, :, -1] = day[i]
    met = issued(year, season, t)
    fields = {"history": history, "raw": last[i], "time": t, "met": met}
    storage = observed(year, variant, ("SHA15", "ORO15"))[-1]
    fields["storage"] = storage[i]
    fields["stored"] = observed(year, variant, ("SHA15", "ORO15"))[1][past].transpose(
        0, 2, 1
    )
    fields["stored"][:, :, -1] = storage[i]
    return fields, y[future].transpose(0, 2, 1), n[future].transpose(0, 2, 1)


def shift(inputs, delta):
    changed = dict(inputs)
    for key in ("history", "raw"):
        v = inputs[key].copy()
        v[:, :8] += delta * 0.3
        v[:, 8:] *= 1 + delta * 0.05
        changed[key] = v
    return changed
