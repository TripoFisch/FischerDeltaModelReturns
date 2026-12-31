"""Build one prospective set without any post-cutoff data or current measurements."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import os
import sqlite3
import sys
import time

import numpy as np

from bounds import issue_rules
from contrast import PAIRS, distance, stamp
from fdmr_plugins.salinity import from_conductance
from fdmr_plugins.stratification import density
from gauges import METHODS, rule
from horizon import FUTURE, PAST, fit


P = Path(__file__).resolve().parent
BANDS = P.parent/"bay_buoyant_exchange_20261231"
ISSUE = int(datetime(2026, 12, 31, 6, tzinfo=timezone.utc).timestamp())
CUTOFF = ISSUE-3600
STEP = 900
TEST = ISSUE + STEP*np.arange(1, FUTURE+1)
SITES = {"11455780": True, "11455820": True, "375607122264701": True,
         "374938122251801": False, "374811122235001": False, "373015122071000": True,
         "11162765": True, "381142122015801": False}
ROUTES = {"martinez": PAIRS["s06010"], "southampton": PAIRS["s08010"],
          "southern": PAIRS["s09010"], "pier_richmond": ("374811122235001", "375607122264701")}
UNITS = (("specific_conductance", "uS/cm"), ("water_temperature", "degC"))
RULES = ("last", "week", "harmonics", "recentered", "recent")
PRESSURE = ("last", "week", "harmonics", "individual")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def store(path):
    return sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro&immutable=1", uri=True)


def sensor_names():
    for name, dual in SITES.items():
        for suffix in (("_upper", "_lower") if dual else ("",)):
            yield name, suffix


def query(db, site, suffix, begin, end, asof):
    count = (end-begin)//STEP+1
    values = np.full((count, 2), np.nan)
    receipt = np.zeros((count, 2), dtype=np.int64)
    metadata = {}
    for i, (quantity, unit) in enumerate(UNITS):
        series = db.execute(
            "SELECT id FROM series WHERE source='usgs' AND site=? AND parameter=? AND unit=?",
            (site, quantity+suffix, unit)).fetchone()
        check(series is not None, "sensor absent from store")
        h = sha256()
        excluded = 0
        for t, value, stamp0 in db.execute(
                "SELECT t,value,fetched_at FROM obs WHERE series_id=? AND t BETWEEN ? AND ? "
                "AND fetched_at <= ? ORDER BY t", (series[0], begin, end, asof)):
            j, phase = divmod(t-begin, STEP)
            if phase or stamp0 < t or value is None or not np.isfinite(value):
                excluded += 1
                continue
            check(begin <= t <= end and t <= stamp0 <= asof, "receipt outside cutoff")
            h.update(json.dumps([t, value, stamp0]).encode())
            values[j, i] = value
            receipt[j, i] = stamp0
        metadata[quantity] = dict(excluded=excluded, sha256=h.hexdigest())
    return values, receipt.max(axis=1), metadata


def covered(values, fetched):
    ids = np.flatnonzero(np.isfinite(values).all(axis=1))
    report = dict(n=len(ids))
    if len(ids):
        check(int(fetched[ids].max()) <= CUTOFF, "late receipt")
        report.update(latest=stamp(ISSUE+(ids[-1]-PAST)*STEP),
                      latest_receipt=stamp(int(fetched[ids].max())))
    if len(ids) < .7*PAST:
        report["omitted"] = "coverage"
    elif PAST-ids[-1] > 24:
        report["omitted"] = "age"
    return ids, report


def hydro(data):
    salinity = from_conductance(data[..., 0])
    return density(salinity, data[..., 1])


def two_levels(data, site):
    if SITES[site]:
        return np.stack([data[site+suffix] for suffix in ("_upper", "_lower")], axis=1)
    return np.repeat(data[site][:, None], 2, axis=1)


def route(data, sea, land):
    return hydro(two_levels(data, sea))-hydro(two_levels(data, land))


def build(source):
    records = {}
    arrivals = {}
    projected = {}
    fields = dict(t=TEST)
    sites, pressures = {}, {}
    db = store(source)
    try:
        for site, suffix in sensor_names():
            tag = site + suffix
            history, loaded, meta = query(db, site, suffix, ISSUE-STEP*PAST,
                                          ISSUE-STEP, CUTOFF)
            records[tag] = history
            arrivals[tag] = loaded
            ids, report = covered(history, loaded)
            sites[tag] = dict(report, inputs=meta)
            if "omitted" in report:
                continue
            result, fallback = rule(history, ids, PAST)
            bounded = issue_rules(history, PAST, ids, PAST+np.arange(1, FUTURE+1), 1)
            out = result[:, [METHODS.index(t) for t in RULES]]
            timeseries = np.column_stack([bounded[0][:, 5], result[:, METHODS.index("recentered"), 1]])
            check(np.isfinite(out).all() and np.isfinite(timeseries).all(), "invalid sensor prediction")
            sites[tag].update(recent_fallback=fallback, ratio_withheld=bounded[3],
                              negative=int((out[..., 0] < 0.).sum()))
            fields["g_"+tag] = out
            fields["weighted_"+tag] = timeseries[:, 0]
            projected[tag] = timeseries
    finally:
        db.close()
    geo = json.loads((BANDS/"contrast.json").read_bytes())["gauges"]
    for label, (sea, land) in ROUTES.items():
        difference = route(records, sea, land)
        latest = np.maximum(two_levels(arrivals, sea), two_levels(arrivals, land)).max(axis=1)
        ids, report = covered(difference, latest)
        pressures[label] = dict(report, sea=sea, inland=land, distance_m=distance(geo[sea], geo[land]))
        if "omitted" in report:
            continue
        direct, _ = fit(difference, ids, PAST)
        separate = route(projected, sea, land)
        values = np.concatenate([direct[:, [1, 2, 4]], separate[:, None]], axis=1)
        check(np.isfinite(values).all(), "invalid pressure forecast")
        fields["p_"+label] = values
    inputs = [P/"seal.py", P/"PLAN.md"]+[BANDS/(name+".py") for name in
              ("bounds", "contrast", "gauges", "horizon")]
    metadata = dict(start=stamp(ISSUE), cutoff=stamp(CUTOFF), first=stamp(TEST[0]),
                    end=stamp(TEST[-1]), step=STEP, sites=sites, gradients=pressures,
                    rules=RULES, pressure_rules=PRESSURE,
                    files={p.name:digest(p) for p in inputs})
    return metadata, fields


def seal(folder, key, meta, fields):
    """The private file is exclusive. Its digest travels in a separate receipt."""
    issue = folder/(key+".npz")
    receipt = folder/(key+".receipt.json")
    check(not issue.exists() and not receipt.exists(), "already sealed")
    check(CUTOFF <= time.time() < ISSUE, "outside preissue window")
    check(all(np.isfinite(v).all() for v in fields.values()), "nonfinite payload")
    os.umask(0o077)
    with issue.open("xb") as f:
        np.savez_compressed(f, **fields)
        f.flush()
        os.fsync(f.fileno())
    hashes = digest(issue)
    now = int(time.time())
    check(now < ISSUE, "late completion")
    output = dict(meta, sealed=stamp(now), filename=issue.name, sha256=hashes,
                  shape={k:list(v.shape) for k, v in fields.items()})
    with receipt.open("x") as f:
        json.dump(output, f, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    check(time.time() < ISSUE, "late receipt")
    print(key, hashes, stamp(now), digest(receipt))


if __name__ == "__main__":
    root, directory = map(Path, sys.argv[1:3])
    info, forecast = build(root/"store/fdmr.sqlite")
    print("eligible", len([k for k in forecast if k.startswith("g_")]),
          [k for k in forecast if k.startswith("p_")])
    seal(directory, "pressure-0600", info, forecast)
