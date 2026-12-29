"""Apply the two proposed reliability rules to the unchanged water solution."""

import sys
from unittest.mock import patch

import numpy as np

import branch
from replay_tide import HERE, western
from research_start import apply, common, initialize


def persistent(y):
    hourly = y[1:].reshape(72, 12)
    means = [
        float(np.mean(v[np.isfinite(v)])) if np.isfinite(v).any() else np.nan
        for v in hourly
    ]
    daily = []
    for day in np.array(means).reshape(3, 24):
        ok = np.isfinite(day)
        if ok.sum() < 18:
            return {"amplitude": 0.0, "reason": "short day"}
        daily.append(float(day[ok].mean()))
    return {"amplitude": common(daily), "daily": daily}


def run(case, policy, name):
    factor = {"": 1.0, "low3": 0.97, "high3": 1.03, "low10": 0.90, "high10": 1.10}[name]

    def test(st, info, arm):
        _w, _src, g, i, _last, tr, clock, given, _held, hist, values = st
        if arm == "margin":
            return info["fallback"]
        levels = None
        if policy == "days":
            levels = {}
            with np.load(HERE / (case + "-past.npz")) as z:
                assert z["t"][-1] == clock[i]
                for c, a, b in zip(
                    z["keys"].tolist(), z["obs"].T, z["model"].T, strict=True
                ):
                    if c in (117, 229):
                        levels[c] = persistent(np.where(a > 0, factor * a - b, np.nan))
        data = apply(
            western.CFG,
            g,
            tr,
            clock[i - 300 : i + 1],
            hist,
            given,
            values,
            info,
            policy=policy,
            levels=levels,
            scales=(factor, factor),
        )
        if levels:
            data["levels"] = levels
        return data

    from contextlib import nullcontext

    with (
        patch.object(branch, "correct", test),
        (
            patch("replay_tide.initialize", initialize)
            if policy + name == "margin"
            else nullcontext()
        ),
    ):
        branch.run(case, policy + name)


if __name__ == "__main__":
    for policy in ("margin", "days"):
        for name in sys.argv[2:]:
            run(sys.argv[1], policy, name.replace("nominal", ""))
