"""As-of source measurements, without velocity targets, transport or a forward water-level field."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from contrast import CLOCK, END, PAIRS, P, START, build, load_series, stamp
from horizon import (FUTURE, PAST, SPEEDS, arrivals, design, error, fit,
                     frozen, eligible)
from pressure import read


METHODS = ("last", "week", "lunar", "harmonics", "recent", "recentered")


def receipts(db, station, name):
    rows = db.execute(
        "SELECT t,fetched_at FROM obs JOIN series ON series.id=obs.series_id "
        "WHERE source='usgs' AND site=? AND parameter=? AND t BETWEEN ? AND ? ORDER BY t",
        (station, name, START, END))
    data = np.full(len(CLOCK), np.inf)
    sha = hashlib.sha256()
    for t, receipt in rows:
        i = np.searchsorted(CLOCK, t)
        assert CLOCK[i] == t
        data[i] = receipt
        sha.update(json.dumps([t, receipt]).encode())
    return data, sha.hexdigest()


def rule(values, ids, issue):
    """Do not extrapolate a linear stock trend out to 14 days."""
    primary, _ = fit(values, ids, issue)
    newest = ids[ids >= issue-100]
    ordinary = primary[:, 1:]
    output = np.empty((FUTURE, len(METHODS), 2))
    output[:, :4] = ordinary
    if len(newest) < 70:
        output[:, 4] = ordinary[:, 1]
        output[:, 5] = ordinary[:, 3]
        return output, True

    # Retain the four-frequency amplitudes and phases and change only the intercept.
    def predictors(times):
        return design((times-issue)*.25, SPEEDS["harmonics"])
    coefs = np.linalg.lstsq(predictors(ids), values[ids], rcond=None)[0]
    remaining = values[newest] - predictors(newest) @ coefs
    output[:, 4] = values[newest].mean(axis=0)
    output[:, 5] = ordinary[:, 3] + remaining.mean(axis=0)
    return output, False


def unique(grid):
    # Rows in ascending issue order. The first row containing each target
    # gives the longest eligible forecast available at that time.
    _, index = np.unique(grid, return_index=True)
    return np.unravel_index(index, grid.shape)


def report_errors(delta, times):
    first = unique(times)
    assert np.array_equal(times[first], np.unique(times))
    return dict(unique=error(delta[first]), first_issue=error(delta[0]),
                days=[error(delta[:, k*96:(k+1)*96]) for k in range(14)])


def measurements(db, station, suffix):
    records = []
    tracking = []
    source = {}
    for quantity, unit in (("specific_conductance", "uS/cm"), ("water_temperature", "degC")):
        field = quantity+suffix
        values, meta = load_series(db, station, field, unit)
        received, receipt_hash = receipts(db, station, field)
        records.append(values)
        tracking.append(received)
        source[field] = dict(meta, arrival_sha256=receipt_hash)
    values = np.column_stack(records)
    arrival = np.maximum.reduce(tracking)
    result = dict(source=source, issues=[])
    times = []
    estimates = []
    for issue in range(PAST, len(values)-FUTURE, 48):
        ids = eligible(values, arrival, issue)
        row = dict(time=stamp(CLOCK[issue]), n=len(ids))
        result["issues"].append(row)
        if len(ids) < .7*PAST:
            row.update(rejection="coverage")
            continue
        if issue-ids[-1] > 24:
            row.update(rejection="stale")
            continue
        assert ids.min() >= issue-PAST and ids.max() < issue
        assert arrival[ids].max() <= CLOCK[issue]
        row.update(latest_observation=stamp(CLOCK[ids[-1]]),
                   latest_receipt=stamp(arrival[ids].max()))
        projected, fallback = rule(values, ids, issue)
        sentinel = np.full_like(values, -1.e6)
        sentinel[ids] = values[ids]
        assert np.array_equal(rule(sentinel, ids, issue)[0], projected)
        row.update(fallback=fallback)
        times.append(np.arange(issue+1, issue+FUTURE+1))
        estimates.append(projected)
    result.update(qualified=len(times))
    if not times:
        return result
    grid = np.stack(times)
    forecast = np.stack(estimates)
    assert np.isfinite(forecast).all()
    truth = values[grid]
    for i, field in enumerate(("conductance", "temperature")):
        scores = {}
        for j, method in enumerate(METHODS):
            prediction = forecast[:, :, j, i]
            diff = prediction - truth[:, :, i]
            scores[method] = report_errors(diff, grid)
            if i == 0:
                scores[method]["negative_predictions"] = int(np.sum(prediction < 0.))
        result[field] = scores
    return result


def unique_pressure(root, source, forcing):
    """Replication with the earlier two-hour verification clock and no repeated targets."""
    prior = read(P/"horizon.json")
    received = arrivals(root, source)
    paired = {}
    for site, (sea, land) in PAIRS.items():
        record = forcing[site]["instant"]
        arrivals_here = np.maximum(received[sea], received[land])
        times, series = [], []
        for issue in range(PAST, len(CLOCK)-FUTURE, 48):
            slopes, _ = frozen(record, arrivals_here, issue)
            if slopes is None:
                continue
            times.append(np.arange(issue+8, issue+FUTURE+1, 8))
            series.append(slopes[PAST+8::8, 1:-1])
        targets = np.stack(times)
        observed = record[targets]
        actual = np.where(np.isfinite(observed).all(2, keepdims=True), observed, np.nan)
        delta = source["pressure"][site]["distance_m"]*(np.stack(series) - actual[:, :, None])
        result = {}
        for i, label in enumerate(METHODS[:4]):
            assert error(delta[:, :, i]) == prior[site]["pressure"][label]["both"]["total"]
            result[label] = error(delta[:, :, i][unique(targets)])
        paired[site] = result
    return paired


def run(root):
    source, forcing = build(root)
    assert source == read(P/"contrast.json")
    gauges = {s: a["dual"] for s, a in source["gauges"].items()}
    gauges.update({"11162765": True, "381142122015801": False})
    result = {"pressure_unique": unique_pressure(root, source, forcing), "gauges": {}}
    db = sqlite3.connect((root/"store/fdmr.sqlite").resolve().as_uri()+"?mode=ro&immutable=1",
                         uri=True)
    try:
        for s, dual in gauges.items():
            for depth in (("_upper", "_lower") if dual else ("",)):
                row = measurements(db, s, depth)
                result["gauges"][s+depth] = row
                print(s+depth, row["qualified"], flush=True)
    finally:
        db.close()
    return result


if __name__ == "__main__":
    root, dest = map(Path, sys.argv[1:3])
    report = run(root)
    with dest.open("x") as f:
        json.dump(report, f, allow_nan=False)
        f.write("\n")
