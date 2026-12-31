"""Score earlier vectors without ever giving the builder a verification row."""
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from fdmr_plugins.salinity import from_conductance
from forecast import DAY, FIRST, HOUR, LAST, LEADS, METHODS, PIERS, SPLIT, STARTS
from grid import check, db, digest, iso, save
from network import measurements
from prior import CASES
from timing import event, events, interval


def readback(dest):
    vectors, previous = {}, {}
    a = json.loads((dest/"forecast.json").read_bytes())
    b = json.loads((dest/"prior.json").read_bytes())
    signal, archive = dest/"holdout.jsonl.gz", dest/"previous.jsonl.gz"
    check(digest(signal) == a["digest"] == b["front"] and digest(archive) == b["digest"], "seal")
    with gzip.open(signal) as f:
        for row in map(json.loads, f):
            key = row["site"], row["start"]
            check(key not in vectors and key[0] not in row["donors"], "self or duplicate")
            vectors[key] = row
    with gzip.open(archive) as f:
        for row in map(json.loads, f):
            key = row["site"], row["start"]
            check(key not in previous and row["t"][0] > b["starts"][iso(key[1])][key[0]]["published"],
                  "issue targets")
            previous[key] = row
    return a, b, vectors, previous


def time_grid(start, shift):
    lead = LEADS if shift == 0 else LEADS[:-1]+shift
    return start+lead


def interpolate(x, shift):
    data = np.array(x)
    return data if shift == 0 else data[:-1]+(data[1:]-data[:-1])*(shift/HOUR)


