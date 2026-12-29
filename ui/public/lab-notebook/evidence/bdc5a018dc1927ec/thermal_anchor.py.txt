"""Measure sensitivity to the last observation without deleting any targets."""

import json
import os
from pathlib import Path

import numpy as np

from thermal_memory import HERE, ISSUES, H, inputs, put, sun
from thermal_scores import collect, evaluate

METHODS = (*sun.METHODS, "median5", "median25", "trend", "cap", "outlier", "combine")


def scale(x):
    return max(0.1, 1.4826 * np.median(abs(x - np.median(x))))


def corrected(a, t):
    b, _mean = sun.history(a, t)
    h = (b[:, 0] - t) / H
    x = b[:, 1]
    old = h < h[-1]
    assert h[-1] <= 0
    # Use the exact same daily and lunar constituents as the reference.
    wave = sun.cycles.habitat.waves(h, [12.4206, 24.0])
    X = np.column_stack((np.ones_like(h), h / 168.0, wave))
    fit = np.linalg.lstsq(X, x, rcond=None)[0]
    d = x - wave @ fit[2:]
    last = h > h[-1] - 5
    level = np.median(d[last]) if sum(last) >= 3 else d[-1]
    recent = h > h[-1] - 25
    xx = h[recent] - h[-1]
    design = np.column_stack((np.ones_like(xx), xx))
    trend = np.linalg.lstsq(design, d[recent], rcond=None)[0][0]
    # The diagnostic prediction sees no final sample. Evaluate its error
    # when an unsupported last value would pull the whole horizon along.
    o = np.linalg.lstsq(X[old], x[old], rcond=None)[0]
    v = x - wave @ o[2:]
    m = recent & old
    F = np.column_stack((np.ones(m.sum()), h[m] - h[-1]))
    yhat = np.linalg.lstsq(F, v[m], rcond=None)[0]
    last_error = v[-1] - yhat[0]
    increments = np.diff(v[old])
    hours = np.diff(h[old])
    comparable = increments[hours == 1]
    s = scale(comparable)
    step = v[-1] - v[-2]
    cap = 3 * s * np.sqrt(h[-1] - h[-2])
    limited = np.clip(step, -cap, cap) - step
    r = v[m] - F @ yhat
    # A straight line with large recent residuals deserves little trust.
    var = max(0.01, float(r @ r / len(r)))
    weight = step**2 / (step**2 + var)
    correction = np.array(
        [
            level - d[-1],
            np.median(d[recent]) - d[-1],
            trend - d[-1],
            limited,
            -last_error if abs(step) > cap else 0.0,
            -weight * last_error,
        ]
    )
    return correction, [last_error, step, s, cap, weight]


def run():
    groups, data = inputs()
    with np.load(Path(os.environ["RESEARCH"]) / "build/heat.npz") as z:
        names = z["names"].tolist()
        measured = z["truth"]
        base = z["pred"][:, :, :, :, :5]
    predicted = np.full((*base.shape[:-1], len(METHODS)), np.nan)
    predicted[:, :, :, :, :5] = base
    moves = np.full((len(ISSUES), len(names), 11), np.nan)
    for i, t in enumerate(ISSUES):
        for j, s in enumerate(names):
            if not np.isfinite(base[i, j, 0, 0, 0]):
                continue
            a = data[s]
            shift, check = corrected(a[a[:, 0] <= t], t)
            if i % 14 == 0:
                other = a.copy()
                other[other[:, 0] > t, 1] = 1.0e6
                np.testing.assert_array_equal(corrected(other, t)[0], shift)
            moves[i, j] = np.r_[shift, check]
            predicted[i, j, :, :, 5:] = base[i, j, :, :, 4, None] + shift
    scores, flags = collect(
        names,
        groups,
        measured,
        predicted,
        METHODS,
        json.loads((sun.HERE / "summer.json").read_text()),
    )
    report = evaluate(scores, flags, METHODS)
    for a in METHODS[5:]:
        for group, sites in groups.items():
            impact = {}
            base_error = {}
            for s in sites:
                stats = scores[group]["sites"][s]["all"]
                base_error[s] = stats["daily"]["solar"]["rms"] ** 2 * stats["days"]
                impact[s] = (
                    base_error[s] - stats["daily"][a]["rms"] ** 2 * stats["days"]
                )
            key = max(impact, key=lambda s: abs(impact[s]))
            leftover = sum(impact.values()) - impact[key]
            index = [names.index(s) for s in sites]
            report[a][group].update(
                daily_sse_gain=impact,
                largest=key,
                without_largest=np.sqrt(
                    1.0 - leftover / (sum(base_error.values()) - base_error[key])
                )
                - 1.0,
                changed=int(
                    (abs(moves[:, index, METHODS.index(a) - 5]) > 1.0e-9).sum()
                ),
            )
    put("anchor-scores.json", scores)
    put("anchor-flags.json", flags)
    put("anchor-checks.json", report)
    np.savez_compressed(HERE / "anchor-adjustments.npz", moves=moves, names=names)


if __name__ == "__main__":
    run()
