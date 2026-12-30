"""Hourly common-heating controls. Only observed past temperatures enter forecasts."""

import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from river_heat import series
from timing import KEYS, PRIOR, connect, load, record

SITES = ("TRN", "RRI", "MAL", "RVB", "BDL", "HOL", "OH4")
FIXED = -np.expm1(-2 / 12.4206)


def median_except(x, j):
    b = np.delete(x, j)
    ok = np.isfinite(b)
    return float(np.median(b[ok])) if ok.sum() >= 3 else np.nan


def learned(x, y):
    if not np.isfinite(x[-1]):
        return np.nan
    ok = np.isfinite(x[:-1] + y)
    if ok.sum() < 16:
        return np.nan
    v = x[:-1][ok]
    return float(x[-1] * np.clip((v @ y[ok]) / max(1.0e-12, v @ v), 0.0, 1.0))


def forecast(y):
    """First 25 hours form the earliest anomaly, then 24 completed one-hour changes."""
    assert len(y) == 196
    hourly = np.arange(99, 196, 4)
    current = y[hourly]
    previous = current - y[hourly - 4]
    a = np.full_like(current, np.nan)
    for k, i in enumerate(hourly):
        block = y[i - 99 : i + 1]
        n = np.isfinite(block).sum(axis=0)
        a[k] = np.where(n >= 75, current[k] - np.nansum(block, axis=0) / np.maximum(1, n), np.nan)
    rows = []
    for j in range(y.shape[1]):
        grad = np.array([median_except(row, j) for row in a]) - a[:, j]
        spread = np.array([median_except(row, j) for row in previous])
        delta = np.diff(current[:, j])
        rows.append(
            {
                "hold": 0.0,
                "daily": delta[0],
                "trend": delta[-1],
                "regional": spread[-1],
                "fixed": FIXED * grad[-1],
                "peer": learned(grad, delta),
                "local": learned(-a[:, j], delta),
                "prior_peer": learned(spread, delta),
            }
        )
    return rows


def one(d, t, db):
    y = np.column_stack([series(db, s, t) for s in SITES])
    store = {s: [] for s in SITES}
    for i in range(195, len(t) - 4, 4):
        assert t[i] % 3600 == 0
        proposals = forecast(y[i - 195 : i + 1])
        for j, r in enumerate(proposals):
            target = y[i + 4, j] - y[i, j]
            if np.isfinite(target):
                store[SITES[j]].append((r, float(target)))
    result = {}
    for s, rows in store.items():
        row = result[s] = {"n": len(rows)}
        if len(rows) < 48:
            continue
        scores = row["scores"] = {}
        for k in rows[0][0]:
            a = np.array([p[k] for p, _ in rows])
            residual = np.nan_to_num(a) - np.array([v for _, v in rows])
            scores[k] = {
                "rmse": float(np.sqrt(np.mean(residual**2))),
                "available": int(np.isfinite(a).sum()),
            }
    return result


def main(w, x, ref, out):
    old = load(PRIOR / "cohorts.json")
    rows = {}
    with closing(connect(ref)) as db:
        for d in KEYS:
            r = old[d]
            t = r["issue"] + np.arange(1, int(4 * r["hours"]) + 1) * 900
            rows[d] = {"issue": r["issue"], "hours": r["hours"], "stations": one(d, t, db)}
            valid = [v for s, v in rows[d]["stations"].items() if s not in SITES[:2] and "scores" in v]
            print(
                d,
                len(valid),
                [
                    round(float(np.mean([r["scores"][k]["rmse"] for r in valid])), 4)
                    for k in valid[0]["scores"]
                ],
            )
    record(rows, out / "peers.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
