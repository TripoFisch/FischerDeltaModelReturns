"""Clock and flow comparisons for paired Cache Creek discharge records.

All methods consume *measured* upstream inflow throughout. Downstream response
is unavailable to the candidate. Timing is evaluated only after simulation.
"""
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from acquire import SITES
import routing

RANGES = {"early": (2015, 2020), "late": (2020, 2025)}
CLOCKS = ("first", "common", "near", "peak")
STEP = 900


def start(year):
    return int(datetime(year, 10, 1, tzinfo=timezone.utc).timestamp())


def load_year(root, site, year, receipts):
    path = root/f"{site}-{year}.csv"
    row = receipts[(site, year)]
    if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError("Changed upstream file")
    n = (start(year+1)-start(year))//STEP
    series = np.full(n, np.nan)
    counts = Counter(slots=n)
    seen = set()
    with path.open(newline="") as f:
        for item in csv.DictReader(f):
            counts["lines"] += 1
            if (item["monitoring_location_id"] != "USGS-"+site or item["parameter_code"] != "00060"
                    or item["statistic_id"] != "00011" or item["unit_of_measure"] != "ft^3/s"):
                raise ValueError("Wrong site, quantity, statistic or units")
            stamp = datetime.fromisoformat(item["time"])
            if stamp.tzinfo is None:
                raise ValueError("Unstated time zone")
            elapsed = stamp.timestamp()-start(year)
            if elapsed < 0 or elapsed >= n*STEP or elapsed % STEP != 0:
                counts["offGrid"] += 1
                continue
            k = int(elapsed//STEP)
            if k in seen:
                counts["duplicate"] += 1
                series[k] = np.nan
                continue
            seen.add(k)
            status = item["approval_status"]
            if status not in ("Approved", "Provisional") or item["qualifier"].strip():
                counts["flagged"] += 1
                continue
            value = float(item["value"] or "nan")
            if not np.isfinite(value) or value < 0:
                counts["missing"] += 1
                continue
            counts[status] += 1
            series[k] = value * .028316846592
    assert counts["lines"] == row["n"]
    counts["usable"] = int(np.isfinite(series).sum())
    return series, dict(site=site, startYear=year, **counts)


def read(root, part):
    receipts = {(x["site"], x["startYear"]): x for x in json.loads((root/"requests.json").read_bytes())}
    audit, series, hourly = [], [], []
    for site in SITES:
        chunks = []
        for year in range(*RANGES[part]):
            x, counts = load_year(root, site, year, receipts)
            audit.append(counts)
            chunks.append(x)
        x = np.concatenate(chunks)
        series.append(x)
        block = x.reshape(-1, 4)
        ok = np.isfinite(block).sum(axis=1) >= 2
        y = np.full(len(block), np.nan)
        y[ok] = np.nanmedian(block[ok], axis=1)
        hourly.append(y)
    return series, hourly, audit


def crossing(y, level, last=False):
    """A clock cannot be inferred if a curve starts above the threshold."""
    if not last and y[0] >= level:
        return None
    times = np.flatnonzero((y[:-1] < level) & (y[1:] >= level))
    return int(times[-1 if last else 0])+1 if len(times) else None


def clocks(y, base, observed_half, m):
    k = int(np.argmax(y))
    if y[k] <= base:
        return {key: None for key in CLOCKS}
    half = (y[k]+base)/2
    ticks = dict(first=crossing(y, half), near=crossing(y[:k+1], half, True),
                 common=crossing(y, observed_half) if observed_half > base else None,
                 peak=k if 2*m <= k < len(y)-2*m else None)
    if m == 1:
        # Preserve the published order of floating-point operations at exact ties.
        ticks["first"] = routing.timing(y, base)[0]
    return {k: v/m if v is not None else None for k, v in ticks.items()}


def metrics(pred, actual, base, m, residual, clip, **extra):
    assert pred.shape == actual.shape == (72*m,)
    assert np.isfinite(pred).all() and np.min(pred) >= 0
    if abs(residual) >= .00001:
        raise ArithmeticError("Numerical volume balance failed")
    diff = pred-actual
    target = (float(np.max(actual))+base)/2
    a = clocks(actual, base, target, m)
    p = clocks(pred, base, target, m)
    if m == 1:
        assert (a["first"], a["peak"]) == routing.timing(actual, base)
        assert (p["first"], p["peak"]) == routing.timing(pred, base)
    return dict(rmse=float(np.sqrt(np.mean(diff**2))), mae=float(np.mean(abs(diff))),
                volumeError=float(np.sum(diff)*3600/m), balance=float(residual), clipVolume=clip,
                actual=a, estimated=p, **extra)


def controls(up, u, b, m):
    for method in routing.METHODS:
        lag = 13 if method == "fixed" else 9
        q = up[:-lag*m]-u
        if method == "hold":
            q = np.zeros_like(q)
        n = {"store": 1, "cascade": 2}.get(method, 0)
        if m == 1 or not n:
            departure, residual = routing.route(q, n)
        else:
            a = np.exp(-n/(4*m))
            store = np.zeros(n)
            departure = np.empty_like(q)
            for i, inflow in enumerate(q):
                for j in range(n):
                    store[j] = a*store[j] + (1-a)*inflow
                    inflow = store[j]
                departure[i] = inflow
            residual = 3600/m * (np.sum(q-departure)-store.sum()*a/(1-a))
        raw = b + departure[-72*m:]
        yield method, np.maximum(0., raw), residual, float(np.sum(np.maximum(0., -raw))*3600/m), {}


def event(date, up, down, m, candidates=None):
    """The downstream data after t=0 never enter a routing function."""
    u, b = (float(np.median(v[24*m:48*m])) for v in (up, down))
    obs = down[48*m:]
    controls_and_trials = list(controls(up, u, b, m))
    if candidates:
        controls_and_trials.extend(candidates(up, u, b, m))
    methods = {key: metrics(q, obs, b, m, r, clip, **extra)
               for key, q, r, clip, extra in controls_and_trials}
    in_clock = clocks(up[48*m:], u, u, m)
    out_clock = methods["fixed"]["actual"]
    lags = {k: out_clock[k]-in_clock[k] if in_clock[k] is not None and out_clock[k] is not None
            else None for k in ("first", "near", "peak")}
    return dict(date=date, lags=lags, methods=methods)


def timing(rows, name, key):
    err, ref = [], []
    support, baseline = 0, 0
    for r in rows:
        entry = r["methods"][name]
        a = entry["actual"][key]
        p = entry["estimated"][key]
        f = r["methods"]["fixed"]["estimated"][key]
        if a is None:
            continue
        support += int(p is not None)
        baseline += int(f is not None)
        if p is not None and f is not None:
            err.append(p-a)
            ref.append(f-a)
    mae = float(np.mean(np.abs(err))) if err else None
    fixed = float(np.mean(np.abs(ref))) if ref else None
    return dict(n=support, fixedN=baseline, paired=len(err), bias=float(np.mean(err)) if err else None,
                mae=mae, fixedMae=fixed, passes=bool(err and len(err) == baseline and mae <= fixed))


def summary(rows, name):
    x = [r["methods"][name] for r in rows]
    f = [r["methods"]["fixed"] for r in rows]
    mse = np.array([v["rmse"]**2 for v in x])
    dmse = mse - np.array([v["rmse"]**2 for v in f])
    clocks = {key: timing(rows, name, key) for key in CLOCKS}
    return dict(count=len(rows), rmse=float(np.sqrt(mse.mean())),
                mae=float(np.mean([v["mae"] for v in x])),
                absVolume=float(np.mean([abs(v["volumeError"]) for v in x])),
                maxResidual=max(abs(v["balance"]) for v in x), clipVolume=sum(v["clipVolume"] for v in x),
                wins=int((dmse < 0).sum()), losses=int((dmse > 0).sum()), ties=int((dmse == 0).sum()),
                rmseWinsAfterLeavingOneOut=int((dmse.sum()-dmse < 0).sum()),
                clocks=clocks)


def compare(rows):
    if not rows:
        return {}
    scores = {name: summary(rows, name) for name in rows[0]["methods"]}
    for s in scores.values():
        s["passes"] = (len(rows) >= 3 and s["wins"] > s["losses"]
                       and all(s[k] < scores["fixed"][k] for k in ("rmse", "mae", "absVolume"))
                       and all(x["passes"] for x in s["clocks"].values()))
    return scores


def study(root, part, candidates=None):
    series, hourly, audit = read(root, part)
    counts = Counter()
    result = dict(part=part, coverage=audit, selection=counts)
    starts = list(routing.eligible(*hourly, counts))
    for m, arrays in ((1, hourly), (4, series)):
        rows = []
        for t in starts:
            pair = [v[(t-48)*m:(t+72)*m] for v in arrays]
            if not all(np.isfinite(a).all() for a in pair):
                counts["missingNative"] += 1
                continue
            date = datetime.fromtimestamp(start(RANGES[part][0])+3600*t, timezone.utc).isoformat()
            rows.append(event(date, *pair, m, candidates))
        result["hourly" if m == 1 else "native"] = dict(events=rows, scores=compare(rows))
    return result


def write(out, data):
    with out.open("x") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    write(Path(sys.argv[2]), study(Path(sys.argv[1]), "early"))
