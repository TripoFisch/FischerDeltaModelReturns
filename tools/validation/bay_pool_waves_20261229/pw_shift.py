"""Exploratory launch-only responses after inspection of all four windows."""

import numpy as np

from pw_models import CONTROLS, forecasts, saturation
from pw_score import events, timing
from pw_source import samples


def pathways(x, age):
    f = forecasts(x, age)
    t = f["T"]
    h = np.arange(1, 337) + age
    # An early arrival likely loses predictive value when the next
    # generation and heating cycle starts. Let that increment expire.
    earlier = t["shear_direct"]
    stored = t["mean"] + (t["hold"] - t["mean"]) * np.exp(-h / 24.0)
    t["dawn"] = stored + (earlier - stored) * np.exp(-np.maximum(h - 4.0, 0.0) / 3.0)
    # Fast surface passage vs slower displaced water in the full section.
    switch = np.clip((h - 3.0) / 5.0, 0.0, 1.0)
    slow = t["river_capacity_50_anchor"]
    t["two_paths"] = (1.0 - switch) * t["river_anchor"] + switch * slow
    t["mixed_delay"] = (1.0 - switch) * t["river_anchor"] + switch * t[
        "river_slow_anchor"
    ]
    # Coherence uses only the last 10 hours against each past day.
    # Estimate reliability of a common pulse relative to matched
    # timing variation, using a fixed temperature tolerance.
    v = x[:, :, 0, 24:] - x[:, :, 0, :24]

    def residual(lag):
        return ((v[:, 0, -10:] - v[:, 1, -10 - lag : -lag]) ** 2).mean(
            axis=1, keepdims=True
        )

    fast = residual(7)
    delayed = residual(12)
    weight = (delayed + 0.3**2) / (fast + delayed + 2 * 0.3**2)
    t["coherence"] = (
        weight * t["river_anchor"] + (1.0 - weight) * t["river_slow_anchor"]
    )
    evidence = 1.0 / (1.0 + np.minimum(fast, delayed) / 0.3**2)
    t["damped"] = stored + evidence * (t["mixed_delay"] - stored) * np.exp(
        -np.maximum(h - 12.0, 0.0) / 24.0
    )
    t["delayed_store"] = stored + (t["two_paths"] - stored) * np.exp(
        -np.maximum(h - 12.0, 0.0) / 12.0
    )
    return f, {
        "fast_mass": weight[:, 0].tolist(),
        "confidence": evidence[:, 0].tolist(),
    }


NAMES = (
    "dawn",
    "two_paths",
    "mixed_delay",
    "coherence",
    "damped",
    "delayed_store",
    "river_capacity_50_anchor",
    "river_slow_anchor",
    "shear_direct",
    *CONTROLS,
)


def explore(tag, mode):
    x, y, ts, meta = samples(tag, mode)
    f, confidence = pathways(x, meta["age"])
    result = {"issued": len(x), "weights": confidence, "methods": {}}
    scores = {name: timing(f["T"][name] - y[:, 0, 0]) for name in NAMES}
    for name in NAMES:
        z = f["T"][name]
        assert np.isfinite(z).all()
        rows = []
        for period in ("first", "second", "daily", "day14"):
            for base in CONTROLS:
                ctrl = scores[base][period]
                val = scores[name][period]
                assert val["n"] == ctrl["n"]
                for metric in ("mae", "rmse"):
                    if not val["n"] or val[metric] >= ctrl[metric] - 1e-9:
                        rows.append(f"{period}/{metric}/{base}")
        gate = {
            "failures": rows,
            "short_better": not any(a.startswith(("first", "second")) for a in rows),
        }
        alerts = events(f, y, ts, {"T": name, "O": "river_pulse"})["chosen"]
        result["methods"][name] = {
            "gate": gate,
            "score": scores[name],
            "alerts": {k: alerts[k] for k in ("warm16", "warm18", "combined")},
        }
    return result


def test():
    x = np.empty((2, 2, 2, 48))
    x[:, :, 0] = np.array([10.0, 17.0])[:, None, None]
    x[:, :, 1] = saturation(x[:, :, 0])
    for age in (0, 1):
        f, _ = pathways(x, age)
        for k in NAMES:
            err = np.max(abs(f["T"][k] - x[:, 0, 0, -1:]))
            assert err < 1e-10, (k, err)
    x[:, 0, 0, -2] += 0.5
    f, w = pathways(x, 0)
    assert all(np.min(v) >= 0 and np.max(v) <= 1 for v in w.values())
    assert np.isfinite(f["T"]["mixed_delay"]).all()
