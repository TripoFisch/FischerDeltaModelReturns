"""Refit both lag and echo as of the last delivered quarter, then advance to issue."""

import json
import sys
from pathlib import Path

import numpy as np

from freeze_shape import CACHE, DATES, OLD, admit, content, controls, read
from launch import TIDE, launch
from stationfit import factors
from window41 import ceiling, prior_wave, smooth, timing

DELAYS = {"now": 0, "hour": 4, "six": 24, "spike": 0}
METHODS = ("hold", "mean", "offset", "median", "phase")


def baseline(t, v, ft):
    """Rebuild only the two required components, even beyond 336 h.

    The earlier suite also computed an unused 348 h echo. Its centred
    filter would overrun a shortened history on a delayed final day.
    The 360 h echo below still has at least 72 quarters of margin.
    """
    forecasts, notes = factors(t, v, ft, False)
    if not notes.get("dense"):
        return None
    lead = np.arange(1, len(ft) + 1)
    assert np.array_equal(ft, t[-1] + lead * 900)
    direct = forecasts["direct"]
    weight = 0.5 + 0.5 * np.cos(np.pi * np.clip((lead / 4 - 120) / 25, 0.0, 1.0))
    level = (
        direct + (forecasts["fade"] - direct) * weight if notes["strict"] else direct
    )
    wave = level - smooth(level)
    ids = len(v) - 1 + lead - 1440
    assert ids.min() >= 48 and ids.max() + 48 < len(v)
    echo = (v - smooth(v))[ids]
    mix = 0.5 * prior_wave(v)
    guard = ceiling(np.where(np.isfinite(echo), level + mix * (echo - wave), level))
    a, b = timing(t, v)
    lag = level
    if a is not None and b is not None and a + b:
        shifted = np.interp(lead + (a + b) / 2, lead, wave)
        lag = ceiling(level + np.exp(-lead / 480.0) * (shifted - wave))
    return forecasts["hold"], lag, guard


def correct(v, mean):
    """Use the median of local differences. Phase may only move an existing wave."""
    observed = v[-5:]
    valid = np.isfinite(observed)
    if valid.sum() < 4:
        return mean.copy(), mean.copy()
    # Slopes are changes per quarter. Use the median of all observed
    # pairwise slopes to tolerate one isolated bad value.
    x = np.arange(-4, 1)[valid]
    y = observed[valid]
    i, j = np.triu_indices(len(x), 1)
    past = np.median((y[j] - y[i]) / (x[j] - x[i]))
    future = np.median(np.diff(mean[:5]))
    err = np.median(y - (mean[0] + (x - 1) * future))
    lead = np.arange(1, len(mean) + 1)
    med = np.maximum(0, mean + err * np.exp(-lead / (0.5 * TIDE)))
    phase = mean.copy()
    if past * future > 0:
        shift = np.clip(err / future, -4.0, 4.0) * np.exp(-lead / TIDE)
        phase = np.interp(lead + shift, lead, mean)
    return med, phase


def prepare(train, issue, count, condition):
    delay = DELAYS[condition]
    last = issue - delay * 900
    t = last + 900 * np.arange(-2784, 1)
    use = train["t"] <= last
    available = train["y"][use]
    np.testing.assert_array_equal(t[-len(available) :], train["t"][use])
    v = np.full((len(t), 43), np.nan)
    v[-len(available) :] = available
    if condition == "spike":
        for x in v.T:
            ok = np.flatnonzero(np.isfinite(x))
            if len(ok):
                x[ok[-1]] *= 1.3
    ft = last + 900 * np.arange(1, count + delay + 1)
    assert ft[delay] == issue + 900
    return t, v, ft


def project(train, issue, count, condition):
    t, values, ft = prepare(train, issue, count, condition)
    delay = DELAYS[condition]
    out = {key: np.full((count, 43), np.nan) for key in METHODS}
    out["t"] = ft[delay:]
    for j, v in enumerate(values.T):
        control = baseline(t, v, ft)
        if control is None:
            continue
        hold, lag, guard = control
        mean = 0.5 * (lag + guard)
        offset = launch(v, mean, lag, guard)["offset"]
        med, phase = correct(v, mean)
        for name, x in zip(METHODS, (hold, mean, offset, med, phase), strict=True):
            assert np.isfinite(x).all() and x.min() >= 0
            out[name][:, j] = x[delay:]
    return out, content({"t": t, "history": values})


def freeze(folder, condition):
    index, earlier, models = controls()
    jobs = {}
    receipt = folder / (condition + ".json")
    allowed = [receipt]
    for case in DATES:
        for cut in ("actual", "week"):
            key = case + "-" + cut
            r = index["cases"][case] if cut == "actual" else earlier[case]
            train = (
                OLD / "work" / (case + "-train.npz")
                if cut == "actual"
                else CACHE / "cards" / (case + "-past.npz")
            )
            dest = folder / (condition + "-" + key + ".npz")
            allowed.extend((train, dest))
            prior = CACHE / "trace" / (key + ".npz")
            if condition == "now":
                allowed.append(prior)
            jobs[key] = (r, train, dest, prior)
    admit(allowed)
    receipts = {}
    for key, (r, train, dest, prior) in jobs.items():
        data = read(train, r["train" if "train" in r else "sealed"])
        result, history = project(data, r["issue"], r.get("n", 1344), condition)
        if condition == "now":
            reference = read(prior, models[key]["hash"])
            for name in ("t", "hold", "mean"):
                np.testing.assert_allclose(
                    result[name], reference[name], rtol=1.0e-12, atol=1.0e-7
                )
        np.savez(dest, **result)
        receipts[key] = dict(
            cutoff=r["issue"] - 900 * DELAYS[condition],
            history=history,
            forecast=content(result),
            count=int(np.isfinite(result["mean"][0]).sum()),
        )
    receipt.write_text(json.dumps(receipts, indent=1) + "\n")
    print(condition, len(receipts), sum(row["count"] for row in receipts.values()))


if __name__ == "__main__":
    freeze(Path(sys.argv[1]), sys.argv[2])