def lines(db_handle, station, vectors, local=False, shift=None, surface=False, methods=METHODS):
    if shift is None:
        shift = 17*60 if station["id"] == PIERS[0] else 0
    spec = {**station, "salinity":["specific_conductance"]} if surface else station
    obs = measurements(db_handle, spec, "salinity", FIRST+shift, LAST+49*HOUR+shift, HOUR)
    rows = []
    for start in STARTS:
        row = vectors.get((station["index"], start))
        if row is None:
            continue
        series = row["local"][station["id"]] if local else row["pred"]
        x = interpolate(series, shift)
        t = time_grid(start, shift)
        y = obs[(t-FIRST)//HOUR]
        check(len(t) == len(x) and x.shape[1] == len(methods) and t[-1] <= start+2*DAY,
              "prediction clock")
        for b in (1, 2):
            active = (start+(b-1)*DAY < t) & (t <= start+b*DAY)
            rows.append((start, b, t[active], y[active], x[active]))
    return rows


def per_site(rows, pooled=False, window=(FIRST, LAST+49*HOUR)):
    lo, hi = window
    records = [r for r in event(rows, .5) if lo <= r["day"] < hi]
    return dict(value=interval(rows, 0, pooled, lo, hi),
                change=interval(rows, 3, pooled, lo, hi),
                event=events(records, pooled))


def aggregate(group, methods=METHODS, references=("graph", "phase", "joined")):
    summary = {}
    for predicate in ("value", "change"):
        records = [v[predicate] for v in group.values() if "rmse" in v[predicate]]
        if not records:
            continue
        errors = np.array([v["rmse"] for v in records])
        item = summary[predicate] = dict(n=sum(v["n"] for v in records), sites=len(records),
                                         rmse=np.sqrt((errors**2).mean(0)).round(6).tolist())
        for k in references:
            step = errors[:, methods.index(k), None]
            item[k] = dict(wins=(errors < step).sum(0).tolist(),
                           losses=(errors > 1.05*step).sum(0).tolist())
    e = [s["event"] for s in group.values() if s["event"]["total"]]
    if e:
        out = summary["event"] = {k:sum(v[k] for v in e) for k in ("events", "total", "quiet")}
        for metric in ("within3", "misses", "false"):
            out[metric] = sum(np.array(v[metric]) for v in e).tolist()
        if out["events"]:
            out["hours"] = (sum(np.array(v["hours"])*v["events"] for v in e if v["events"])
                            / out["events"]).round(6).tolist()
    return summary


def paired(db_handle, items, vectors):
    output = {}
    for branch in ("shared", "triangle"):
        local = branch == "triangle"
        rows = [lines(db_handle, items[k], vectors, local, offset*60)
                for k, offset in zip(PIERS, (17, 15))]
        together = []
        for left, right in zip(*rows, strict=True):
            a, b, ts, y, x = left
            check((a, b) == right[:2] and np.array_equal(ts-120, right[2]), "bad pier match")
            together.append((a, b, ts, y-right[3], x-right[4]))
        output[branch] = dict(difference=per_site(together))
        for k in PIERS:
            output[branch][k] = per_site(lines(db_handle, items[k], vectors, local))
    return output


def issued(db_handle, items, prior, vectors):
    result = {}
    i = METHODS.index("slow")
    for name in CASES:
        rows, matched = [], []
        for a, b, ts, y, x in lines(db_handle, items[name], vectors, surface=name == "ANH"):
            old = prior.get((name, a))
            if old is None:
                continue
            earlier = np.array(old["t"])
            values = np.array(old["v"])
            j = np.searchsorted(earlier, ts).clip(1, len(earlier)-1)
            valid = ((earlier[j-1] <= ts) & (ts <= earlier[j]) &
                     ((earlier[j]-earlier[j-1] <= HOUR) |
                      (ts == earlier[j]) | (ts == earlier[j-1])))
            pred = np.interp(ts, earlier, values)
            # Convert regular conductivity only, after interpolating in instrument units.
            target = from_conductance(pred) if name == "ANH" else pred
            mask = np.where(valid, y, np.nan)
            p = np.column_stack((target, x[:, i]))
            rows.append((a, b, ts, mask, p))
            if old["hold"] is not None:
                hold = np.full(len(ts), float(old["hold"]))
                if name == "ANH":
                    hold = from_conductance(hold)
                matched.append((a, b, ts, mask, np.column_stack((p, hold))))
        result[name] = dict(paired=interval(rows, 0), with_hold=interval(matched, 0),
                            all_pairs=interval(rows, 0, pooled=True),
                            all_with_hold=interval(matched, 0, pooled=True))
    return result


def review(base, dest):
    receipt, earlier, vectors, prior = readback(dest)
    items = {s["id"]:s for s in receipt["stations"]}
    report = dict(front=receipt["digest"], archive=earlier["digest"], methods=METHODS)
    changed = {k for k in STARTS if any(s["reason"] == "older_mean"
                                         for s in receipt["starts"][iso(k)]["delta"].values())}
    gaps = {k for k in STARTS if not any(s["reason"] == "ok"
                                        for s in receipt["starts"][iso(k)]["delta"].values())}
    report["older"] = list(map(iso, sorted(changed)))
    report["absent"] = list(map(iso, sorted(gaps)))
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn:
        rows = {k:lines(conn, spec, vectors) for k, spec in items.items()}
        report["sites"] = {k:per_site(group) for k, group in rows.items()}
        report["unique"] = aggregate(report["sites"])
        report["checks"] = aggregate({k:s for k, s in report["sites"].items() if items[k]["check"]})
        for key, predicate in (("day1", lambda a, b: b == 1), ("day2", lambda a, b: b == 2),
                               ("midnight", lambda a, b: a % DAY == 0),
                               ("older_only", lambda a, b: a in changed),
                               ("absent_only", lambda a, b: a in gaps)):
            chosen = {k:per_site([row for row in v if predicate(*row[:2])]) for k, v in rows.items()}
            report[key] = aggregate(chosen)
            if key == "older_only":
                report["affected"] = chosen
        for key, low, high in (("early", FIRST, SPLIT), ("late", SPLIT, LAST+49*HOUR),
                               ("overlap", FIRST, LAST+49*HOUR)):
            report[key] = aggregate({k:per_site(v, key == "overlap", (low, high))
                                     for k, v in rows.items()})
        if set(receipt["geometry"]) == set(PIERS):
            report["piers"] = paired(conn, items, vectors)
        report["issued"] = issued(conn, items, prior, vectors)
    return report


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    comparison = review(root, private)
    save(private/"results.json", comparison)
    print(comparison["unique"]["value"]["rmse"])
