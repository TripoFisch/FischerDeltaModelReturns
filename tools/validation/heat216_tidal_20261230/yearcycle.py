"""Move only local daily and tidal temperature components, retaining daily means."""

import numpy as np
from dailyrange import basis, fit
from seasonal_check import GROUPS, NAMES, grade, obtain
from yearsignal import LAG, LEAD

METHODS = {"daily": slice(2, 4), "lunar": slice(4, 6), "both": slice(2, 6)}


def limits(early, forecast):
    prior = fit(LAG, early)
    if prior is None:
        return None
    assert np.flatnonzero(np.isfinite(early))[-1] >= 166
    future, _, _ = fit(LEAD, forecast)
    design = basis(LEAD)
    output = {}
    for k, s in METHODS.items():
        addition = (design[:, s] @ (prior[0][s] - future[s])).reshape(14, 24)
        correction = addition - addition.mean(axis=1)[:, None]
        value = forecast + correction.ravel()
        np.testing.assert_allclose(
            value.reshape(14, 24).mean(axis=1),
            forecast.reshape(14, 24).mean(axis=1),
            rtol=0,
            atol=1e-10,
        )
        assert -2 <= value.min() <= value.max() <= 45
        output[k] = value
    return output


def collect(x):
    y = {k: x["direct"].copy() for k in METHODS}
    counts = {s: 0 for s in NAMES}
    for i, j in zip(*np.nonzero(x["enabled"]), strict=True):
        pred = limits(x["history"][i, j], x["direct"][i, j])
        if pred is not None:
            for k, row in pred.items():
                y[k][i, j] = row
            counts[NAMES[j]] += 1
    return y, counts


def slices(x, y, counts):
    pred = {k: x[k] for k in ("hold", "short", "direct")} | y
    isday = ((LEAD % 24) >= 6) & ((LEAD % 24) < 18)
    evidence = {"usable": counts, "parts": {}}
    for g, names in GROUPS.items():
        part = evidence["parts"][g] = {}
        j = [NAMES.index(s) for s in names]
        for k, mask in (("day", isday), ("night", ~isday)):
            z = x["truth"][:, j][:, :, mask]
            part[k] = {"hours": int(np.isfinite(z).sum())}
            for m, values in pred.items():
                part[k][m] = float(
                    np.sqrt(np.nanmean((values[:, j][:, :, mask] - z) ** 2))
                )
    return evidence


if __name__ == "__main__":
    x, _ = obtain()
    pred, counts = collect(x)
    grade(x, pred, slices(x, pred, counts), "yearcycle")
