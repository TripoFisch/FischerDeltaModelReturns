"""Score only predictions already sealed without the target's observations."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from grid import DAY, HOUR, check, clock, db, digest, save
from network import KINDS, measurements
from origins import HIST_END, METHODS, START, STOP


THRESHOLD = {"temperature": .25, "salinity": .5}
BREAK = clock("2026-12-25T00:00Z")


def frozen(dest):
    path = dest/"series.jsonl.gz"
    receipt = json.loads((dest/"receipt.json").read_bytes())
    check(receipt["digest"] == digest(path), "forecast seal")
    data = {}
    with gzip.open(path) as stream:
        for line in stream:
            item = json.loads(line)
            key = item["kind"], item["site"], item["start"]
            check(key not in data and item["site"] not in item["donors"], "duplicate or self")
            data[key] = item
    return data, receipt


def observations(conn, sensor, kind):
    shift = 17*60 if sensor["id"] == "exploratorium-seabird" else 0
    v = measurements(conn, sensor, kind, START+shift, HIST_END+shift+HOUR, HOUR)
    return v, shift


def event(samples, threshold, window=24):
    """Score rises and falls separately. A constant prediction has no event."""
    records = []
    for origin, band, times, y, x in samples:
        ok = np.isfinite(y[3:]) & np.isfinite(y[:-3])
        if ok.sum() < (18 if window == 24 else 7):
            continue
        t = times[3:][ok]
        change = (y[3:]-y[:-3])[ok]
        projected = (x[3:]-x[:-3])[ok]
        for sign in (1, -1):
            true = sign*change
            est = sign*projected
            ix = int(np.argmax(true))
            timing = np.argmax(est, axis=0)
            actual = true[ix] >= threshold
            candidate = est.max(axis=0) >= threshold
            penalty = np.where(candidate, np.abs(t[timing]-t[ix])/HOUR, float(window))
            records.append(dict(day=origin+(band-1)*DAY, sign=sign, actual=actual,
                                issued=candidate, penalty=penalty))
    return records


def tracks(predictions, observations, shift, methods=METHODS):
    rows = []
    for start, pred in sorted(predictions.items()):
        x = np.array(pred["pred"])
        if shift:
            x = x[:-1]+(x[1:]-x[:-1])*(shift/HOUR)
        check(np.isfinite(x).all() and x.shape[1] == len(methods), "prediction shape")
        lead = np.arange(1, len(x)+1)*HOUR+shift
        time = start+lead
        check(time[-1] <= HIST_END and time[0] > start, "target clocks")
        y = observations[(time-START)//HOUR]
        for band in (1, 2):
            use = ((band-1)*DAY < lead) & (lead <= band*DAY)
            if np.any(use):
                rows.append((start, band, time[use], y[use], x[use]))
    return rows


def events(rows, pooled=False):
    if not pooled:
        unique = {}
        for record in rows:
            unique.setdefault((record["day"], record["sign"]), record)
        rows = list(unique.values())
    result = dict(total=len(rows), quiet=0, events=0)
    if not rows:
        return result
    active = np.array([r["actual"] for r in rows])
    flagged = np.array([r["issued"] for r in rows])
    delay = np.array([r["penalty"] for r in rows])
    result["quiet"] = int((~active).sum())
    result["events"] = int(active.sum())
    result["false"] = flagged[~active].sum(axis=0).tolist()
    result["misses"] = (~flagged[active]).sum(axis=0).tolist()
    result["within3"] = (delay[active] <= 3).sum(axis=0).tolist()
    if active.any():
        result["hours"] = delay[active].mean(axis=0).round(6).tolist()
    return result


def interval(series, lag, pooled=False, lo=0, hi=HIST_END+1):
    time, errors = [], []
    for _, _, t, y, p in series:
        use = (lo <= t[lag:]) & (t[lag:] < hi)
        dif = p-y[:, None]
        if lag:
            dif = dif[lag:]-dif[:-lag]
        ok = use & np.isfinite(dif).all(axis=1)
        time.extend(t[lag:][ok])
        errors.extend(dif[ok])
    if not time:
        return dict(n=0, distinct=0)
    _, keep = np.unique(time, return_index=True)
    result = dict(n=len(time) if pooled else len(keep), distinct=len(keep))
    if len(keep) >= 24:
        samples = np.array(errors)
        data = samples if pooled else samples[keep]
        result.update(rmse=np.sqrt((data**2).mean(axis=0)).round(6).tolist(),
                      bias=data.mean(axis=0).round(6).tolist())
    return result


def site_score(sample, kind):
    result = {}
    records = event(sample, THRESHOLD[kind])
    for key, band, lo, hi in (("unique", 0, 0, HIST_END+1), ("pooled", 0, 0, HIST_END+1),
                              ("day1", 1, 0, HIST_END+1), ("day2", 2, 0, HIST_END+1),
                              ("early", 0, 0, BREAK), ("late", 0, BREAK, HIST_END+1)):
        cart = [r for r in sample if not band or r[1] == band]
        subset = [r for r in (event(cart, THRESHOLD[kind]) if band else records)
                  if lo <= r["day"] < hi]
        result[key] = dict(value=interval(cart, 0, key == "pooled", lo, hi),
                           change=interval(cart, 3, key == "pooled", lo, hi),
                           event=events(subset, key == "pooled"))
    result["rise"] = events([r for r in records if r["sign"] == 1])
    result["fall"] = events([r for r in records if r["sign"] == -1])
    return result


def region(stations, label, methods=METHODS):
    result = {}
    for item in ("value", "change"):
        keys = [r[label][item] for r in stations if "rmse" in r[label][item]]
        if not keys:
            continue
        scores = np.stack([s["rmse"] for s in keys])
        result[item] = dict(sites=len(keys), n=sum(s["n"] for s in keys),
                            rmse=np.sqrt((scores**2).mean(axis=0)).round(6).tolist())
        for baseline in ("graph", "graph_residual", "source"):
            target = scores[:, methods.index(baseline), None]
            result[item][baseline] = dict(wins=(scores < target).sum(axis=0).tolist(),
                                          losses5=(scores > 1.05*target).sum(axis=0).tolist())
    counts = [r[label]["event"] for r in stations if r[label]["event"]["total"]]
    if counts:
        data = result["event"] = {k:sum(r[k] for r in counts) for k in ("total", "events", "quiet")}
        if data["events"]:
            data["hours"] = (sum(np.asarray(r["hours"])*r["events"] for r in counts if r["events"])
                             / data["events"]).round(6).tolist()
        for key in ("misses", "within3", "false"):
            data[key] = sum(np.asarray(r[key]) for r in counts).tolist()
    return result


def verify(base, dest):
    data, receipt = frozen(dest)
    result = dict(sha256=receipt["digest"], methods=METHODS)
    conn = db(base/"mesh-history/store/fdmr.sqlite")
    try:
        for kind in KINDS:
            group = result[kind] = dict(sites={}, flags=Counter())
            rows = [r for (v, _, _), r in data.items() if v == kind]
            for key in ("phase_fallback", "storage_fallback"):
                group["flags"][key] = sum(r[key] for r in rows)
            group["clipped"] = np.sum([r["clipped"] for r in rows], axis=0).tolist()
            group["node_hours"] = sum(len(r["pred"]) for r in rows)
            held = []
            for sensor in receipt["stations"]:
                site, point = sensor["id"], sensor["index"]
                offered = {s:data[kind, point, s] for s in range(START, STOP+1, DAY)
                           if (kind, point, s) in data}
                samples = tracks(offered, *observations(conn, sensor, kind))
                stats = group["sites"][site] = site_score(samples, kind)
                if sensor["check"]:
                    held.append(stats)
            totals = list(group["sites"].values())
            for key in ("unique", "pooled", "day1", "day2", "early", "late"):
                group[key] = region(totals, key)
            group["checks"] = region(held, "unique")
    finally:
        conn.close()
    return result


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    report = verify(root, private)
    save(private/"timing.json", report)
    for variable in KINDS:
        print(variable, report[variable]["unique"]["value"]["rmse"])
