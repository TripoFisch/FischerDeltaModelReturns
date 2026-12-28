"""Research-only full-window mean join. No native forecasts are evaluated."""

import json

import numpy as np
from fdmr_plugins.river_routing.calibration import running_mean
from freeport import F, N, W


def bridge(measured, forecast):
    # The first forecast sample is the value at issue. Use only the initial
    # continuous part to avoid introducing a second, unsupported transition.
    stop = next((i for i, y in enumerate(forecast) if y is None), len(forecast))
    if stop < W:
        return None
    left = running_mean(measured, W)
    right = running_mean(forecast[:stop], W)
    start = len(measured) - 1
    i = len(measured) - W + W // 2
    j = W // 2
    if i < 0 or left[i] is None:
        return None
    current = left[i]
    target = right[j]
    return np.array(
        [
            current + (target - current) * (start + h - i) / (start + j - i)
            if h < j
            else right[h]
            for h in range(stop - W + j + 1)
        ]
    )


def evaluate():
    out = {}
    for label, slope in [("flat", 0.0), ("ramp", 0.5)]:
        past = np.arange(-N, 1)
        next_times = np.arange(F + 1)
        for provider in ("tidal", "mean"):
            diffs = []
            for phase in range(0, W, 4):

                def signal(x, phase=phase):
                    return 100 * np.sin((x + phase) * np.pi * 2 / W)

                left = 300.0 + past * slope + signal(past)
                right = 300.0 + next_times * slope
                if provider == "tidal":
                    right += signal(next_times)
                candidate = bridge(left, right)
                # The even-width centre denotes an interval ending half a
                # step after the mean of its actual sample timestamps.
                trend = 300.0 + slope * (np.arange(len(candidate)) - 0.5)
                diffs.append(candidate - trend)
            out[label + "_" + provider] = {
                "peak_error": float(np.max(np.abs(diffs))),
                "n_steps": len(candidate),
            }
    assert bridge([1.0] * W, [1.0] * (W - 1)) is None
    assert bridge([1.0] * W, [1.0] * 60 + [None] + [1.0] * W) is None
    assert bridge([None] * W, [1.0] * W) is None
    assert all(r["peak_error"] < 1e-9 for r in out.values())
    return out


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
