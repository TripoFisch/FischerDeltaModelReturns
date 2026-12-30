"""Test release-time and arrival-time weighting of the same weather impulse."""

import sys

import numpy as np
from records import load
from seasonal_check import INPUT, NAMES, grade, obtain

sys.path.append(str(INPUT))
from heat_climate import background

MET = load(INPUT / "air-weights.json")
LEAD = np.arange(1, 337)
DAYS = np.arange(15) * 24
METHODS = ("arrival", "twice", "entry")


def pulse(arrivals, memory, factor=1, discount=False):
    if not 0 < memory < 1 or len(arrivals) != 14:
        raise ValueError("Expected 14 successive doses and 0 < memory < 1")
    daily = np.zeros(15)
    for i, value in enumerate(arrivals, 1):
        dose = value * (memory**i if discount else 1.0)
        daily[i] = memory**factor * daily[i - 1] + dose
    return np.interp(LEAD, DAYS, daily)


def energy(x, times, i):
    met = x["sky"][i].mean(axis=1)
    center = times[i] + (np.arange(15) - 0.5) * 86400
    return (met - background(center) @ MET["air"])[1:]


def partition(x, rho, i, j, anomaly):
    r = rho[j]
    dose = anomaly * MET["sites"][NAMES[j]]["gain"]
    direct = x["direct"][i, j]
    original = 0.5 * r ** (LEAD / 24) * pulse(dose, r)
    fixed = direct - original
    # Reconstruct the earlier five-day control from the same component removal.
    limited = 0.5 * r ** (LEAD / 24) * pulse(np.r_[dose[:5], np.zeros(9)], r)
    np.testing.assert_allclose(fixed + limited, x["short"][i, j], rtol=0, atol=1e-10)
    return fixed, dose, original


def compute(x, rho):
    outputs = {k: x["direct"].copy() for k in METHODS}
    counts = {s: 0 for s in NAMES}
    for i in range(142):
        anomaly = energy(x, x["times"], i)
        for j, s in enumerate(NAMES):
            if not x["active"][i, j]:
                continue
            fixed, dose, _orig = partition(x, rho, i, j, anomaly)
            trial = {
                "arrival": pulse(dose, rho[j]),
                "twice": pulse(dose, rho[j], factor=2),
                "entry": pulse(dose, rho[j], discount=True),
            }
            for k, y in trial.items():
                prediction = fixed + 0.5 * y
                assert (
                    np.isfinite(prediction).all()
                    and -2 <= prediction.min() <= prediction.max() <= 45
                )
                outputs[k][i, j] = prediction
            counts[s] += 1
    return outputs, counts


if __name__ == "__main__":
    x, rho = obtain()
    methods, summary = compute(x, rho)
    grade(x, methods, summary, "yearpulse")
