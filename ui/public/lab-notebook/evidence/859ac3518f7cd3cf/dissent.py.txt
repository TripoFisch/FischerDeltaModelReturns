"""Distinguish local forecast spread from spatial differences in change."""

import numpy as np
from coherent import DAY, panel, prior, smooth

# Protocol consumed dynamically by score.forecast.
__all__ = ["NAMES", "panel", "predict"]
NAMES = ("dissent", "full", "opposed", "agree", "half")


def confidence(local, contrast):
    den = local**2 + contrast**2
    return np.divide(local**2, den, out=np.zeros_like(den), where=den > 0)


def predict(x):
    i = x["index"]
    station, _, n = prior(x["panel"], i)
    y = x["pair"]
    if n < 400:
        return {m: y for m in NAMES}, {"n": n}
    slow = x["slow"][:, i]
    change = np.median(x["slow"][:, station], axis=1) - slow
    others = smooth(np.column_stack([x["model"], x["L"]]))
    rms = np.sqrt(np.mean((others - slow[:, None]) ** 2, axis=1))
    u = confidence(rms, change)
    any_flip = (others * slow[:, None] < 0).any(axis=1)
    rise = -np.expm1(-np.maximum(np.arange(1, len(y) + 1) / DAY - 1, 0.0))
    delta = 0.5 * rise * change
    values = {
        "dissent": y + u * delta,
        "full": y + 2 * u * delta,
        "half": y + delta,
        "opposed": y + any_flip * delta,
        "agree": y + (1 - u) * delta,
    }
    return values, {
        "n": n,
        "mean_confidence": float(u.mean()),
        "opposed": int(any_flip.sum()),
        "mean_spread": float(rms.mean()),
    }
