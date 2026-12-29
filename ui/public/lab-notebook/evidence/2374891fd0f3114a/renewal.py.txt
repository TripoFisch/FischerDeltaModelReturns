"""Preserve the physical solver. Predict whether a gauge still sees old water."""

import os
from contextlib import chdir
from pathlib import Path
import numpy as np

from change_skill import inputs, get, save, HERE, CASES, read
from common_screen import screen
from gauge_prediction import ALIASES, rt

LAWS = ("mixold", "pushold", "traceold")
BAND = ("full", "outside", "weighted")
ARMS = tuple(law + b for law in LAWS for b in BAND)


def retention(v, q, dt):
    assert len(v) == len(q) + 1 and v[0] > 0
    discharge = np.maximum(0.0, -q[:, 0]) + np.maximum(0.0, q[:, 1])
    turnover = dt * discharge / np.maximum(1.0e-8, v[1:])
    cycles = np.cumsum(turnover)
    # For every initial coordinate m that remains, 0 <= m + integral(q)
    # <= V. Intersect these bounds sequentially to prevent any re-entry.
    disp = np.r_[0.0, np.cumsum(dt * q[:, 0])]
    lower = np.maximum.accumulate(-disp)
    upper = np.minimum.accumulate(v - disp)
    remaining = np.maximum(0.0, upper - lower) / v[0]
    assert np.max(np.diff(remaining)) <= 1.0e-12
    return dict(
        mixold=np.exp(-cycles),
        pushold=np.maximum(0.0, 1.0 - cycles),
        traceold=remaining[1:],
    )


def adjustments(a, sample):
    if a <= 0:
        return dict.fromkeys(BAND, 0.0)
    difference = sample["mean"] - a
    field = max(0.03 * sample["mean"], 5.0)
    variance = sample["variance"]
    excess = max(0.0, abs(difference) - field - np.sqrt(variance))
    gain = difference**2 / (difference**2 + variance + field**2)
    return dict(
        full=difference / a,
        outside=np.sign(difference) * excess / a,
        weighted=gain * difference / a,
    )


def run():
    audit = {}
    history = read(HERE / "point-inputs.json")
    for c in CASES:
        t, issue, obs, hold, names = inputs(c)
        with get(c, "prior") as z:
            np.testing.assert_array_equal(t, z["t"])
            pred = z["y"]
        stats = history[c]["history"]
        assert history[c]["issue"] == issue
        with chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c):
            st, _ = rt.frozen(c)
        w, _, g, i, last, _, clock, gauges, *_ = st
        sample = np.searchsorted(clock, t)
        np.testing.assert_array_equal(clock[sample], t)
        assert clock[i] == issue and g.dt == 300 and sample[-1] == last
        forecast = {name: pred.copy() for name in ARMS}
        report = audit[c] = {}
        for label, k, _ in gauges:
            name = ALIASES.get(label, label)
            if name not in stats:
                continue
            j = names.index(name)
            assert not 2 <= j < 10 and stats[name]["end"] <= issue
            v = w.volume[i : last + 1, k].astype(float)
            q = w.flow[i + 1 : last + 1, k].astype(float)
            weights = retention(v, q, g.dt)
            factors = adjustments(pred[:100, j].mean(), stats[name])
            details = report[name] = dict(channel=g.channel_ids[k], factors=factors)
            for law, weight in weights.items():
                assert np.all((weight >= 0) & (weight <= 1))
                details[law] = dict(
                    hours=float(weight.sum() * g.dt / 3600), final=float(weight[-1])
                )
                for band, f in factors.items():
                    forecast[law + band][:, j] *= 1.0 + f * weight[sample - i - 1]
        assert len(report) == len(stats)
        for name, y in forecast.items():
            assert np.isfinite(y).all() and y.min() >= 0
            np.testing.assert_array_equal(y[:, 2:10], pred[:, 2:10])
            np.savez_compressed(HERE / (c + "-" + name + ".npz"), t=t, y=y)
    save("renewal-fit.json", audit)
    checks = screen("renewal", ARMS)
    for name, d in checks.items():
        print(name, max([v["worst"] for v in d["bands"].values()], key=lambda z: z[-1]))


if __name__ == "__main__":
    run()
