"""Verify two separate prospective studies without rebuilding their predictions.

Run on a private station snapshot. The receipt parked beside each original
experiment pins every row and its clock. Nothing is written into either ledger.
"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import time

HERE = Path(__file__).resolve().parent
DAY = 86400
UNITS = {"specific_conductance": "uS/cm", "discharge": "m3/s", "salinity": "psu", "water_temperature": "degC"}
LOCKS = {
    "renewal": ("bay_renewal_forward_20261231", "renewal-0620", "seal.json", "values.json", "fileSha256"),
    "revision": ("successive_issue_drift_20261231", "forecast-drift-0620", "receipt.json", "predictions.json", "digest")
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(base, study):
    entry, folder, receipt, predictions, digest = LOCKS[study]
    expected = json.loads((HERE.parent / entry / "lock-receipt.json").read_bytes())
    folder = base / folder
    doc = json.loads((folder / receipt).read_bytes())
    raw = (folder / predictions).read_bytes()
    require(doc == expected and hashlib.sha256(raw).hexdigest() == doc[digest], "seal does not match")
    rows = json.loads(raw)
    require(doc["published"] < doc["locked"] < doc["first"] <= doc["last"] <= doc["published"] + 14 * DAY,
            "bad receipt clock")
    require(len(rows) == doc["rows"], "row count")
    points = defaultdict(list)
    for row in rows:
        if study == "revision":
            group = "delta" if row["reach"] == "delta" else "inland"
            key = (group, row["parameter"], row["source"], row["site"], row["point"])
            names = {"issued", "previous", "blend", "extrapolation"}
            if group == "delta":
                names.add("DSM2")
            t, values = row["t"], row["values"]
        else:
            key = ("bay", "water_temperature", row["source"], row["site"], row["site"])
            names = {"issued", "hold", "shared"}
            t = row["target"]
            require((t-doc["published"]-1)//DAY+1 == row["day"], "incorrect lead day")
            values = {k: row[k] for k in names}
        require(doc["first"] <= t <= doc["last"] and names == values.keys()
                and all(math.isfinite(x) for x in values.values()), "invalid field")
        points[key].append((t, values))
    require(len(points) == (doc["points"] if study == "revision" else len(doc["sites"])), "point count")
    for pairs in points.values():
        times = [t for t,_ in pairs]
        require(times == sorted(set(times)), "ambiguous clock")
    if study == "revision":
        require(doc["prior_published"] < doc["published"] and doc["last"] <= doc["previous"]+14*DAY,
                "earlier forecast overrun")
    return doc, points


def readings(db, key, locked, stop, audit):
    _, parameter, source, site, _ = key
    rows = db.execute(
        """SELECT t,value,unit,qualifier,fetched_at FROM obs JOIN series ON series_id=id
           WHERE source=? AND site=? AND parameter=? AND t>? AND t<=? ORDER BY t""",
        (source, site, parameter, locked, stop))
    result = {}
    for t, value, unit, flag, fetched in rows:
        require(unit == UNITS[parameter], "unexpected measurement units")
        if fetched is None or not t <= fetched <= stop:
            audit["unverifiedReceipt"] += 1
        elif value is None or not math.isfinite(value):
            audit["missingValue"] += 1
        elif flag not in (("Approved", "Provisional") if source == "usgs" else (None, "")):
            audit["unknownQuality"] += 1
        else:
            require(t not in result, "ambiguous observation")
            result[t] = (value, flag == "Provisional")
    return result


def match(track, obs, limit, stop):
    """Use one reading per target, never reusing a clock. Earlier wins ties."""
    times = sorted(obs)
    used = set()
    for target, values in track:
        if target > stop:
            continue
        start = bisect_left(times, target-limit)
        end = bisect_right(times, target+limit)
        options = (t for t in times[start:end] if t not in used)
        chosen = min(options, key=lambda t: (abs(t-target), t), default=None)
        if chosen is None:
            continue
        used.add(chosen)
        value, provisional = obs[chosen]
        yield target, chosen, provisional, {k: v-value for k,v in values.items()}


def metrics(pairs):
    if not pairs:
        return None
    return {model: math.sqrt(math.fsum(p[3][model]**2 for p in pairs)/len(pairs)) for model in pairs[0][3]}


def assess(track, matched, start, end, needed, stop):
    pairs = [r for r in matched if start < r[0] <= end]
    hours = len({(r[1]-1)//3600 for r in pairs})
    selected = [t for t,_ in track if start < t <= end]
    return dict(expected=len(selected), elapsed=sum(t <= stop for t in selected), paired=len(pairs),
                hours=hours, provisional=sum(p[2] for p in pairs), exact=sum(p[0] == p[1] for p in pairs),
                rms=metrics(pairs), exactRms=metrics([p for p in pairs if p[0] == p[1]]),
                withoutProvisional=metrics([p for p in pairs if not p[2]]),
                supported=bool(pairs) and hours >= needed and stop >= end)


def aggregate(rows, field):
    # Average per-station mean square, then take a single square root.
    ok = [row[field]["rms"] for row in rows if row[field]["supported"]]
    if not ok:
        return {"sites": 0}
    rms = {k: math.sqrt(math.fsum(r[k]**2 for r in ok)/len(ok)) for k in ok[0]}
    decisions = {}
    for k in rms:
        if k == "issued":
            continue
        wins = sum(r[k] < r["issued"] for r in ok)
        losses = sum(r[k] > r["issued"] for r in ok)
        decisions[k] = dict(better=wins, worse=losses, tied=len(ok)-wins-losses,
                            worseOver5=sum(r[k] > 1.05*r["issued"] for r in ok))
    return dict(sites=len(ok), equalStationRms=rms, againstIssued=decisions)


def run(db, study, doc, points, stop):
    pub = doc["published"]
    limit = 1800 if study == "revision" else 0
    windows = ({"firstDay": (pub, pub+DAY, 12), "common": (pub, doc["last"], 12)}
               if study == "revision" else
               {"firstTwo": (pub, pub+2*DAY, 18), "days3to7": (pub+2*DAY, pub+7*DAY, 1),
                "days8to14": (pub+7*DAY, pub+14*DAY, 1)})
    rows = defaultdict(list)
    audit = Counter()
    for key, track in sorted(points.items()):
        group, parameter, source, site, point = key
        obs = readings(db, key, doc["locked"], min(stop, doc["last"]+limit), audit)
        pairs = list(match(track, obs, limit, stop))
        score = {name: assess(track, pairs, *window, stop) for name,window in windows.items()}
        rows[group + "/" + parameter].append(dict(site=site, source=source, point=point, **score))
    summary = {k: {name: aggregate(v, name) for name in windows} for k,v in rows.items()}
    return dict(published=pub, locked=doc["locked"], asOf=stop, last=doc["last"],
                missingTailSeconds=pub+14*DAY-doc["last"], toleranceSeconds=limit,
                audit=dict(audit), quantities=UNITS, points=dict(rows), summary=summary,
                pending=stop < pub+15*DAY, operatingChange=False)


def main(root, snapshot, out):
    stamp = json.loads((snapshot / "receipt.json").read_bytes())["request"]
    path = snapshot / "fdmr.sqlite"
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream,"sha256").hexdigest() == stamp["sha256"], "station digest")
    stop = stamp["asof"]
    require(stop <= time.time(), "snapshot time")
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        result = {study: run(db, study, *load(root, study), stop) for study in LOCKS}
    with out.open("x") as f:
        json.dump(result, f, allow_nan=False, indent=2, sort_keys=True)
        f.write("\n")
    for study, stats in result.items():
        rows = [row for group in stats["points"].values() for row in group]
        primary = "firstDay" if study == "revision" else "firstTwo"
        print(study, len(rows), "gauges", sum(r[primary]["paired"] for r in rows),
              "paired,", sum(r[primary]["supported"] for r in rows), "eligible")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
