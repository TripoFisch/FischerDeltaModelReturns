"""Keep complete days and separate heat-exposure screens from daily mean error."""

from datetime import UTC, datetime

import numpy as np
from az_records import hourly
from rr_metrics import alerts
from source_hours import DAY, stamp


def event(z, forecast, condition, allowed):
    seen = z["hours"]
    valid = (
        np.isfinite(seen).all(-1)
        & np.isfinite(np.stack(list(forecast.values()))).all(0)
        & allowed
    )
    truth = condition(seen.mean(-1)[valid])
    dates = z["dates"][valid]
    return {
        "n": len(truth),
        "dates": np.unique(dates).size,
        "events": truth.sum(),
        "observed_dates": np.unique(dates[truth]).size,
        "scores": {
            k: {
                "miss": (truth & ~condition(pred[valid])).sum(),
                "false": (~truth & condition(pred[valid])).sum(),
            }
            for k, pred in forecast.items()
        },
    }


def exposure(y, x, z, p):
    key = "FRA25"
    prev = x[key + "_cycle"]
    diff = np.where(
        np.isfinite(prev).all(1, keepdims=True), prev - x[key][:, None], 0.0
    )
    predictions = {k: v[:, :, None] + diff[:, None, :] for k, v in p[key].items()}
    np.testing.assert_allclose(predictions["mean"].mean(-1), p[key]["mean"], atol=1e-12)
    ids = np.arange(len(prev))
    out = {
        label: alerts(z[key], predictions, ids, t)
        for label, t in [("raw", 0.0), ("cold", -0.3), ("hot", 0.3)]
    }
    out["full_initial_cycle"] = np.isfinite(prev).all(-1).sum()
    out["riffle_65F"] = event(
        z[key],
        p[key],
        lambda a: a > (65 - 32) * 5 / 9 + 1e-10,
        z[key]["dates"] <= stamp(f"{y}-10-01"),
    )
    for k in ("FTA25", "FOW25", "GRL25"):
        out[k] = {
            tag: event(
                z[k],
                p[k],
                lambda a, low=low, high=high: (a < low - 1e-10) | (a > high + 1e-10),
                True,
            )
            for tag, low, high in (("inner", 11.9, 21.9), ("outer", 9.0, 24.0))
        }
    return out


def shifts(y, archive):
    times, temp, flags, _ = hourly(y, archive)
    centre = stamp(f"{y}-09-01") + DAY
    start = np.searchsorted(times, centre)
    out = {}
    for k in ("ORF25", "FRA25", "FTA25"):
        contrasts = []
        for lag in range(-10, 11):
            j = start + lag
            win = temp[k][j - 3 : j + 3]
            missing = (~np.isfinite(win)).sum()
            flagged = flags[k][j - 3 : j + 3].sum()
            date = datetime.fromtimestamp(int(times[j] - DAY), UTC).date().isoformat()
            contrasts.append(
                {
                    "date": date,
                    "offset_days": lag,
                    "missing": missing,
                    "flags": flagged,
                    "difference": win[3:].mean() - win[:3].mean()
                    if not missing and not flagged
                    else None,
                }
            )
        good = [x for x in contrasts if x["difference"] is not None]
        out[k] = {
            "support": len(good),
            "centre": contrasts[10],
            "minimum": min(good, key=lambda b: b["difference"], default=None),
            "all": contrasts,
        }
    return out
