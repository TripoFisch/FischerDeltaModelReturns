"""No selection or threshold changes on the independent windows."""

from __future__ import annotations

import numpy as np
from ax_line import METHODS, points
from ax_sources import summary
from im_masks import THRESHOLDS

from gp_panel import describe, water
from gp_sources import LABELS, read, save, station


def trial():
    tracks = read("paths")
    outcomes = {}
    for site in LABELS:
        results = {}
        track = tracks[site]
        for cutoff, env in water(site, 2022).items():
            metrics = {}
            for method in METHODS:
                d = env.distance(points(track, method)[np.asarray(track["use"])])
                assert np.isfinite(d).all()
                metrics[method] = summary(d)
            results[str(cutoff)] = metrics
        outcomes[site] = results
    return outcomes


def vector(x):
    return [x["p50"], x["p90"], *x["percent"]]


def comparisons(places, after, before):
    a, b = np.array(after), np.array(before)
    change = a - b
    change[:, :2] *= -1.0
    n = len(a)
    rng = np.random.default_rng(271229)
    sample = rng.integers(0, n, size=(4000, n))
    interval = np.quantile(np.mean(change[sample], axis=1), [0.025, 0.975], axis=0)
    return {
        "places": list(places),
        "prior": np.mean(b, axis=0),
        "new": np.mean(a, axis=0),
        "improvement": np.mean(change, axis=0),
        "interval": interval,
        "omit": {
            k: np.mean(np.delete(change, i, axis=0), axis=0)
            for i, k in enumerate(places)
        },
        "ceiling": {
            k: np.array(y[2:]) == 100.0 for k, y in zip(places, b, strict=True)
        },
        "largest_15_loss": max(0.0, -np.min(change[:, 3])),
        "passes": bool(
            np.min(np.mean(change, axis=0)) > 0 and np.min(change[:, 3]) >= -5.0
        ),
    }


def grouped(report, method, cut):
    keys = list(report)
    after = np.array([vector(report[k][cut][method]) for k in keys])
    before = np.array([vector(report[k][cut]["prior"]) for k in keys])
    names = [station(k)["reach"] for k in keys]
    rivers = list(dict.fromkeys(names))

    def pool(values):
        return [np.mean(values[np.asarray(names) == k], axis=0) for k in rivers]

    return {
        "window": comparisons(keys, after, before),
        "river": comparisons(rivers, pool(after), pool(before)),
    }


def run():
    from gp_lock import selected

    selected()
    describe(2022)
    panel = trial()
    save("transfer", panel)
    scores = {}
    valid = read("topology")
    for method in METHODS[1:]:
        scores0 = {str(c): grouped(panel, method, str(c)) for c in THRESHOLDS}
        failed = [k for k in LABELS if not valid[k][method]["accepted"]]
        okay = not failed and all(
            q["passes"] for g in scores0.values() for q in g.values()
        )
        scores[method] = {
            "statistics": scores0,
            "geometry_rejected": failed,
            "pass": okay,
        }
    save("effects", scores)


if __name__ == "__main__":
    run()
