"""Seal forecast revisions alone. This process never opens an observation store."""
from bisect import bisect_left
from collections import Counter
from contextlib import closing
import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3
from statistics import median
import sys
import time

HOUR = 3600
OLD, NEW = 1798679700, 1798692300
EARLY, PUBLIC, STOP = 1798683881, 1798699055, 1798702200
ARCHIVE = "5a36526407536c442e55704966b0ece95996a92e7e19717fa0341c1d6f0dc2be"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def bytes_of(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def earlier(values, axis, when):
    if when in values:
        return values[when]
    i = bisect_left(axis, when)
    if not 0 < i < len(axis):
        return None
    a, b = axis[i-1], axis[i]
    if b-a > 6*HOUR:
        return None
    return values[a] + (values[b]-values[a]) * (when-a)/(b-a)


def methods(new, old, scale, lead, signed):
    delta = max(-scale, min(scale, 0.5*(new-old)*math.exp(-lead/(25*HOUR))))
    revised = new+delta
    return dict(issued=new, previous=old, blend=(old+new)/2,
                extrapolation=revised if signed else max(0., revised))


def issue_pair(db):
    for issue, published in ((OLD, EARLY), (NEW, PUBLIC)):
        rows = db.execute("SELECT kind,published FROM publication_receipts WHERE cycle=? "
                          "AND kind IN ('live','live:ours') ORDER BY kind", (issue,)).fetchall()
        need(rows == [("live", published), ("live:ours", published)], "Missing issue")
    data = {}
    for issue, kind, pid, target, value in db.execute(
        "SELECT cycle,kind,point,t,value FROM predictions WHERE cycle IN (?,?) "
        "AND kind IN ('live','live:ours') AND value IS NOT NULL", (OLD, NEW)
    ):
        need(math.isfinite(value), "Nonfinite forecast")
        data.setdefault((issue, kind, pid), {})[target] = value
    result = []
    for pid, reach, src, site, param, field, relation in db.execute(
        "SELECT id,reach,source,site,parameter,field,relation FROM points "
        "WHERE parameter IN ('discharge','specific_conductance','salinity') ORDER BY id"
    ):
        delta = reach == "delta"
        if not delta and param != "discharge":
            continue
        kind = "live:ours" if delta else "live"
        old, new = (data.get((clock, kind, pid), {}) for clock in (OLD, NEW))
        if not (old and new):
            continue
        need(relation is None, "Unsupported gauge conversion")
        ref = data.get((NEW, "live", pid), {})
        axis = sorted(old)
        common = {}
        for t in sorted(new):
            if not PUBLIC < t <= min(EARLY+14*24*HOUR, axis[-1]) or (delta and t not in ref):
                continue
            before = earlier(old, axis, t)
            if before is not None:
                common[t] = before
        size = [abs(new[t]-v) for t, v in common.items() if t <= PUBLIC+25*HOUR]
        if not size:
            continue
        cap = median(size)
        for t, previous in common.items():
            forecasts = methods(new[t], previous, cap, t-PUBLIC, param == "discharge")
            if delta:
                forecasts["DSM2"] = ref[t]
            result.append(dict(point=pid, reach=reach, source=src, site=site, parameter=param,
                               field=field, t=t, cap=cap, values=forecasts))
    return result


def seal(archive, destination):
    stamp = json.loads((archive/"receipt.json").read_bytes())
    need(stamp["digest"] == ARCHIVE and stamp["request"]["published"] == PUBLIC
         and stamp["request"]["issue"] == NEW, "Wrong archive")
    path = (archive/"store/ledger/sf-bay-delta.sqlite").resolve(strict=True)
    need(not path.stat().st_mode & 0o222 and path.stat().st_size == stamp["bytes"], "Unsealed input")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
        rows = issue_pair(db)
    now = math.ceil(time.time())
    need(PUBLIC < now < STOP and not destination.exists(), "Outside registration or already locked")
    future = [r for r in rows if r["t"] > now]
    need(future and len({(r["point"], r["t"]) for r in future}) == len(future), "Duplicate or empty")
    raw = bytes_of(future)
    destination.mkdir(mode=0o700)
    with (destination/"predictions.json").open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    locked = math.ceil(time.time())
    first = min(r["t"] for r in future)
    need(locked < min(first, STOP), "Late freeze")
    report = dict(issue=NEW, previous=OLD, published=PUBLIC, prior_published=EARLY,
                  archive=ARCHIVE, locked=locked, first=first, last=max(r["t"] for r in future),
                  support=dict(Counter(r["parameter"] for r in future)),
                  points=len({r["point"] for r in future}), rows=len(future),
                  digest=sha(raw), code=sha(Path(__file__).read_bytes()),
                  plan=sha(Path(__file__).with_name("plan.md").read_bytes()))
    with (destination/"receipt.json").open("xb") as f:
        f.write(bytes_of(report))
    for p in destination.iterdir():
        p.chmod(0o400)
    destination.chmod(0o500)
    print(json.dumps(report))


if __name__ == "__main__":
    os.umask(0o077)
    seal(*map(Path, sys.argv[1:]))
