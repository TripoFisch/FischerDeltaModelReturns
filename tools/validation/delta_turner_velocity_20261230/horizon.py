"""Prospects at longer leads. No future measurements are used for prediction."""

import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from peer_heat import KEYS, PRIOR, SITES, connect, load, median_except, record, series

LEADS = (1, 3, 6, 12, 24)


def departure(y):
    assert len(y) == 100
    n = np.isfinite(y).sum(axis=0)
    return np.where(n >= 75, y[-1] - np.nansum(y, axis=0) / np.maximum(n, 1), np.nan)


def proposals(y, j):
    assert len(y) == 104 and j >= 2
    now = departure(y[-100:])
    old = departure(y[:-4])
    simple = median_except(now, j) - now[j]
    nearby = median_except(now[2:], j - 2) - now[j]
    delayed = median_except(old, j) - now[j]
    out = {}
    for h in LEADS:
        factor = -np.expm1(-2 * h / 12.4206)
        terms = {
            "hold": 0.0,
            "fixed": factor * simple,
            "five": factor * nearby,
            "delayed": factor * delayed,
        }
        if h < 24:
            terms["daily"] = y[-97 + h * 4, j] - y[-97, j]
        out[h] = terms
    return out


def score(rows, limit):
    r = {"n": len(rows)}
    if len(rows) < limit:
        return r
    scores = r["scores"] = {}
    for k in rows[0][1]:
        y = np.array([p[k] for _, p, _ in rows])
        residual = np.nan_to_num(y) - np.array([value for _, _, value in rows])
        scores[k] = {"available": int(np.isfinite(y).sum()), "rmse": float(np.sqrt(np.mean(residual**2)))}
    return r


def one(d, db):
    m = load(PRIOR / "cohorts.json")[d]
    t = m["issue"] + np.arange(1, int(m["hours"] * 4) + 1) * 900
    y = np.column_stack([series(db, s, t) for s in SITES])
    results = {str(h): {} for h in LEADS}
    for j in range(2, len(SITES)):
        table = {h: [] for h in LEADS}
        for i in range(195, len(t) - 4, 4):
            if not np.isfinite(y[i, j]):
                continue
            plans = proposals(y[i - 103 : i + 1], j)
            for h, p in plans.items():
                end = i + 4 * h
                if end < len(t) and np.isfinite(y[end, j]):
                    table[h].append(((i - 195) // 4, p, float(y[end, j] - y[i, j])))
        for h, rows in table.items():
            results[str(h)][SITES[j]] = {
                "hourly": score(rows, 48),
                "separate": score([r for r in rows if r[0] % h == 0], 8),
            }
    return {"issue": m["issue"], "leads": results}


if __name__ == "__main__":
    w, x, ref, out = map(Path, sys.argv[1:])
    with closing(connect(ref)) as db:
        rows = {d: one(d, db) for d in KEYS}
    record(rows, out / "horizons.json")
