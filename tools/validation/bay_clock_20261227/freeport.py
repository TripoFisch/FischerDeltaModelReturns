"""Probe the Freeport tidal-mean boundary across issue phases and observed cutoffs."""

import json
from pathlib import Path

import numpy as np
import tomllib
from fdmr_plugins.river_routing.calibration import running_mean
from fdmr_runner import delta
from fdmr_store import Store, Value
from history import load
from tides import mismatch

HERE = Path(__file__).resolve().parent
REGION = HERE.parents[2] / "regions/sf-bay-delta"
FEED = next(
    f
    for f in tomllib.loads((REGION / "dsm2.toml").read_text("utf8"))["live"]
    if f["site"] == "11447650"
)
NOW = 1796472000
N = 4 * 96
W = FEED["average_h"] * 4
F = 2 * 96


def one(phase, signal=True, provider=None, average=True):
    store = Store()
    f = FEED.copy()
    if not average:
        f.pop("average_h")
    store.put_values(
        "usgs",
        f["site"],
        "discharge",
        "m3/s",
        [
            Value(
                NOW + i * 900,
                300.0 + (100 * np.sin(2 * np.pi * (i + phase) / W) if signal else 0.0),
            )
            for i in range(-N, 1)
        ],
    )
    if provider:
        store.put_values(
            "cnrfc",
            f["forecast"]["point"],
            "discharge",
            "m3/s",
            [
                Value(
                    NOW + h * 3600,
                    300.0 + (2 * h if provider == "ramp" else 0.0),
                    "2026120512",
                )
                for h in range(49)
            ],
        )
    v, _ = delta.carried_on(
        store, f, NOW - N * 900, N + F + 1, NOW, provider is not None
    )
    return np.array(v[N + 1 :])


def observed():
    data = load()["november", "11447650"]
    s = Store()
    s.put_values(
        "usgs",
        FEED["site"],
        "discharge",
        "m3/s",
        [Value(t, v) for t, v in sorted(data.items())],
    )
    records = []
    for t in sorted(data):
        if t % 3600:
            continue
        before = [data.get(t - i * 900) for i in range(W)]
        after = [data.get(t + i * 900) for i in range(1, W + 1)]
        if None in before or None in after:
            continue
        v, _ = delta.carried_on(s, FEED, t - N * 900, N + F + 1, t, False)
        records.append([np.mean(after), np.mean(before), np.mean(v[N + 1 : N + 1 + W])])
    true, previous, model = np.array(records).T
    return {
        "pairs": len(true),
        "previous": mismatch(true, previous),
        "boundary": mismatch(true, model),
        "hold_departure": rms(model - previous),
    }


def rms(x):
    return float(np.mean(x * x) ** 0.5)


def evaluate():
    results = {}
    for label, provider in [("hold", None), ("flat", "flat"), ("ramp", "ramp")]:
        base = one(0, False, provider)
        diff = np.stack([one(phase, True, provider) - base for phase in range(0, W, 4)])
        results[label] = {
            "max_error": float(abs(diff).max()),
            "phase_rmse": rms(diff),
            "volume_m3": float(abs(diff.sum(axis=1) * 900).max()),
            "flat_first": float(base[0]),
            "flat_last": float(base[-1]),
        }
    results["observed"] = observed()
    results["one_window"] = running_mean([1.0] * W, W)[W // 2]
    results["raw"] = one(25, True, "flat", False)[[0, 47, 95, 191]].tolist()
    return results


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, allow_nan=False))
