"""Daily excursions and overlapping seven-day counts in the existing indicator windows."""

import numpy as np

from cp_model import GROUPS

WINDOWS = {"white": (9, 24), "green": (11.9, 21.9)}


def counts(actual, projected, valid, dates):
    active = valid & actual
    cold = valid & ~actual
    truth_dates = np.broadcast_to(dates[:, None], valid.shape)
    return {
        "n": valid.sum(),
        "event": active.sum(),
        "dates": np.unique(truth_dates[active]).size,
        "miss": (active & ~projected).sum(),
        "false": (cold & projected).sum(),
    }


def rates(actual, projected, valid):
    eligible = valid.all(-1)
    x = actual.sum(-1)[eligible]
    y = projected.sum(-1)[eligible]
    if not len(x):
        return {"n": 0}
    return {
        "n": len(x),
        "truth": (x > 0).sum(),
        "mean": x.mean(),
        "mae": np.mean(abs(y - x)),
        "rmse": np.sqrt(np.mean((y - x) ** 2)),
        "brier": np.mean((y > 0) != (x > 0)),
    }


def evaluate(dates, truth, pred):
    out = {}
    for name, (lo, hi) in WINDOWS.items():
        windows = {}
        for group, k in GROUPS.items():
            reality = truth[:, k]
            subset = np.isfinite(reality) & np.isfinite(
                np.stack(list(pred.values()))[:, :, k]
            ).all(0)
            certain = (
                subset & (np.abs(reality - lo) > 0.5) & (np.abs(reality - hi) > 0.5)
            )
            rows = {}
            for label, z in pred.items():
                p = z[:, k]
                cold = reality < lo
                warm = reality > hi
                low = p < lo
                high = p > hi
                a = cold | warm
                b = low | high
                rows[label] = {
                    "any": counts(a, b, subset, dates),
                    "hot": counts(warm, high, subset, dates),
                    "cold": counts(cold, low, subset, dates),
                    "margin": counts(a, b, certain, dates),
                    "early": rates(a[:, :, :7], b[:, :, :7], subset[:, :, :7]),
                    "late": rates(a[:, :, 7:], b[:, :, 7:], subset[:, :, 7:]),
                }
            windows[group] = rows
        out[name] = windows
    return out
