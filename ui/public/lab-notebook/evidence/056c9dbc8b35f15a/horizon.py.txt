"""Forecast density differences using only earlier receipts. Current transport stays historical."""
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from contrast import CLOCK, END, START, STEP, PAIRS, P, build, stamp
from exchange_modes import momentum, sample
from pressure import ORIGINS, geometry, make_context, observations, read


PAST = 7*96
FUTURE = 14*96
NAMES = ("zero", "last", "week", "lunar", "harmonics", "verified")
SPEEDS = dict(lunar=(28.984104, 14.492052),
              harmonics=(28.984104, 30., 15.041069, 13.943036))


def arrivals(root, source):
    """Latest receipt among every channel needed at the two end gauges."""
    db = sqlite3.connect((root/"store/fdmr.sqlite").resolve().as_uri()+"?mode=ro&immutable=1",
                         uri=True)
    result = {}
    try:
        for site, station in source["gauges"].items():
            stamps = []
            for name in station["series"]:
                data = np.full(len(CLOCK), np.inf)
                rows = db.execute(
                    "SELECT t,fetched_at FROM series JOIN obs ON series.id=obs.series_id "
                    "WHERE source='usgs' AND site=? AND parameter=? AND t BETWEEN ? AND ?",
                    (site, name, START, END))
                for t, receipt in rows:
                    assert (t-START) % STEP == 0
                    data[(t-START)//STEP] = receipt
                stamps.append(data)
            result[site] = np.maximum.reduce(stamps)
    finally:
        db.close()
    return result


def design(x, speeds):
    arg = np.outer(x, np.deg2rad(speeds))
    return np.column_stack([np.ones(len(x)), np.sin(arg), np.cos(arg)])


def fit(values, ids, issue):
    """Read only the approved time indices. Verification never enters this routine."""
    at = (ids-issue)*.25
    target = np.arange(1, FUTURE+1)*.25
    slope = np.empty((FUTURE, len(NAMES)-1, 2))
    history = values[ids]
    slope[:, 0] = 0.
    slope[:, 1] = history[-1]
    slope[:, 2] = history.mean(axis=0)
    cond = {}
    for i, (method, speeds) in enumerate(SPEEDS.items(), 3):
        X = design(at, speeds)
        coef, _, rank, singular = np.linalg.lstsq(X, history, rcond=None)
        assert rank == X.shape[1]
        slope[:, i] = design(target, speeds) @ coef
        cond[method] = float(singular[0]/singular[-1])
    return slope, cond


def eligible(series, fetched, issue):
    times = np.arange(issue-PAST, issue)
    ok = np.isfinite(series[times]).all(axis=1) & (fetched[times] <= CLOCK[issue])
    return times[ok]


def frozen(series, receipt, issue):
    ids = eligible(series, receipt, issue)
    support = dict(issue=stamp(CLOCK[issue]), used=len(ids))
    if len(ids):
        support.update(latest_reading=stamp(CLOCK[ids[-1]]),
                       latest_receipt=stamp(receipt[ids].max()))
    if len(ids) < .7*PAST:
        return None, dict(support, rejection="coverage")
    if issue-ids[-1] > 24:
        return None, dict(support, rejection="stale")
    assert ids.min() >= issue-PAST and ids.max() < issue
    assert np.max(receipt[ids]) <= CLOCK[issue]
    future, cond = fit(series, ids, issue)
    changed = np.full_like(series, 1000.)
    changed[ids] = series[ids]
    assert np.array_equal(fit(changed, ids, issue)[0], future)
    # At issue the last gradient advances the last spin-up step for every method.
    slopes = np.zeros((PAST+1+FUTURE, len(NAMES), 2))
    slopes[ids-(issue-PAST)] = series[ids, None]
    slopes[PAST] = series[ids[-1]]
    slopes[PAST+1:, :-1] = future
    check = series[issue+1:issue+FUTURE+1]
    slopes[PAST+1:, -1] = np.where(np.isfinite(check).all(1, keepdims=True), check, 0.)
    return slopes, dict(support, conditioning=cond)


class Supplied:
    """Inject the precomputed pressure series without transverse feedback."""
    def __init__(self, slope):
        self.slopes = slope

    def forces(self, clock, prior, area, h, mixing, pressure, lateral, lengths, dt):
        return pressure, mixing


def reconstruct(ctx, at, field):
    args, tag, _ = geometry(ctx, 1)
    U, w, z, tide, span, axis, latitude = args
    window = slice((at-PAST)//8, (at+FUTURE)//8+1)
    output, residual, speed = momentum(
        U[window], w, z, tide[window], span, axis, latitude, NAMES, {},
        extension=Supplied(field))
    assert np.isfinite(output).all()
    # Each parent's states must still be identical at the nominal issue.
    by_parent = output[PAST//8].reshape((2, len(NAMES), -1))
    assert np.max(abs(by_parent-by_parent[:, :1])) < 1.e-10
    valid = np.arange(at+8, at+FUTURE+1, 8)//8
    values = output[PAST//8+1:, :, 2*tag:2*tag+2]
    y = ctx["y"][valid, ctx["primary"]:ctx["primary"]+1]
    h = ctx["sensor"][valid]
    predicted = np.column_stack([sample(pair, h, y) for pair in values.transpose(1, 0, 2)])
    return valid, predicted.reshape((14*12, 2, len(NAMES))), residual.max(), speed.max()


def error(data):
    """Root mean square over all finite samples on the common clock."""
    x = np.asarray(data)
    x = x[np.isfinite(x)]
    return dict(n=int(len(x)), rmse=(round(float(np.sqrt(np.mean(abs(x)**2))), 7)
                                   if len(x) >= 24 else None))


def by_lead(errors):
    return dict(total=error(errors), first_qualified=error(errors[0]),
                days=[error(errors[:, d*12:(d+1)*12]) for d in range(14)])


def evaluate(root, source, ctx, fetched):
    site = ctx["site"]
    sea, inland = PAIRS[site]
    receipt = np.maximum(fetched[sea], fetched[inland])
    series = ctx["physical"]["instant"]
    distance = source["pressure"][site]["distance_m"]
    issues = []
    states = []
    grid = []
    projections = []
    test = dict(issues=issues)
    for at in range(PAST, len(CLOCK)-FUTURE, 48):
        field, support = frozen(series, receipt, at)
        issues.append(support)
        if field is None:
            continue
        indices, velocities, q, speed = reconstruct(ctx, at, field)
        support.update(transport_residual=float(q), maximum_speed_ms=float(speed))
        grid.append(indices)
        projections.append(field[PAST+8::8, :-1])
        states.append(velocities)
    if not states:
        return test
    real = observations(root, ctx)[:, ctx["primary"]]
    at = np.stack(grid)
    observed = real[at]
    test.update(qualified=len(at), unique_valid_times=int(np.unique(at[np.isfinite(observed)]).size),
                first_issue=next(r["issue"] for r in issues if "rejection" not in r))
    forecasts = np.stack(states)
    assert np.isfinite(forecasts[np.isfinite(observed)]).all()
    # Suppress pressure observations missing one of the two layers.
    gradient = series[at*8]
    measured = np.where(np.isfinite(gradient).all(2, keepdims=True), gradient, np.nan)
    contrast = distance*(np.stack(projections)-measured[:, :, None])
    test["pressure"] = {k: dict(upper=by_lead(contrast[:, :, i, 0]),
                                lower=by_lead(contrast[:, :, i, 1]),
                                both=by_lead(contrast[:, :, i]))
                        for i, k in enumerate(NAMES[:-1])}
    test["current"] = {}
    for i, origin in enumerate(ORIGINS):
        scores = {k: by_lead(100.*(forecasts[:, :, i, j]-observed))
                  for j, k in enumerate(NAMES)}
        scores["mean"] = by_lead(100.*(ctx["current"][at, i]-observed))
        test["current"][origin] = scores
    return test


def run(root):
    report, forcing = build(root)
    assert report == read(P/"contrast.json")
    received = arrivals(root, report)
    results = {}
    for site, values in forcing.items():
        ctx = make_context(root, site, values)
        results[site] = evaluate(root, report, ctx, received)
        print(site, results[site].get("qualified", 0), flush=True)
    return results


if __name__ == "__main__":
    root, destination = map(Path, sys.argv[1:3])
    result = run(root)
    with destination.open("x") as handle:
        json.dump(result, handle, allow_nan=False)
        handle.write("\n")
