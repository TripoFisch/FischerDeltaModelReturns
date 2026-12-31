"""Bound the mixing proxy and compare deterministic prior-only prediction choices."""
from collections import Counter
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np
from scipy.special import expit, logit

import delta
import gauges
from contrast import CLOCK, P, load_series, stamp
from horizon import FUTURE, PAST, SPEEDS, design, eligible
from pressure import read


LIMIT = 53087.
NAMES = ("last", "control", "ratio", "recent_ratio", "exact_ratio", "weighted", "blocked")
CHOICES = (0, 1, 3, 5)


def issue_rules(values, cutoff, ids, target, step):
    """Seven-day or shorter blocked test. The target argument contains clocks only."""
    inputs = values[ids, 0]
    use = ids >= cutoff-100
    fallback = use.sum() < .7*(100//step)
    x = design((ids-cutoff)*.25, SPEEDS["harmonics"])
    y = design((target-cutoff)*.25, SPEEDS["harmonics"])

    def project(history):
        beta = np.linalg.lstsq(x, history, rcond=None)[0]
        predictions = y @ beta
        residual = history - x @ beta
        shift = 0. if fallback else residual[use].mean()
        return predictions, residual, predictions+shift

    out = np.full((len(target), 6), inputs[-1])
    amplitude = project(inputs)[2]
    out[:, 1] = np.clip(amplitude, 0., LIMIT)
    control = int((amplitude != out[:, 1]).sum())
    endpoints = bool(np.any((inputs <= 0.) | (inputs >= LIMIT)))
    if not endpoints:
        proxy = logit(inputs/LIMIT)
        basic, residual, recent = project(proxy)
        out[:, 2] = LIMIT * expit(basic)
        out[:, 3] = LIMIT * expit(recent)
        out[:, 4] = LIMIT * expit(basic+residual[-1])
        r2 = np.clip(1.-np.var(residual)/np.var(proxy), 0., 1.) if np.ptp(proxy) else 0.
        out[:, 5] = r2*out[:, 3] + (1.-r2)*out[:, 0]
    return out, fallback, control, endpoints


def selection(values, cutoff, ids, step):
    assert ids.max() < cutoff
    test = np.arange(cutoff+step, cutoff+FUTURE+1, step)
    data, fallback, control, withheld = issue_rules(values, cutoff, ids, test, step)
    score = np.zeros(len(CHOICES))
    used = 0
    for day in (4, 5, 6):
        pivot = cutoff-PAST+day*96
        before = ids[ids < pivot]
        future = ids[(ids >= pivot) & (ids < pivot+96)]
        if len(before) < .7*day*96/step or len(future) < .7*96/step:
            continue
        if pivot-before[-1] > 24:
            continue
        forward = issue_rules(values, pivot, before, future, step)[0]
        score += ((forward[:, CHOICES]-values[future, 0, None])**2).sum(0)
        used += 1
    selected = CHOICES[np.argmin(score)] if used >= 2 else 5
    return (np.column_stack([data, data[:, selected]]), fallback, control, withheld,
            NAMES[selected], used)


def predictor(audit):
    def forecast(values, cutoff, ids, step):
        result = selection(values, cutoff, ids, step)
        field, fallback, count, endpoints, choice, blocks = result
        sentinel = np.full_like(values, -1.e5)
        sentinel[ids] = values[ids]
        check = selection(sentinel, cutoff, ids, step)
        assert np.array_equal(check[0], field) and result[1:] == check[1:]
        assert np.isfinite(field).all()
        if not endpoints:
            assert np.all((field >= 0.) & (field <= LIMIT))
        audit[cutoff] = dict(control=count, endpoints=endpoints,
                             selected=choice, blocks=blocks)
        return field, fallback
    return forecast


def summarize(audit, n):
    """Include accepted forecasts only, excluding insufficient verification cases."""
    assert n == len(audit)
    return dict(truncations=sum(r["control"] for r in audit),
                withheld=sum(r["endpoints"] for r in audit),
                blocked_fallback=sum(r["blocks"] < 2 for r in audit),
                choices=dict(Counter(r["selected"] for r in audit)))


def cdec(root):
    previous = read(P/"delta.json")
    cases = {}
    db = sqlite3.connect((root/"store/fdmr.sqlite").resolve().as_uri()+"?mode=ro&immutable=1",
                         uri=True)
    try:
        series = db.execute("SELECT id,site,parameter FROM series WHERE source='cdec' "
                            "AND parameter LIKE 'specific_conductance%' ORDER BY site,parameter")
        for code, site, param in series:
            key = site+("_bottom" if param.endswith("_bottom") else "")
            info, data = delta.read_channel(db, code)
            earlier = previous["stations"][key]
            assert info["sha256"] == earlier["sha256"]
            if data is None:
                continue
            for label in ("asof", "season"):
                audit = {}
                updated = delta.replay(data, label == "season", predictor(audit), NAMES)
                assert updated["used"] == earlier[label]["used"]
                if "scores" not in updated:
                    continue
                assert updated["scores"]["last"] == earlier[label]["scores"]["last"]
                allowed = {r["issue"] for r in updated["used"]}
                good = [v for k, v in audit.items() if stamp(delta.GRID[k]) in allowed]
                cases.setdefault(key, {})[label] = dict(audit=summarize(good, len(allowed)),
                                                       scores=updated["scores"])
    finally:
        db.close()
    return cases


def transfer(root):
    previous = read(P/"gauges.json")["gauges"]
    cases = {}
    db = sqlite3.connect((root/"store/fdmr.sqlite").resolve().as_uri()+"?mode=ro&immutable=1",
                         uri=True)
    try:
        for sensor, older in previous.items():
            site = sensor.split("_")[0]
            data = []
            receipts = []
            for field, unit in (("specific_conductance", "uS/cm"), ("water_temperature", "degC")):
                key = field+sensor[len(site):]
                values, source = load_series(db, site, key, unit)
                receipt, checksum = gauges.receipts(db, site, key)
                assert checksum == older["source"][key]["arrival_sha256"]
                assert source["sha256"] == older["source"][key]["sha256"]
                data.append(values)
                receipts.append(receipt)
            values = np.column_stack(data)
            available = np.maximum.reduce(receipts)
            audit = {}
            forecast = predictor(audit)
            times = []
            forecasts = []
            for t in range(PAST, len(CLOCK)-FUTURE, 48):
                ids = eligible(values, available, t)
                if len(ids) >= .7*PAST and t-ids[-1] <= 24:
                    times.append(np.arange(t+1, t+FUTURE+1))
                    forecasts.append(forecast(values, t, ids, 1)[0])
            assert len(forecasts) == older["qualified"]
            errors = {}
            grid = np.stack(times)
            delta_c = np.stack(forecasts) - values[grid, 0, None]
            for i, name in enumerate(NAMES):
                report = gauges.report_errors(delta_c[:, :, i], grid)
                errors[name] = dict(unique=report["unique"], first=report["first_issue"],
                                    day14=report["days"][-1])
            assert errors["last"]["unique"] == older["conductance"]["last"]["unique"]
            cases[sensor] = dict(scores=errors, audit=summarize(list(audit.values()), len(grid)))
    finally:
        db.close()
    return cases


if __name__ == "__main__":
    root, dest = map(Path, sys.argv[1:3])
    assert "SEAWATER_SC: f64 = 53_087.0;" in Path("crates/fdmr-math/src/salinity.rs").read_text()
    data = dict(cdec=cdec(root), usgs=transfer(root))
    with dest.open("x") as f:
        json.dump(data, f, allow_nan=False)
        f.write("\n")
