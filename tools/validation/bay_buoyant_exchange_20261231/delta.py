"""Untuned 14-day transfer of the Bay measurement forecast to every CDEC sensor."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from contrast import CLOCK, END, STEP, stamp
from gauges import METHODS, unique
from horizon import FUTURE, PAST, error, fit, SPEEDS, design


BEGIN = int(datetime(2025, 11, 26, tzinfo=timezone.utc).timestamp())
GRID = np.arange(BEGIN, END+STEP, STEP)
RECENT = CLOCK[np.arange(PAST, len(CLOCK)-FUTURE, 48)]
HISTORY = GRID[np.arange(PAST+8, len(GRID)-FUTURE, FUTURE)]


def read_channel(db, series):
    records = list(db.execute(
        "SELECT t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t BETWEEN ? AND ? "
        "ORDER BY t", (series, BEGIN, END)))
    info = dict(records=len(records), sha256=hashlib.sha256(
        json.dumps(records, allow_nan=False).encode()).hexdigest())
    times = np.array([r[0] for r in records if r[1] is not None], dtype=int)
    if len(times) < 24:
        return dict(info, reason="fewer than 24 readings"), None
    early = times[times < times[0]+PAST*STEP]
    if len(early) < 2:
        return dict(info, reason="no early cadence"), None
    cadence = int(Counter(np.diff(early)).most_common(1)[0][0])
    info.update(cadence=cadence, first=stamp(times[0]), last=stamp(times[-1]))
    if cadence not in (900, 3600):
        return dict(info, reason="unsupported cadence"), None
    if np.any((times-BEGIN) % cadence != 0):
        return dict(info, reason="off-grid readings"), None
    values = np.full((len(GRID), 2), np.nan)
    received = np.full(len(GRID), np.inf)
    for t, value, _, at in records:
        if value is None:
            continue
        i = (t-BEGIN)//STEP
        assert GRID[i] == t and not np.isfinite(received[i])
        values[i] = value
        received[i] = at
    return info, (values, received, cadence//STEP, times[0])


def candidate(values, issued, ids, step):
    # Reuse the original quarter-hour design. Samples lie on their native grid.
    raw, _ = fit(values, ids, issued)
    result = np.empty((FUTURE//step, len(METHODS)))
    result[:, :4] = raw[step-1::step, 1:, 0]
    recent = ids[ids >= issued-100]
    if len(recent) < .7*(100//step):
        result[:, 4:] = result[:, [1, 3]]
        return result, True

    def design_at(index):
        return design(.25*(index-issued), SPEEDS["harmonics"])
    coefs = np.linalg.lstsq(design_at(ids), values[ids], rcond=None)[0]
    residual = values[recent] - design_at(recent) @ coefs
    result[:, 4] = values[recent, 0].mean()
    result[:, 5] = result[:, 3] + residual[:, 0].mean()
    return result, False


def replay(data, historical, predictor=candidate, methods=METHODS):
    values, received, step, first = data
    clocks = HISTORY if historical else RECENT
    issued_ids = np.searchsorted(GRID, clocks)
    assert np.array_equal(GRID[issued_ids], clocks)
    skipped = Counter()
    used = []
    forecasts = []
    grids = []
    for issue in issued_ids:
        if GRID[issue]-first < STEP*PAST:
            skipped["before_full_window"] += 1
            continue
        ids = np.arange(issue-PAST, issue, step)
        ok = np.isfinite(values[ids, 0])
        if not historical:
            ok &= received[ids] <= GRID[issue]
        if ok.mean() < .7:
            skipped["insufficient_history"] += 1
            continue
        ids = ids[ok]
        if issue-ids[-1] > 24:
            skipped["stale"] += 1
            continue
        assert ids.min() >= issue-PAST and ids.max() < issue
        assert historical or received[ids].max() <= GRID[issue]
        predicted, fallback = predictor(values, issue, ids, step)
        assert np.isfinite(predicted).all()
        target = np.arange(issue+step, issue+FUTURE+1, step)
        good = np.isfinite(values[target, 0]).reshape(14, -1)
        if good.mean() < .7 or good.mean(1).min() < .5:
            skipped["verification"] += 1
            continue
        forecasts.append(predicted)
        grids.append(target)
        used.append(dict(issue=stamp(GRID[issue]), n=len(ids), recent_fallback=fallback,
                         latest_input=stamp(GRID[ids[-1]]),
                         latest_fetch=stamp(received[ids].max())))
    result = dict(used=used, skipped=dict(skipped))
    assert len(used)+sum(skipped.values()) == len(issued_ids)
    if not used:
        return result
    grid, forecast = np.stack(grids), np.stack(forecasts)
    once = unique(grid)
    if historical:
        assert np.unique(grid).size == grid.size
    truth = values[grid, 0]
    result["scores"] = {}
    for j, name in enumerate(methods):
        value = forecast[:, :, j]
        diff = value-truth
        result["scores"][name] = dict(unique=error(diff[once]), first=error(diff[0]),
                                      day14=error(diff[:, -96//step:]),
                                      negative=int(np.sum(value < 0.)))
    return result


def run(root, predictor=candidate, methods=METHODS):
    out = dict(asof_issues=[stamp(t) for t in RECENT],
               historical_issues=[stamp(t) for t in HISTORY], stations={})
    db = sqlite3.connect((root/"store/fdmr.sqlite").resolve().as_uri()+"?mode=ro&immutable=1",
                         uri=True)
    try:
        series = db.execute("SELECT id,site,parameter,unit FROM series WHERE source='cdec' "
                            "AND parameter LIKE 'specific_conductance%' ORDER BY site,parameter")
        for code, site, param, unit in series:
            assert unit == "uS/cm"
            info, data = read_channel(db, code)
            key = site + ("_bottom" if param.endswith("_bottom") else "")
            out["stations"][key] = info
            if data is not None:
                for label in ("asof", "season"):
                    info[label] = replay(data, label == "season", predictor, methods)
    finally:
        db.close()
    return out


if __name__ == "__main__":
    root, dest = map(Path, sys.argv[1:3])
    output = run(root)
    with dest.open("x") as f:
        json.dump(output, f, allow_nan=False)
        f.write("\n")
