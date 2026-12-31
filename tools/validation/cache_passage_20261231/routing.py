"""Hydrograph transfer with measured upstream inputs throughout. Not a forecast."""
from collections import defaultdict, Counter
from contextlib import closing
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sqlite3
import sys

import numpy as np

END = 1798675200 - 7*86400
START = END - 393*86400
N = (END - START) // 3600
METHODS = ("hold", "fixed", "store", "cascade")


def hourly(db, site):
    groups = defaultdict(list)
    for t, v, flag in db.execute(
            "SELECT t,value,qualifier FROM obs JOIN series ON series.id=series_id WHERE site=? AND "
            "source='usgs' AND parameter='discharge' AND unit='m3/s' AND t>=? AND t<? ORDER BY t",
            (site, START, END)):
        if v is not None and math.isfinite(v) and flag in ("Provisional","Approved"):
            groups[(t-START)//3600].append(v)
    a = np.full(N, np.nan)
    for h, values in groups.items():
        if len(values) >= 2:
            a[h] = np.median(values)
    return a


def route(x, steps):
    """Retain the previous outflow state to check the exact discrete mass balance."""
    if not steps:
        return x.copy(), 0.
    a = math.exp(-steps/4)
    store = np.zeros(steps)
    out = []
    for value in x:
        for k in range(steps):
            store[k] = a*store[k] + (1-a)*value
            value = store[k]
        out.append(value)
    # For y[t]=a*y[t-1]+(1-a)*x[t], x-y=a/(1-a)*(y-y_previous).
    balance = 3600*(math.fsum(x)-math.fsum(out)-store.sum()*a/(1-a))
    return np.array(out), float(balance)


def timing(values, base):
    peak = int(np.argmax(values))
    rise = float(values[peak])-base
    if rise <= 0.:
        return None, None
    up = int(np.flatnonzero(values >= base + rise/2)[0])
    return up if up else None, peak if 2 <= peak < len(values)-2 else None


def measure(pred, actual, base, balance):
    delta = pred - actual
    tr, tp = timing(actual, base)
    pr, pp = timing(pred, base)
    return dict(rmse=float(np.mean(delta**2)**.5), mae=float(np.mean(abs(delta))),
                volumeError=float(np.sum(delta)*3600), balance=balance, actualRise=tr, estimatedRise=pr,
                actualPeak=tp, estimatedPeak=pp)


def event(up, down, t):
    u = float(np.median(up[t-24:t]))
    b = float(np.median(down[t-24:t]))
    observed = down[t:t+72]
    item = dict(date=datetime.fromtimestamp(START+t*3600,timezone.utc).isoformat(),
                half=int(t>=N/2), methods={})
    for method in METHODS:
        lag = 13 if method == "fixed" else 9
        incoming = up[t-48:t+72-lag]-u
        if method == "hold":
            incoming = np.zeros_like(incoming)
        departure, balance = route(incoming, {"store":1, "cascade":2}.get(method,0))
        assert abs(balance)<1e-5
        predicted = b + departure[-72:]
        stats = measure(np.maximum(0.,predicted), observed, b, balance)
        stats["clipVolume"] = float(np.maximum(0.,-predicted).sum()*3600)
        item["methods"][method] = stats
    return item


def eligible(up, down, audit):
    last = -120
    for t in range(48,len(up)-71):
        history = up[t-24:t]
        if not np.isfinite(history).all():
            continue
        trigger = np.median(history)+20.
        if not (up[t]>=trigger and up[t-1]<trigger and sum(up[t:t+3]>=trigger)>=2):
            continue
        if t-last < 120:
            audit["nearby"] += 1
            continue
        if not all(np.isfinite(v[t-48:t+72]).all() for v in (up, down)):
            audit["incomplete"] += 1
            continue
        last = t
        audit["selected"] += 1
        yield t


def summary(rows, method):
    data = [r["methods"][method] for r in rows]
    if not data:
        return {"count":0}
    def error(key):
        pairs = [(r["actual"+key],r["estimated"+key]) for r in data]
        vals = [abs(a-b) for a,b in pairs if a is not None and b is not None]
        return dict(n=len(vals), mae=sum(vals)/len(vals) if vals else None)
    return dict(count=len(data), rmse=float(np.mean([r["rmse"]**2 for r in data])**.5),
                mae=float(np.mean([r["mae"] for r in data])),
                wins=sum(d["rmse"]<r["methods"]["fixed"]["rmse"] for r,d in zip(rows,data)),
                absVolume=float(np.mean([abs(d["volumeError"]) for d in data])),
                maxResidual=max(abs(d["balance"]) for d in data),
                clipVolume=sum(d["clipVolume"] for d in data), rise=error("Rise"), peak=error("Peak"))


def study(db):
    up, down = [hourly(db,site) for site in ("11451800","11452500")]
    rows, counts = [], Counter()
    for t in eligible(up, down, counts):
        rows.append(event(up, down,t))
    out = {}
    for key, part in [("all",rows), ("first",[r for r in rows if not r["half"]]),
                      ("second",[r for r in rows if r["half"]])]:
        out[key] = {method:summary(part,method) for method in METHODS}
    return dict(counts=counts, performance=out, events=rows)


if __name__ == "__main__":
    with closing(sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+"?mode=ro",uri=True)) as db:
        evidence = study(db)
    with Path(sys.argv[2]).open("x") as f:
        json.dump(evidence, f, indent=2, allow_nan=False)
        f.write("\n")
