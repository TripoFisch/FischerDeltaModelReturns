"""Trajectory matching using only simulated water-temperature changes."""

from pathlib import Path
import sys

import numpy as np
from support import TARGETS, earlier, limits, observed, output, report, load
from pool import weights
from tails import assess, point

MATCH = {
    "balanced": [],
    "trend": [0, 1],
    "transition": [2, 3],
    "combined": list(range(5)),
}


def features(series):
    pair = np.column_stack([series[k] for k in ("thermal", "travel")])
    days = np.array([pair[i : i + 96].mean(axis=0) for i in range(0, len(pair), 96)])
    return np.column_stack(
        [
            days - days[0],
            np.diff(days, axis=0, prepend=days[:1]),
            np.full(len(days), days[0, 1] - days[0, 0]),
        ]
    )


def days_of(row):
    return (row["time"] - row["origin"] - 1) // 86400


def archive(train):
    samples = []
    for row, w in zip(train, weights(train, lambda _: True), strict=True):
        x = features(row["future"])
        labels = days_of(row)
        days = np.unique(labels)
        for day in days:
            samples.append(
                (
                    w / len(days),
                    row["key"],
                    x[day],
                    row["residual"]["previous"][labels == day],
                )
            )
    weight, keys, cols, errors = zip(*samples, strict=True)
    x = np.array(cols)
    w = np.array(weight)
    mean = w @ x
    sd = np.sqrt(w @ ((x - mean) ** 2))
    sd[np.ptp(x, axis=0) == 0] = 0.0
    return w, np.array(keys), x, sd, errors


def match(train, target, columns):
    w, keys, x, sd, _ = train
    cols = [j for j in columns if sd[j] > 0]
    d = ((x[:, cols] - target[cols]) / sd[cols]) ** 2
    log = np.log(w) - 0.5 * np.sum(d, axis=1)
    raw = np.exp(log - log.max())
    raw = raw / raw.sum()
    count = 1.0 / sum(raw[keys == k].sum() ** 2 for k in sorted(set(keys)))
    return (count * raw + w) / (1.0 + count), float(count)


def predict(train, series):
    """Never receives target observations, their timestamps or availability."""
    w, keys, x, sd, errors = train
    values = np.concatenate(errors)
    order = np.argsort(values, kind="stable")
    count = np.array([len(e) for e in errors])
    ix = np.repeat(np.arange(len(errors)), count)[order]
    estimates = []
    for day in features(series):
        row = {}
        for k, columns in MATCH.items():
            p, n = match(train, day, columns)
            cum = np.cumsum((p / count)[ix], dtype=np.longdouble)
            z = values[order[np.searchsorted(cum, np.array([0.1, 0.5, 0.9]) - 1e-14)]]
            row[k] = (z.tolist(), n)
        estimates.append(row)
    return estimates


def run(rows):
    calls, audit = [], []
    for r in rows:
        if r["key"] not in TARGETS:
            continue
        train = earlier(rows, r)
        out = predict(archive(train), r["future"])
        labels = days_of(r)
        item = observed(r, limits(train))
        item["point"] = dict(r["residual"])
        for d in np.unique(labels):
            audit.append(
                dict(
                    key=r["key"],
                    site=r["site"],
                    day=int(d + 1),
                    offsets_and_starts=out[d],
                )
            )
        diff = r["residual"]["previous"]
        for k in MATCH:
            t = np.array([q[k][0] for q in out])[labels].T
            item["scores"][k] = assess(diff, t)
            item["point"][k] = diff - t[1]
        calls.append(item)
    result = report(calls, audit)
    result["point"] = point(calls)
    original = result["overall"]["previous"]
    for k, r in result["overall"].items():
        result["passed"][k] = bool(
            result["passed"][k]
            and r["colder"] < original["colder"]
            and r["coverage"] >= original["coverage"]
        )
    return result


if __name__ == "__main__":
    output(run(load(*map(Path, sys.argv[1:]))))
