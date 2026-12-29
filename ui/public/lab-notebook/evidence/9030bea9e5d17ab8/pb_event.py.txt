"""Hydrograph thermal trajectories retain cross-day errors within each week."""

import numpy as np
from cp_event import WINDOWS
from cp_model import GROUPS

from pb_policy import PATHS

EVENTS = ("any", "cold", "hot")
WEEKS = ("first", "second")


def summarize(values, axis):
    # values has a member axis followed by two weeks, seven lead days.
    counts = values.sum(axis=-1)
    first = np.where(values.any(-1), np.argmax(values, axis=-1) + 1, 8)
    return np.stack(
        [
            np.mean(counts > 0, axis=axis),
            np.mean(counts, axis=axis),
            first.mean(axis=axis),
        ],
        axis=-1,
    )


def path_stats(v):
    reshaped = v.reshape(len(v), 2, 7)
    results = []
    for a, b in WINDOWS.values():
        cold = reshaped < a
        hot = reshaped > b
        results.append(
            np.stack([summarize(flag, 0) for flag in (cold | hot, cold, hot)])
        )
    return np.stack(results)


def predictions(forecast, paths):
    scores = np.full((len(PATHS), 2, 3, 2, 3), np.nan)
    if not np.isfinite(forecast).all():
        return scores
    for j, k in enumerate(PATHS):
        if k == "point" or len(paths[k]) >= 20:
            scores[j] = path_stats(forecast + paths[k])
    return scores


def stats(y, x):
    # A first excursion can be absent. Use day eight as a no-event sentinel.
    if not len(y):
        return {"n": 0}
    op, oc, ot = y.T
    ep, ec, et = x.T
    positive = op > 0
    call = ep >= 0.5
    return {
        "n": len(y),
        "events": positive.sum(),
        "called": call.sum(),
        "mean_probability": ep.mean(),
        "brier": np.mean((ep - op) ** 2),
        "miss": (positive & ~call).sum(),
        "false": ((~positive) & call).sum(),
        "mean_count": oc.mean(),
        "expected_count": ec.mean(),
        "mae": np.mean(abs(ec - oc)),
        "rmse": np.sqrt(np.mean((ec - oc) ** 2)),
        "onset_days": np.mean(abs(et[positive] - ot[positive]))
        if positive.any()
        else None,
    }


def score(truth, prediction):
    # truth is launch by gauge by day. Predictions have additional
    # path-method, indicator, direction, forecast-week and summary axes.
    n, g, h = truth.shape
    covered = np.isfinite(truth.reshape(n, g, 2, 7)).all(-1)
    expected = prediction
    result = {}
    for shift in (0, -0.3, 0.3):
        observations = truth + shift
        observed = np.asarray(
            [path_stats(v[None]) for v in observations.reshape(-1, h)]
        ).reshape(n, g, 2, 3, 2, 3)
        for region, k in GROUPS.items():
            table = {}
            for i, name in enumerate(WINDOWS):
                for j, event in enumerate(EVENTS):
                    for w, week in enumerate(WEEKS):
                        y = observed[:, k, i, j, w]
                        x = expected[:, k, :, i, j, w]
                        ok = covered[:, k, w] & np.isfinite(x).all((-1, -2))
                        rows = {
                            kind: stats(y[ok], x[:, :, m][ok])
                            for m, kind in enumerate(PATHS)
                        }
                        table[f"{name}_{event}_{week}"] = rows
            result[f"{region}_{shift}"] = table
    return result
