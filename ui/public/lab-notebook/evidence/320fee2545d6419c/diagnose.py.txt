"""Paired lead-day diagnostics. Whole days and simultaneous stations stay together."""
import json
from pathlib import Path
import sys

import numpy as np

from read_thermometers import ISSUE, END, STEP
from score import load_pairs, metric, summarize

DAY = 86400
NDAYS = (END-ISSUE + DAY-1) // DAY


def lead_days(matrix):
    return ((matrix[:, 0].astype(np.int64)-ISSUE-1) // DAY).astype(int)


def daily(rows, stations):
    result = []
    for d in range(NDAYS):
        subset = rows[lead_days(rows) == d]
        expected = stations * min(DAY, END-ISSUE-d*DAY) // STEP
        result.append(dict(day=d+1, expected=expected, **(metric(subset) if len(subset) else {"n": 0})))
    return result


def uncertainty(rows, length=3):
    # Resample complete sets of observed rows in contiguous moving blocks.
    # The first and last lead have fewer possible placements. This describes
    # sensitivity in this one weather trajectory, never a forecast population.
    d = lead_days(rows)
    m = rows[:, 2] - rows[:, 1]
    p = rows[:, 3] - rows[:, 1]
    sums = np.array([np.bincount(d, weights=a, minlength=NDAYS) for a in (m*m, p*p, np.ones(len(d)))])
    starts = np.random.default_rng(20261230).integers(0, NDAYS-length+1, (5000, (NDAYS+length-1)//length))
    indices = (starts[:, :, None] + np.arange(length)).reshape(5000, -1)[:, :NDAYS]
    mse, pse, n = sums[:, indices].sum(axis=-1)
    ok = n > 0
    advantage = np.sqrt(pse[ok]/n[ok]) - np.sqrt(mse[ok]/n[ok])
    return np.percentile(advantage, [2.5, 50, 97.5]).tolist()


def diagnostics(rows):
    d = lead_days(rows)
    e = rows[:, 2] - rows[:, 1]
    mean, count = np.bincount(d, weights=e), np.bincount(d)
    steady = mean[d]/count[d]
    within = e-steady
    dif = np.diff(rows[:, 1])
    # A pair of adjacent opposite jumps > 1 degree, each at a 15 minute step.
    # This screen is diagnostic only. Every scored point stays in the main result.
    adjacent = np.diff(rows[:, 0]) == STEP
    flags = (dif[1:]*dif[:-1] < 0) & (abs(dif[1:]) > 1) & (abs(dif[:-1]) > 1) & adjacent[1:] & adjacent[:-1]
    return dict(steady_sse_share=float(steady@steady/(e@e)) if e@e else None,
                within_day_rmse=float(np.sqrt(np.mean(within**2))),
                opposite_jumps=int(flags.sum()),
                sensitivity=uncertainty(rows), days=daily(rows, 1))


def report(sha, tables):
    results = summarize(sha, tables)
    for site, g in tables.items():
        results['stations'][site].update(diagnostics(g["pairs"]))
    a = np.concatenate([g['pairs'] for g in tables.values()])
    results.update(days=daily(a, len(tables)), sensitivity=uncertainty(a),
                   wins=int(sum(g['rmse'] < g['held'] for g in results['stations'].values())))
    return results


if __name__ == "__main__":
    npz, ids, obs = map(Path, sys.argv[1:4])
    sha, tables = load_pairs(npz, ids, obs, candidate="--candidate" in sys.argv[4:])
    print(json.dumps(report(sha, tables), indent=2, allow_nan=False))
