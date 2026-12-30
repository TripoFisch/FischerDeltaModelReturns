"""Partial pooling of absolute thermometer errors across completed issues."""

from pathlib import Path
import sys

import numpy as np
from support import (
    TARGETS,
    SITES,
    earlier,
    load,
    limits,
    observed,
    output,
    report,
    west,
)


def mixture(rows, weight_by_row, p=0.8):
    """Inverse empirical CDF after normalizing positive packet weights."""
    w = np.array(weight_by_row, dtype=float)
    if (
        not len(rows)
        or not np.isfinite(w).all()
        or w.min() < 0
        or w.sum() <= 0
        or not 0 < p <= 1
    ):
        raise ValueError("Invalid weights or probability")
    w = w / w.sum()
    samples = np.concatenate([r["previous"] for r in rows])
    mass = np.concatenate(
        [
            np.full(len(r["previous"]), v / len(r["previous"]))
            for r, v in zip(rows, w, strict=True)
        ]
    )
    order = np.argsort(samples, kind="stable")
    cdf = np.cumsum(mass[order], dtype=np.longdouble)
    # Tolerate roundoff if a packet ends exactly on the requested percentile.
    i = np.searchsorted(cdf, p - 1e-14)
    return float(samples[order[i]])


def weights(rows, select):
    """Equal mass per included start, then per contributing sensor."""
    ok = np.array([select(r) for r in rows], dtype=bool)
    keys = np.array([r["key"] for r in rows])
    available = set(keys[ok])
    out = np.zeros(len(rows))
    for k in sorted(available):
        take = (keys == k) & ok
        out[take] = 1.0 / (len(available) * take.sum())
    return out


def adaptive(rows, n):
    if n == 0:
        return 0.0
    groups = [
        [
            np.quantile(r["previous"], 0.8, method="higher")
            for r in rows
            if r["site"] == s
        ]
        for s in SITES
    ]
    groups = [g for g in groups if len(g) >= 2]
    if len(groups) < 2:
        return 0.0
    within = [np.var(g, ddof=1) for g in groups]
    noise = np.mean(within) / n
    means = np.array([np.mean(g) for g in groups])
    between = max(
        0.0,
        np.var(means, ddof=1)
        - np.mean([v / len(g) for v, g in zip(within, groups, strict=True)]),
    )
    return float(between / (between + noise)) if between + noise > 0 else 0.0


def predict(train, site, *, inner=False):
    assert len(set(r["key"] for r in train)) >= (2 if inner else 3)
    same = weights(train, lambda r: r["site"] == site)
    zone = weights(train, lambda r: west(r["site"]) == west(site))
    shared = weights(train, lambda r: True)
    n = int(np.count_nonzero(same))
    if not zone.any():
        zone = shared
    w = n / (n + 3.0)
    a = adaptive(train, n)
    return dict(
        **limits(train),
        shared=mixture(train, shared),
        partial=mixture(train, w * same + (1.0 - w) * shared),
        region=mixture(train, w * same + (1.0 - w) * zone),
        adaptive=mixture(train, a * same + (1.0 - a) * shared),
    ), dict(n=n, partial_weight=w, adaptive_weight=a)


def run(rows):
    calls, audit = [], []
    for r in rows:
        if r["key"] not in TARGETS:
            continue
        rad, proof = predict(earlier(rows, r), r["site"])
        calls.append(observed(r, rad))
        audit.append(
            dict(start=r["key"], band=r["band"], site=r["site"], radii=rad, **proof)
        )
    return report(calls, audit)


if __name__ == "__main__":
    output(run(load(*map(Path, sys.argv[1:]))))
