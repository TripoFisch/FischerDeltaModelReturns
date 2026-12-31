"""Redistribute a departure within each two-day wave at fixed trapezoidal volume."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from pairs import digest, releases, interpolate
from waves import HOUR, PAIR_DIGEST, choose

NAMES = ("project", "adjacent", "displacement")
WAVES = "baace8f4ffc2dfd9147ebac17f05c4555d2f68658907373bdb708fa5739ff929"


def widths(t):
    if not np.all(np.diff(t) > 0):
        raise ValueError("non-increasing clock")
    return np.diff(np.r_[t[0], .5 * (t[:-1] + t[1:]), t[-1]])


def projection(w, x, proposal):
    """Shift the proposal by a constant, stopping each sample at the wave extrema."""
    low, high = min(x), max(x)
    a, b = low - max(proposal), high - min(proposal)
    total = w @ x
    for _ in range(60):
        shift = .5 * (a + b)
        result = np.clip(proposal + shift, low, high)
        if w @ result < total:
            a = shift
        else:
            b = shift
    return result


def adjacent(w, x, old):
    """Move water from high to low only if the previous wave supports that timing."""
    slope = np.diff(x)
    # Align the older signal by its mean first, so a pure offset cannot
    # generate a transfer. Positive flux moves from i+1 to i.
    residual = old - x
    residual -= (residual @ w) / w.sum()
    donor = np.minimum(w[:-1], w[1:])
    difference = np.minimum(np.sign(slope)*residual[:-1], -np.sign(slope)*residual[1:])
    flux = donor * np.sign(slope) * np.clip(difference, 0., .25*np.abs(slope))
    return x + np.diff(np.r_[0., flux, 0.]) / w


def displacement(t, w, x, old):
    """Match equal cumulative fractions of the two excess-flow volumes in order."""
    newer, earlier = w * (x - min(x)), w * (old - min(old))
    total = newer.sum()
    if total <= 0. or earlier.sum() <= 0.:
        return x.copy()
    c, p = np.cumsum(newer), np.cumsum(earlier)
    c, p = c/c[-1], p/p[-1]
    # Split wherever either quantile changes nodes, never nearest-neighbor snap.
    edges = np.unique(np.r_[0., c, p, 1.])
    mid = edges[:-1] + .5 * np.diff(edges)
    a, b = t[np.searchsorted(c, mid)], t[np.searchsorted(p, mid)]
    place = a + np.clip(.5 * (b - a), -6., 6.)
    hi = np.clip(np.searchsorted(t, place), 1, len(t)-1)
    lo = hi - 1
    ratio = (place - t[lo]) / (t[hi] - t[lo])
    mass = total * np.diff(edges)
    volume = np.zeros_like(w)
    np.add.at(volume, lo, (1.-ratio)*mass)
    np.add.at(volume, hi, ratio*mass)
    return min(x) + volume / w


def redistribute(t, x, old, proposal):
    w = widths(t)
    if min(x) < 0 or min(old) < 0 or not np.isfinite([t, x, old, proposal]).all():
        raise ValueError("invalid wave")
    if np.ptp(x) == 0 or np.ptp(old) == 0:
        return (x.copy(),) * len(NAMES)
    return projection(w, x, proposal), adjacent(w, x, old), displacement(t, w, x, old)


def blocks(rows, record, previous):
    period = []
    for t, values in rows:
        earlier = (interpolate(*previous[2], t, previous[0])
                   if previous and "cnrfc" in values else None)
        if period and (earlier is None or t - period[-1][0] > 6 * HOUR or
                       (t - record["issue"] - 1) // (48 * HOUR) !=
                       (period[-1][0] - record["issue"] - 1) // (48 * HOUR)):
            yield period
            period = []
        for key in NAMES:
            values[key] = values["change"]
        if earlier is not None:
            period.append((t, values, earlier))
    if period:
        yield period


def distribute(row, record, issues, stats):
    _, previous = choose(record, issues)
    assert row["prior"] == (None if previous is None else [previous[0], previous[1], previous[3]])
    for period in blocks(row["values"], record, previous):
        if len(period) < 4:
            stats["too_short"] += 1
            continue
        t = np.array([(z[0] - period[0][0])/HOUR for z in period], float)
        x = np.array([z[1]["change"] for z in period], float)
        old = np.array([z[2] for z in period], float)
        proposal = np.array([z[1]["travel"] for z in period], float)
        if min(x) < 0. or min(old) < 0.:
            stats["signed"] += 1
            continue
        w = widths(t)
        proposals = redistribute(t, x, old, proposal)
        stats["blocks"] += 1
        stats["samples"] += len(t)
        for key, series in zip(NAMES, proposals):
            error = abs(w @ (series-x))/max(1.e-15, float(w @ x))
            assert error <= 1.e-10 and min(series) >= 0 and np.isfinite(series).all()
            stats["max_closure"] = max(stats["max_closure"], float(error))
            stats["changed_"+key] += int(np.sum(abs(series-x)>1.e-9))
            stats["peak_ratio_"+key] = max(stats["peak_ratio_"+key], float(max(series)/max(max(x), 1.e-15)))
            for (_, values, _), value in zip(period, series):
                values[key] = float(value)
    for _, values in row["values"]:
        for name in ("minimum", "agreement", "travel"):
            del values[name]
    return row


def prepare(agency, paired, locked, destination):
    assert digest(paired) == PAIR_DIGEST and digest(locked) == WAVES
    records = [json.loads(s) for s in paired.read_text().splitlines()]
    keyed = {(r["issue"], r["site"]): r for r in records}
    assert len(records) == len(keyed)
    files = releases(agency, {r["site"]: (r["group"], r["point"]) for r in records})
    stats = Counter()
    destination.mkdir()
    out = destination / "predictions.jsonl"
    with locked.open() as src, out.open("x") as dst:
        for line in src:
            row = json.loads(line)
            r = keyed.pop((row["issue"], row["site"]))
            updated = distribute(row, r, files[r["group"]], stats)
            dst.write(json.dumps(updated, separators=(",", ":"), allow_nan=False) + "\n")
    assert not keyed
    receipt = dict(previous=WAVES, output=digest(out), stats=stats)
    (destination/"receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(receipt)


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
