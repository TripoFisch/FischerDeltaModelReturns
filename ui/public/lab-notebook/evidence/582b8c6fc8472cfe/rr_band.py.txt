"""Historical errors by lead, with 2023 forecasts supplying all calibration."""

import numpy as np

from rr_metrics import LEADS, THRESHOLD


def calibration(z, pred):
    return {
        k: [v[np.isfinite(v)].tolist() for v in (z["daily"] - m).T]
        for k, m in pred.items()
    }


def bands(z, pred, errors):
    seen = z["daily"]
    ok = np.isfinite(seen) & np.isfinite(np.stack(list(pred.values()))).all(0)
    out = {}
    for name, v in pred.items():
        samples = errors[name]
        assert len(samples) == 14 and min(map(len, samples)) >= 50
        low, high = np.stack([np.quantile(a, [0.1, 0.9]) for a in samples], axis=-1)
        assert (low <= high).all()
        a = v + low
        b = v + high
        distance = np.maximum(np.maximum(a - seen, seen - b), 0.0)
        probability = np.stack(
            [
                np.mean(v[:, i, None] + d > THRESHOLD + 1e-10, axis=1)
                for i, d in enumerate(samples)
            ],
            axis=1,
        )
        bs = (probability - (seen > THRESHOLD + 1e-10)) ** 2
        out[name] = {}
        for tag, s in LEADS.items():
            mask = ok[:, s]
            count = mask.sum()
            selected = distance[:, s][mask]
            width = (b - a)[:, s][mask]
            out[name][tag] = {
                "n": count,
                "dates": len(np.unique(z["dates"][:, s][mask])),
                "coverage": (selected == 0).mean(),
                "width": width.mean(),
                "interval_score": (width + 10 * selected).mean(),
                "brier": bs[:, s][mask].mean(),
            }
    return out
