"""Earlier survey-position mixture on original versus matched fitted transects."""

from __future__ import annotations

from collections import defaultdict

import numpy as np
from ax_physics import RULES
from ax_sources import positive
from ax_time import prior
from id_location import signed
from id_sources import archive

from gp_panel import water
from gp_sources import LABELS, save
from gp_target import BASE, PATHS, chord

KEYS = {key: site for site, key in LABELS.items()}
METHODS = [
    "prior",
    *[b + "_" + p + "_" + a for b in BASE for p in PATHS for a in RULES],
]
DRAWS = 4000


def correct(train, obs, env, site, b, p):
    delta = np.zeros(len(obs))
    report = {"n": len(train), "activated": False, "changed": 0}
    if env is None:
        return delta, report
    values = []
    for i, r in enumerate(train):
        _, w = chord(env, site, b, p, r)
        if w is not None:
            values.append((i, signed(r.v), w[0]))
    locations = len({z for i, z, w in values})
    widths = len({w for i, z, w in values})
    report.update(coverage=len(values), positions=locations, widths=widths)
    if len(values) < 8 or locations < 2 or widths < 2:
        return delta, report
    report["activated"] = True
    logs = np.log([w for i, z, w in values])
    signal = np.zeros(len(train))
    signal[[i for i, z, w in values]] = np.clip(
        logs - logs.mean(), -np.log(2.0), np.log(2.0)
    )
    q = np.log([r.m.flow for r in train])
    slope = np.linalg.lstsq(np.column_stack([np.ones(len(q)), q]), signal, rcond=None)[
        0
    ]
    for i, r in enumerate(obs):
        z = np.log(r.m.flow)
        if z < q.min() or z > q.max():
            continue
        weights = np.exp(-0.5 * ((q - z) / 0.5) ** 2)
        n = weights.sum()
        if n < 3.0:
            continue
        offset = np.average(signal, weights=weights) - slope[0] - slope[1] * z
        delta[i] = offset * n / (n + 4.0)
    report["changed"] = int(np.sum(abs(delta) > 1.0e-12))
    return delta, report


def score(key, train, model, rows, env):
    site = KEYS.get(key)
    q = np.array([r.m.flow for r in rows])
    a = np.array([r.m.area for r in rows])
    w = np.array([r.m.width for r in rows])
    x = np.log(model.area(q) / a)
    y = np.log(model.width(q) / w)
    control = np.column_stack([x, y, x - y])
    errors = [control]
    meta = {}
    for b in BASE:
        for p in PATHS:
            d, info = correct(train, rows, env, site, b, p)
            meta[b + "_" + p] = info
            for alpha in RULES.values():
                errors.append(
                    control + d[:, None] * np.array([alpha, 1.0, alpha - 1.0])
                )
    e = np.array(errors)
    assert len(e) == len(METHODS) and np.isfinite(e).all()
    return e, meta


def descriptive(error):
    return {
        "n": error.shape[1],
        "methods": {
            key: {
                "rmsle": np.sqrt(np.mean(e**2, axis=0)),
                "percent": np.median(abs(np.expm1(e)), axis=0) * 100.0,
            }
            for key, e in zip(METHODS, error, strict=True)
        },
    }


def resample(error, rows, rng):
    by = defaultdict(list)
    for idx, r in enumerate(rows):
        by[r.visit].append(idx)
    size = np.array([len(g) for g in by.values()])
    mass = np.array([(error[:, v, :] ** 2).sum(axis=1) for v in by.values()])
    n = len(size)
    sampled = rng.integers(0, n, size=(DRAWS, n))
    # Draw entire visits. Sizes vary, so retain row weight within each station.
    num = np.zeros((DRAWS, len(METHODS), 3))
    for choice in sampled.T:
        num += mass[choice]
    return num / np.sum(size[sampled], axis=1)[:, None, None]


def intervals(values):
    improvement = values[:, 0:1, :] - values
    return np.quantile(improvement, [0.025, 0.975], axis=0)


def aggregate(keys, stats, visits, rng):
    n = len(keys)
    if n == 0:
        return {}
    tables = [stats[k] for k in keys]
    rmse = np.array(
        [[row["methods"][name]["rmsle"] for name in METHODS] for row in tables]
    )
    med = np.array(
        [[row["methods"][name]["percent"] for name in METHODS] for row in tables]
    )
    score = np.sqrt(np.mean(rmse**2, axis=0))
    typical = np.median(med, axis=0)
    idx = rng.integers(0, n, size=(DRAWS, n))
    station = intervals(np.sqrt(np.mean(rmse[idx] ** 2, axis=1)))
    centered = intervals(np.sqrt(np.mean([visits[k] for k in keys], axis=0)))
    losses = np.sum(rmse > rmse[:, 0:1, :] * 1.05, axis=0)
    ans = {"sites": n, "n": sum(d["n"] for d in tables), "methods": {}}
    for i, key in enumerate(METHODS):
        ok = (
            (score[i] < score[0])
            & (typical[i] < typical[0])
            & (losses[i] == 0)
            & (station[0, i] > 0)
            & (centered[0, i] > 0)
        )
        ans["methods"][key] = {
            "rmsle": score[i],
            "percentage": typical[i],
            "over_05": losses[i],
            "station_interval": station[:, i],
            "visit_interval": centered[:, i],
            "passes": bool(np.all(ok)),
        }
    return ans


def run():
    from gp_lock import complete

    complete()
    frames = {key: water(site, 2020)[0.0] for key, site in KEYS.items()}
    for year in (2023, 2024):
        stats = {}
        details = {}
        visits = {}
        rng = np.random.default_rng(281229 + year)
        for key in archive():
            train, model = prior(key)
            rows = positive(key, year)
            if model is None or not rows:
                continue
            assert not {r.visit for r in train} & {r.visit for r in rows}
            e, info = score(key, train, model, rows, frames.get(key))
            stats[key] = descriptive(e)
            visits[key] = resample(e, rows, rng)
            if key in KEYS:
                details[key] = info
        groups = {"watershed": list(stats), "panel": [k for k in KEYS if k in stats]}
        save(
            "sections-" + str(year),
            {
                "station": stats,
                "support": details,
                "groups": {
                    label: aggregate(keys, stats, visits, rng)
                    for label, keys in groups.items()
                },
            },
        )


if __name__ == "__main__":
    run()
