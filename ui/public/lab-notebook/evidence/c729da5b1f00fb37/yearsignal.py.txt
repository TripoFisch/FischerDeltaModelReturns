"""Hourly component transfer to the open 2024 statistical water model."""

import numpy as np
from dailyrange import fast_terms, fit
from seasonal_check import GROUPS, NAMES, grade, obtain

MODES = ("proxy", "always", "cycle", "increments")
LEAD = np.arange(1, 337)
LAG = np.arange(-167, 1)
PHASE = (np.arange(14)[:, None] * 24 + np.array([10, 16, 22])).ravel()


def atmosphere(met, base):
    """Three archived phases in each complete trailing day. No interpolated weather."""
    fields = met[1:].ravel() - base[PHASE - 1]
    at = np.maximum(24, LEAD)
    eligible = (PHASE[None, :] <= at[:, None]) & (PHASE[None, :] > at[:, None] - 24)
    assert np.all(eligible.sum(axis=1) == 3)
    return np.sum(eligible * fields, axis=1) / 3


def slow(y):
    avg = np.convolve(y, np.ones(24) / 24, mode="valid")
    return np.pad(avg, (11, 12), mode="edge")


def frame(x, rho, i, slots):
    rows = {}
    for j in slots:
        z = x["history"][i, j]
        if not (x["enabled"][i, j] and x["active"][i, j]):
            continue
        trained = fit(LAG, z)
        if trained is None:
            continue
        coef, n, condition = trained
        last = int(np.flatnonzero(np.isfinite(z))[-1])
        assert (
            n >= 120
            and condition < 1000
            and LAG[last] >= -1
            and z[last] == x["hold"][i, j, 0]
        )
        base = x["direct"][i, j]
        low = slow(base)
        formula = fast_terms(LEAD, LAG[last], coef, None)
        changes = atmosphere(x["sky"][i], base)
        rows[j] = {
            "air_minus_water": changes,
            "memory": rho[j] ** (1 / 24),
            "anchor": z[last],
            "base": base,
            "fast": base - low,
            "low": low - low[0],
            "local": formula,
            "age": int(-LAG[last]),
        }
    return rows


def signal(terms, rate):
    steps = np.median([np.diff(t["low"]) for t in terms], axis=0)
    power = rate ** (LEAD - 1)
    delta = np.zeros(336)
    delta[1:] = power[1:] * np.cumsum(steps / power[1:])
    return delta


def cases(row, others):
    f = row["memory"]
    move = signal(others, f)
    temp = row["base"]
    pulse = row["local"]["combined"]
    envelope = (row["air_minus_water"] < 0).astype(int)
    mask = f ** (np.cumsum(envelope) - envelope[0])
    raw = row["anchor"] + pulse + move
    output = {
        "proxy": temp + mask * (raw - temp),
        "always": temp + f ** (LEAD - 1) * (raw - temp),
        "cycle": temp + mask * (row["anchor"] + pulse + row["low"] - temp),
        "increments": temp
        + mask * (row["anchor"] + row["fast"] - row["fast"][0] + move - temp),
    }
    return output


def compute(x, rho):
    result = {k: x["direct"].copy() for k in MODES}
    counts = {}
    for group, names in GROUPS.items():
        ids = [NAMES.index(s) for s in names]
        counts[group] = {s: 0 for s in names}
        for i in range(142):
            accepted = frame(x, rho, i, ids)
            if len(accepted) < 4:
                continue
            for j, row in accepted.items():
                other = [v for k, v in accepted.items() if k != j]
                values = cases(row, other)
                for key, y in values.items():
                    assert np.isfinite(y).all() and y.min() >= -2 and y.max() <= 45
                    result[key][i, j] = y
                counts[group][NAMES[j]] += 1
    return result, counts


if __name__ == "__main__":
    x, rho = obtain()
    out, counts = compute(x, rho)
    grade(x, out, counts, "yearsignal")
