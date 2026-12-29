"""Complete 24-hour targets for exposure and order-statistic verification."""

import numpy as np
from rr_metrics import THRESHOLD

LEADS = {"all": slice(None), "week2": slice(7, 14), "day14": slice(13, 14)}


def sixth(v):
    return np.partition(v, -6, axis=-1)[..., -6]


def above(v):
    return v > THRESHOLD + 1e-10


def profile(v):
    hot = above(v)
    count = hot.sum(-1)
    level = sixth(v)
    assert np.array_equal(count >= 6, above(level))
    return {
        "sixth": level,
        "max": v.max(-1),
        "hours": count,
        "degree": np.maximum(v - THRESHOLD, 0.0).sum(-1),
        "event": above(level),
        "run": np.lib.stride_tricks.sliding_window_view(hot, 6, axis=-1)
        .all(-1)
        .any(-1),
    }


def points(z, p, indices, offset=0.0, clean=False):
    out = {}
    truth = z["hours"][indices] + offset
    mask = np.isfinite(truth).all(-1) & np.isfinite(
        np.stack([v[indices] for v in p.values()])
    ).all((0, 3))
    if clean:
        mask &= z["clean"][indices]
    for label, lead in LEADS.items():
        ok = mask[:, lead]
        times = z["dates"][indices, lead][ok]
        if not ok.sum():
            out[label] = {"n": 0}
            continue
        dates, m, n = np.unique(times, return_inverse=True, return_counts=True)
        obs = truth[:, lead][ok]
        actual = profile(obs)
        row = {}
        for k, v in p.items():
            value = v[indices, lead][ok]
            pred = profile(value)

            def stats(e, n=n, m=m, dates=dates):
                sq = e**2
                return {
                    "rmse": np.sqrt(sq.mean()),
                    "date_rmse": np.sqrt((sq / n[m]).sum() / len(dates)),
                    "mae": abs(e).mean(),
                    "bias": e.mean(),
                }

            result = {
                key: stats(pred[key] - actual[key])
                for key in ("sixth", "max", "hours", "degree")
            }
            delta = value - obs
            result["hourly"] = {
                "rmse": np.sqrt((delta**2).mean()),
                "date_rmse": np.sqrt(((delta**2).mean(-1) / n[m]).sum() / len(dates)),
                "mae": abs(delta).mean(),
            }
            for key in ("event", "run"):
                missed = actual[key] & ~pred[key]
                false = pred[key] & ~actual[key]
                result[key] = {
                    "miss": missed.sum(),
                    "false": false.sum(),
                    "miss_dates": np.unique(times[missed]).size,
                    "false_dates": np.unique(times[false]).size,
                }
            row[k] = result
        out[label] = {
            "n": ok.sum(),
            "dates": len(dates),
            "events": actual["event"].sum(),
            "positive_dates": np.unique(times[actual["event"]]).size,
            "runs": actual["run"].sum(),
            "scores": row,
        }
    return out


def thresholds(z, p):
    truth = z["hours"]
    ok = np.isfinite(truth).all(-1)
    obs = np.where(ok, sixth(truth), np.nan)
    return {"daily": obs, "dates": z["dates"]}, {k: sixth(v) for k, v in p.items()}
