"""Attenuated pre-issue thermal change sharing across stations."""

import sys
from pathlib import Path

import numpy as np
from replicate import ends, inputs, save
from season import NAMES, SOURCE
from shadow import smooth


def fit(a, b):
    valid = np.isfinite(a) & np.isfinite(b)
    if valid.sum() < 100:
        return 0.0, 0.0, 0.0
    x, y = a[valid], b[valid]
    rms = np.linalg.norm(x)
    other = np.linalg.norm(y)
    if min(rms, other) == 0:
        return 0.0, 0.0, 0.0
    gain = float(np.clip((x @ y) / (y @ y), 0.0, 2.0))
    similarity = float(np.clip((x @ y) / (rms * other), 0.0, 1.0) ** 2)
    return gain, similarity, float(min(2.0, rms / other))


def run(root):
    controls = inputs(root)
    forecasts = controls["confidence"]
    alternatives = {k: forecasts.copy() for k in ("response", "similarity", "scale")}
    ramp = -0.5 * np.expm1(-np.maximum(np.arange(1, 337) / 24.0 - 1.0, 0.0))
    with np.load(SOURCE / "weather-2024.npz", allow_pickle=False) as z:
        series = {s: dict(z[s][:, :2]) for s in NAMES}
    applied = 0
    for i, issue in enumerate(controls["times"]):
        clock = issue + np.arange(-167, 1) * 3600
        assert clock[-1] == issue
        history = np.array([[series[s].get(t, np.nan) for t in clock] for s in NAMES])
        delta = history[:, 24:] - history[:, :-24]
        low = smooth(forecasts[i].T, 25)
        low -= low[0].copy()
        for group in ends(root):
            active = [j for j in group if controls["enabled"][i, j]]
            if len(active) < 4:
                continue
            for j in active:
                peers = [b for b in active if b != j]
                applied += 1
                slope, w, scale = np.array([fit(delta[j], delta[b]) for b in peers]).T
                for name, ratio in (
                    ("response", slope),
                    ("similarity", np.ones_like(slope)),
                    ("scale", scale),
                ):
                    common = low[:, peers] * ratio[None, :]
                    inc = ((common - low[:, j : j + 1]) * w[None, :]).mean(axis=1)
                    alternatives[name][i, j] += ramp * inc
    save(root, "response", controls, alternatives, {"eligible": applied})


if __name__ == "__main__":
    run(Path(sys.argv[1]))
