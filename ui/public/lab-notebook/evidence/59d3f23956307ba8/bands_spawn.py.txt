"""Calibrate on finished 2023 errors only. Retain entire error trajectories."""

import numpy as np

from predict_spawn import average
from prepare_spawn import DAY, SITES, sample
from score_spawn import longest, yesno
from spawn_inputs import CACHE, read, save

KINDS = ("scramble", "intact", "condition")


def context(x):
    h = x["hourly"]
    valid = np.isfinite(h).sum(-1) >= 18
    water = np.where(valid, average(h), np.nan)
    source = water[:, [0, 0, 0, 0, 0, 5, 5, 5, 8]]
    # At a dam or riffle, use recent departure rather than a zero gradient.
    d = water[:, :, -1] - source[:, :, -1]
    local = water[:, :, -1] - average(water)
    d[:, [0, 5, 8]] = local[:, [0, 5, 8]]
    v = np.sqrt(average(np.diff(water, axis=-1) ** 2))
    return np.stack([np.where(np.isfinite(d), d, local), v], axis=-1)


def library(residual, history, g):
    ok = np.isfinite(residual[:, g]).all(-1)
    v = residual[ok, g]
    assert len(v) >= 12
    a = history[ok, g]
    scale = np.maximum(0.05, np.std(a, axis=0))
    prior = a / scale
    # Sixteen independent sets of lead permutations preserve each empirical
    # marginal exactly while removing most coherent path structure.
    generator = np.random.default_rng(20261229 + g)
    permutations = np.concatenate(
        [generator.permuted(v, axis=0) for _ in range(16)], axis=0
    )
    return v, prior, scale, permutations


def ensemble(kind, library, q):
    v, h, scale, m = library
    if kind == "intact":
        return v
    if kind == "scramble":
        return m
    assert kind == "condition"
    dist = np.sum((h - q / scale) ** 2, axis=-1)
    order = np.argsort(dist, kind="stable")
    return v[order[: max(10, len(v) // 2)]]


def check(model, kind, source, target, cal, context):
    prev = source["t_" + model]
    predicted = target["t_" + model]
    shape = predicted.shape
    lo = np.full(shape, np.nan)
    hi = lo.copy()
    info = {}
    daily = lo.copy()
    run = np.full(shape[:2], np.nan)
    for j, name in enumerate(SITES):
        past = library(source["temp"] - prev, cal, j)
        info[name] = len(past[0])
        for i in range(shape[0]):
            if not np.isfinite(predicted[i, j]).all():
                continue
            r = ensemble(kind, past, context[i, j])
            paths = predicted[i, j] + r
            lo[i, j], hi[i, j] = np.quantile(
                paths, [0.1, 0.9], axis=0, method="inverted_cdf"
            )
            daily[i, j] = (paths > 17.5).mean(0)
            run[i, j] = (longest(paths > 17.5) >= 3).mean()
    return lo, hi, daily, run, info


def table(a, b, truth):
    valid = np.isfinite(truth) & np.isfinite(a) & np.isfinite(b)
    x, y, z = a[valid], b[valid], truth[valid]
    if not len(x):
        return None
    width = y - x
    score = width + 10 * (np.maximum(0, x - z) + np.maximum(0, z - y))
    return {
        "n": len(x),
        "coverage": ((z >= x) & (z <= y)).mean(),
        "width": width.mean(),
        "score": score.mean(),
    }


def evaluate(model, kind, source, target, cal, field):
    prediction = target["t_" + model]
    truth = target["temp"]
    # No verifying temperature is passed to generation of interval endpoints.
    a, b, p, r, n = check(model, kind, source, {"t_" + model: prediction}, cal, field)
    valid = np.isfinite(truth) & np.isfinite(prediction)
    limits = {"all": tuple(range(9)), **{site: (j,) for j, site in enumerate(SITES)}}
    scores = {}
    for k, g in limits.items():
        daily = truth[:, g] > 17.5
        point = prediction[:, g] > 17.5
        evt = longest(daily) >= 3
        ok = valid[:, g]
        z = {
            "daily": yesno(p[:, g], daily, ok),
            "day14": yesno(p[:, g, -1], daily[:, :, -1], ok[:, :, -1]),
            "point": yesno(point, daily, ok),
            "run": yesno(r[:, g], evt, ok.all(-1)),
            "point_run": yesno(longest(point) >= 3, evt, ok.all(-1)),
        }
        for key, s in (
            ("interval", slice(None)),
            ("week2_interval", slice(7, None)),
            ("last", slice(-1, None)),
        ):
            z[key] = table(a[:, g, s], b[:, g, s], truth[:, g, s])
        scores[k] = z
    return {"training": n, "scores": scores}


def arrays(y, choice):
    labels = ["prior", "process", choice["hybrid"].removeprefix("cycle_")]
    with np.load(CACHE / f"paths-{y}.npz", allow_pickle=False) as a:
        result = {k: a[k] for k in ["temp", "time", *("t_" + n for n in labels)]}
    return result, list(dict.fromkeys(labels))


def run(y, choice):
    source, labels = arrays(2023, choice)
    target, _ = arrays(y, choice)
    assert source["time"].max() + 14 * DAY < target["time"].min()
    cal = context(sample(2023)[0])
    field = context(sample(y)[0])
    out = {}
    for model in labels:
        d = out[model] = {
            kind: evaluate(model, kind, source, target, cal, field) for kind in KINDS
        }
        for k, z in d["intact"]["scores"].items():
            for label in ("interval", "week2_interval", "last", "daily", "day14"):
                assert z[label] == d["scramble"]["scores"][k][label]
        print(y, model, d["intact"]["scores"]["all"]["last"])
    save(f"interval-{y}", out)


if __name__ == "__main__":
    from freeze_spawn import verify

    verify()
    for y in (2024, 2026):
        run(y, read("choice")["selected"])
