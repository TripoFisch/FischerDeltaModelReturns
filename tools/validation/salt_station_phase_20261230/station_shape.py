"""Transfer only pulse shape to a forecast using observations through issue."""

from pathlib import Path
import sys

import numpy as np

from phase_trust import apply
from freeze_shape import BASE, freeze
from window41 import smooth

METHODS = ("common", "fixed", "moving", "spread", "agreement")


def shared(a, b):
    return np.where(a * b > 0.0, 0.5 * np.sign(a) * np.minimum(abs(a), abs(b)), 0.0)


def shape(y, x):
    # Exclude the hydraulic level adjustment altogether.
    out, _ = apply(y[:, None], x[:, None], np.zeros(1), np.ones(1, dtype=bool))
    return {name: v[:, 0] for name, v in out.items()}


def spread(y, x):
    previous = []
    for i in range(3):
        block = y[-100 * (i + 1) : -100 * i or None]
        use = np.isfinite(block) & (block >= 0)
        if use.sum() >= 75:
            lo, hi = np.quantile(block[use], [0.1, 0.9])
            previous.append(hi - lo)
        elif i == 0:
            return np.zeros_like(x)
    lo, hi = np.quantile(x[:100], [0.1, 0.9])
    if len(previous) < 2 or hi - lo < 1.0e-8:
        return np.zeros_like(x)
    amplitude = np.clip(0.5 * (np.median(previous) / (hi - lo) - 1), -0.5, 1.0)
    return amplitude * (x - smooth(x))


def station(history, mean, lag, echo):
    np.testing.assert_allclose(mean, 0.5 * (lag + echo), rtol=1.0e-10)
    last = history[-100:]
    if (np.isfinite(last) & (last >= 0)).sum() < 75:
        return {k: mean.copy() for k in METHODS}
    result = shape(history, mean)
    a, b = [shape(history, model)["continuous"] for model in (lag, echo)]
    fields = {
        "common": result["common"],
        "fixed": result["coherent"],
        "moving": result["continuous"],
        "spread": spread(history, mean),
        "agreement": shared(a, b),
    }
    weight = np.exp(-np.arange(1, len(mean) + 1) / 480.0)
    return {
        name: np.maximum(0.0, mean + change * weight) for name, change in fields.items()
    }


if __name__ == "__main__":
    folder = Path(sys.argv[2])
    if sys.argv[1] == "forecast":
        freeze(folder, METHODS, station)
    elif sys.argv[1] == "grade":
        from score_shape import score

        score(folder, folder, BASE + METHODS, Path(__file__).with_name("receipts.json"))
    else:
        raise ValueError("expected forecast or grade")
