"""Historical storm-shape hypotheses. No further measurements after launch."""

import numpy as np

from gauges_rain import CRE


def historical(q, p):
    ix = np.arange(4, len(q) - 2)
    block = ix[:, None] + np.arange(3)
    ix = ix[np.isfinite(p[block]).all((1, 2))]
    old = q[ix - 1]
    before = np.mean(q[ix[:, None] - np.arange(2, 5)], axis=1)
    events = ix[:, None] + np.arange(3)
    historical_rain = p[events]
    historical_q = q[events]
    return old, before, historical_rain, historical_q


def keys(start, prior, storm, typical):
    # Relative water level, recent trend, rain timing and cumulative volume.
    stage = np.log1p(start / typical)
    slope = stage - np.log1p(prior / typical)
    pattern = np.log1p(storm / 5)
    total = np.log1p(storm.sum(-2) / 5)
    return np.concatenate(
        (stage[..., None, :], slope[..., None, :], pattern, total[..., None, :]),
        axis=-2,
    )


def analogs(forecast, grid, p, history, last):
    data = grid[:, CRE]
    typical = np.median(data, axis=0)
    a, b, rain_hist, hydro = historical(data, p)
    library = keys(a, b, rain_hist, typical)
    out = {}
    support = {}
    for method in ["median", "mean", "volume", "joint"]:
        q0 = last[CRE]
        before = np.mean(history[-3:, CRE], axis=0)
        parts = []
        checks = []
        for i in range(5):
            storm = forecast[3 * i : 3 * i + 3, 0]
            query = keys(q0, before, storm, typical)
            dist = np.mean((library - query) ** 2, axis=1)
            if method == "joint":
                dist = np.repeat(np.mean(dist, axis=1)[:, None], 3, axis=1)
            columns = []
            for j in range(3):
                near = np.argsort(dist[:, j], kind="stable")[:9]
                weights = 1 / (0.01 + dist[near, j])
                checks.append(
                    (
                        np.min(dist[near, j]),
                        float(storm[:, j].sum() > np.max(rain_hist[near, :, j].sum(1))),
                    )
                )
                events = hydro[near, :, j]
                old = a[near, j]
                profile = events + (q0[j] - old)[:, None] * np.exp(-np.arange(1, 4) / 2)
                if method == "volume":
                    ratio = (5 + storm[:, j].sum()) / (5 + rain_hist[near, :, j].sum(1))
                    profile += (
                        np.maximum(events - old[:, None], 0)
                        * (np.clip(ratio, 0.5, 2) - 1)[:, None]
                    )
                if method == "median":
                    columns.append(np.median(profile, axis=0))
                else:
                    columns.append(np.average(profile, axis=0, weights=weights))
            trajectory = np.maximum(np.stack(columns, 1), 0)
            parts.append(trajectory)
            before = np.mean(np.vstack((q0, trajectory[:2])), axis=0)
            q0 = trajectory[-1]
        out["shape-" + method] = np.concatenate(parts)[1:]
        support[method] = {
            "queries": len(checks),
            "maximum_nearest_distance": float(np.max(np.array(checks)[:, 0])),
            "beyond_neighbour_rain": int(np.sum(np.array(checks)[:, 1])),
        }
    return out, support
