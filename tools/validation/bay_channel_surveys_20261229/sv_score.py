"""Station-balanced comparisons on identical earlier fits and measured test visits."""

from __future__ import annotations

import functools
import operator
import sys
from collections import defaultdict

import numpy as np

from sv_fold import panels, ready
from sv_sources import read, save

METRICS = ("area", "width", "depth", "bulk", "recorded")
OBJECTIVE = ("area", "width", "depth")


def differences(group, forecasts, flow_scale=1.0, area_scale=1.0, width_scale=1.0):
    q = group.targets.q * flow_scale
    q0 = group.targets.q
    a = group.a * area_scale
    w = group.w * width_scale
    v = np.where(group.velocity > 0, group.velocity, np.nan)
    measured = np.stack((a, w, a / w, q0 / a, v), axis=1)
    out = {}
    for key, y in forecasts.items():
        f, h = y.T
        predicted = np.stack((f, h, f - h, np.log(q) - f, np.log(q) - f), axis=1)
        err = predicted - np.log(measured)
        assert np.isfinite(err[:, :4]).all()
        out[key] = err
    return out, measured


def summary(x, y):
    x = np.asarray(x)
    y = np.asarray(y)
    valid = np.isfinite(x + y)
    if np.count_nonzero(valid) == 0:
        return {"n": 0}
    x = x[valid]
    y = y[valid]
    relative = np.expm1(x)
    e = relative * y
    return {
        "n": len(x),
        "rmsle": np.sqrt(np.mean(x * x)),
        "p50": np.median(abs(relative)) * 100.0,
        "p90": np.quantile(abs(relative), 0.9) * 100.0,
        "rmse": np.sqrt(np.mean(e**2)),
        "mae": np.mean(abs(e)),
        "bias": np.mean(e),
        "factor": np.exp(np.mean(x)),
    }


def group_summary(points):
    # Keyed by site so that multiple launch windows do not re-weight a gauge.
    parts = {}
    for k, v in points.items():
        parts[k] = np.concatenate(v, axis=0)
    if not parts:
        return {}
    valid = {k: v for k, v in parts.items() if len(v)}
    if not valid:
        return {}
    out = {}
    for i, field in enumerate(METRICS):
        station = []
        for values in valid.values():
            s = summary(values[:, i], values[:, i + len(METRICS)])
            if s["n"]:
                station.append(s)
        pool = np.vstack(list(valid.values()))
        pooled = summary(pool[:, i], pool[:, i + len(METRICS)])
        if not station:
            out[field] = {"n": 0}
            continue
        out[field] = {
            "n": pooled["n"],
            "sites": len(station),
            "rmsle": np.sqrt(np.mean([s["rmsle"] ** 2 for s in station])),
            "p50": np.median([s["p50"] for s in station]),
            "p90": np.median([s["p90"] for s in station]),
            "pooled": pooled,
        }
    return out


def tables(groups, oracle=False, scales=(1.0, 1.0, 1.0), names=None):
    values = defaultdict(lambda: defaultdict(list))
    sites = defaultdict(dict)
    for group in groups:
        forecast = (
            group.model.with_known_width(group.targets.q, group.w)
            if oracle
            else group.forecast(scales[0])
        )
        if names:
            forecast = {k: forecast[k] for k in names}
        errors, y = differences(group, forecast, *scales)
        for k, err in errors.items():
            values[k][group.key].append(np.hstack([err, y]))
    for name, items in values.items():
        for site, fragments in items.items():
            stack = np.concatenate(fragments, axis=0)
            site_values = {}
            for i, field in enumerate(METRICS):
                vals = summary(stack[:, i], stack[:, i + len(METRICS)])
                site_values[field] = {
                    k: x for k, x in vals.items() if k in ("n", "rmsle", "p50", "rmse")
                }
            sites[site][name] = site_values
    combined = {name: group_summary(vals) for name, vals in values.items()}
    return {"aggregate": combined, "by_site": dict(sites)}


def selection(scores):
    aggregate = scores["aggregate"]
    primary = aggregate["production"]
    totals = {}
    for name, details in aggregate.items():
        for field in OBJECTIVE:
            assert details[field]["n"] == primary[field]["n"]
        totals[name] = np.mean([details[k]["rmsle"] for k in OBJECTIVE])
    rank = sorted(totals, key=lambda k: (totals[k], k))
    challenger = next(k for k in rank if k != "production")
    return {
        "objective": totals,
        "ordered": rank,
        "best_challenger": challenger,
        "beat_development_control": totals[challenger] < totals["production"],
    }


def small(output):
    return {
        k: {
            quantity: [v[m] for m in ("rmsle", "p50")]
            for quantity, v in t.items()
            if v["n"]
        }
        for k, t in output["aggregate"].items()
    }


def score(stage):
    ready(stage)
    subjects, _ = panels(stage)
    if stage == "development":
        t = tables(functools.reduce(operator.iadd, subjects.values(), []))
        chosen = selection(t)
        save("choice", chosen)
        save("development", t)
    chosen = read("choice")["best_challenger"]
    for name, groups in subjects.items():
        full = tables(groups)
        save("scores-" + name, full)
        oracle = tables(groups, True)
        save("known-width-" + name, oracle["aggregate"])
        display = small(full)
        print(
            name,
            chosen,
            [
                (
                    m,
                    [round(x, 4) for x in display["production"][m]],
                    [round(x, 4) for x in display[chosen][m]],
                )
                for m in OBJECTIVE
            ],
            flush=True,
        )


if __name__ == "__main__":
    score(sys.argv[1])
