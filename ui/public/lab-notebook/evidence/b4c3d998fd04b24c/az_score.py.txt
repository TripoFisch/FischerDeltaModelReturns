"""Paired station weights, source diagnostics and ecological screens."""

from datetime import UTC, datetime

import numpy as np
from cp_event import WINDOWS, evaluate
from ri_model import rmse

from az_model import PRIMARY, TRIALS

ZONES = {"All": slice(None), "Feather": slice(5, 8), "FTA": slice(5, 6)}
LEADS = {
    "daily": slice(None),
    "one": slice(0, 1),
    "seven": slice(6, 7),
    "two": slice(7, 14),
    "last": slice(-1, None),
}


def score(y, pred, dates, cases=None):
    use = np.isfinite(y) & np.isfinite(np.stack(list(pred.values()))).all(0)
    if cases is not None:
        use &= cases
    n = use.sum((0, 2))
    score = {}
    for name, h in pred.items():
        err = np.where(use, (h - y) ** 2, np.nan)
        cells = {}
        for k, s in LEADS.items():
            c = rmse(err[..., s])
            x = rmse(err[:, 5:8, s])
            cells[k] = {
                "All": c["error"],
                "stations": c["stations"],
                "Feather": x["error"],
                "FTA": x["stations"][0],
                "n": c["n"],
                "m": x["n"],
            }
        score[name] = cells
    return {"sites": n, "dates": np.unique(dates[use.any(1)]).size, "scores": score}


def exposure(y, pred, dates, shift):
    data = evaluate(dates, y + shift, pred)
    result = {}
    for k, (lo, hi) in WINDOWS.items():
        result[k] = {}
        values = y[:, 5:8] + shift
        reference = (values < lo) | (values > hi)
        ok = np.isfinite(values) & np.isfinite(
            np.stack(list(pred.values()))[:, :, 5:8]
        ).all(0)
        supported = ok.reshape(*ok.shape[:2], 2, 7).all(-1)

        def onset(v):
            return np.where(v.any(-1), v.argmax(-1) + 1, 8)

        seen = onset(reference.reshape(*ok.shape[:2], 2, 7))
        used = (seen != 8) & supported
        for name, row in data[k]["Feather"].items():
            v = pred[name][:, 5:8]
            proposed = onset(((v < lo) | (v > hi)).reshape(*ok.shape[:2], 2, 7))
            diff = abs(seen - proposed)[used]
            result[k][name] = {
                "any": row["any"],
                "hot": row["hot"],
                "cold": row["cold"],
                "early": row["early"],
                "late": row["late"],
                "weekly_positive": diff.size,
                "onset_mae": diff.mean() if diff.size else None,
            }
    return result


def transfer(daily, events):
    reference = daily["scores"]["pulse"]
    passes = {}
    for name, m in daily["scores"].items():
        if name in ("pulse", "last", "mean"):
            continue
        checks = []
        hot = {}
        for lead in ("daily", "last"):
            a = m[lead]
            b = reference[lead]
            checks.extend([a[z] < b[z] for z in ("FTA", "Feather")])
            checks.extend(
                [
                    a["All"] <= b["All"],
                    np.max(np.array(a["stations"]) - b["stations"]) <= 0.05,
                ]
            )
        for case, tables in events.items():
            hot[case] = all(
                z[name]["any"][measure] <= z["pulse"]["any"][measure]
                for z in tables.values()
                for measure in ("miss", "false")
            )
        passes[name] = {
            "daily": all(checks),
            "thermal": hot,
            "all": all(checks) and all(hot.values()),
        }
    return passes


def effects(f, pred, y):
    # Difference of squared errors equals cross term plus size penalty.
    months = np.array([datetime.fromtimestamp(int(t), UTC).month for t in f["issue"]])
    delta = f["air"][:, -7:].mean(1) - f["air"][:, 0]
    groups = {str(m): months == m for m in np.unique(months)}
    groups.update({"all": months > 0, "warming": delta > 0, "cooling": delta < 0})
    out = {}
    baseline = pred["pulse"][:, 5]
    e = baseline - y[:, 5]
    for k, mask in groups.items():
        out[k] = {}
        for name in TRIALS:
            x = pred[name][:, 5] - baseline
            use = mask[:, None] & np.isfinite(x + e)
            if not use.any():
                continue
            m = x[use]
            error = e[use]
            cross = 2 * np.mean(error * m)
            size = np.mean(m * m)
            total = np.mean((error + m) ** 2) - np.mean(error**2)
            np.testing.assert_allclose(total, cross + size, atol=1e-11, rtol=0)
            out[k][name] = {
                "n": len(m),
                "mean_delta": np.mean(m),
                "cross": cross,
                "size": size,
                "change": total,
            }
    return out


def sensitivity(truth, pred, dates, valid):
    methods = ("pulse", PRIMARY)
    slim = {k: pred[k] for k in methods}
    mask = np.isfinite(truth) & np.isfinite(np.stack(list(pred.values()))).all(0)
    clean = score(truth, slim, dates, mask & valid)
    target = np.unique(dates)
    indices = np.searchsorted(target, dates)
    out = {}
    for k, v in slim.items():
        squared = (truth - v) ** 2
        stations = []
        for j, h in enumerate(np.moveaxis(squared, 1, 0)):
            m = mask[:, j]
            count = np.bincount(indices[m])
            total = np.bincount(indices[m], weights=h[m])
            stations.append(np.mean(total[count > 0] / count[count > 0]))
        out[k] = {
            zone: np.sqrt(np.mean(np.array(stations)[sites]))
            for zone, sites in ZONES.items()
        }
    removed = []
    for i in range(0, len(dates), 14):
        subset = mask.copy()
        subset[i : i + 14] = False
        result = score(truth, slim, dates, subset)["scores"]
        removed.append(
            {
                "first": i,
                "last": min(i + 13, len(dates) - 1),
                "effect": {
                    lead: {
                        zone: result[PRIMARY][lead][zone] - result["pulse"][lead][zone]
                        for zone in ZONES
                    }
                    for lead in ("daily", "last")
                },
            }
        )
    return {"clean": clean, "equal_dates": out, "delete_blocks": removed}
