"""Extract only earlier station observations and issued numerical trajectories.

No gauge verification database is opened here. Values published after nominal
issue are a product baseline, never a sample of future station observations.
"""
from collections import Counter, defaultdict, deque
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import zlib

import numpy as np

START, END = 1796083200, 1798675200
DAY = 86400
HOUR = 3600
FIRST = -96
REACHES = ("cache", "feather", "river", "san_joaquin")


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def mapped(where):
    gauges = {}
    for reach in REACHES:
        p = where/(reach+".json")
        raw = json.loads(p.read_bytes())
        if raw["built"] > "2026-11-30":
            raise ValueError("Later map not permitted")
        chain = raw["gauges_m"]
        order = sorted(chain, key=chain.get)
        for u, d in zip(order[:-1], order[1:]):
            joins = raw.get("tributary_joins_m", {})
            gauges[u+"-"+d] = dict(reach=reach, upstream=u, downstream=d,
                                   metres=round(chain[d]-chain[u], 1),
                                   joining=sorted(k for k,v in joins.items() if chain[u] < v < chain[d]),
                                   mapDigest=sha(p))
    return gauges


def unpack(encoded, issue, record):
    state = json.loads(encoded)
    body = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
    data = json.loads(body)
    if not (state["origin"] == issue <= record == state["captured_at"]
            and state["history_sha256"] == hashlib.sha256(body).hexdigest()
            and state["unit"] == data["unit"] == "m3/s" and len(data["rows"]) == state["history_count"]):
        raise ValueError("Unverifiable pre-launch archive")
    rows = data["rows"]
    if not rows:
        return rows, state["history_sha256"]
    if float(state["persistence"]) != float(rows[-1][1]):
        raise ValueError("Captured hold mismatch")
    if any(t > issue or fetched > record for t, _, _, fetched in rows):
        raise ValueError("Reading timestamp beyond capture")
    return rows, state["history_sha256"]


def strict(issue, source, histories):
    """Disallow every acquisition after the nominal issue."""
    seen = {}
    cut = issue + (FIRST-2)*HOUR
    for row in histories:
        for t, q, flag, fetched in row:
            if not cut <= t <= issue or fetched > issue:
                continue
            valid = ((source == "usgs" and flag in ("Approved", "Provisional")) or
                     (source == "cdec" and flag in (None, "")))
            value = float(q) if valid and q is not None and np.isfinite(q) and q >= 0 else None
            if t not in seen or fetched > seen[t][0]:
                seen[t] = fetched, value
            elif fetched == seen[t][0] and value != seen[t][1]:
                seen[t] = fetched, None
    times = np.array(sorted(t for t in seen if seen[t][1] is not None), dtype=np.int64)
    if not times.size or times[-1] < issue-6*HOUR or times[0] > issue+FIRST*HOUR:
        return None, "staleOrShort"
    data = np.array([seen[t][1] for t in times])
    clock = issue + HOUR*np.arange(FIRST, 1)
    for t in clock:
        k = np.searchsorted(times, t)
        if k < len(times) and times[k] > t and times[k]-times[k-1] > 2*HOUR:
            return None, "historyGap"
    sampled = np.interp(clock, times, data)
    acquired = int(max(seen[t][0] for t in times))
    assert acquired <= issue and times[-1] <= issue
    return dict(history=sampled.tolist(), last=int(times[-1]), acquired=acquired, inputs=len(times)), None


def point(db, issue, pid):
    rows = db.execute("SELECT t,value FROM predictions WHERE kind='live' AND cycle=? AND point=? ORDER BY t",
                      (issue, pid)).fetchall()
    if not rows:
        return None
    hours = [(t-issue)/HOUR for t, _ in rows]
    if hours[0] != 0 or hours[-1] != 336 or np.max(np.diff(hours)) > 6:
        return None
    q = np.array([q for t, q in rows])
    if not np.isfinite(q).all() or min(q) < 0 or min(np.diff(hours)) <= 0:
        return None
    return dict(hours=hours, issued=q.tolist())


def stream(db, gauges, counts):
    memory = defaultdict(lambda: deque(maxlen=4))
    sql = ("SELECT cycle,recorded,published FROM cycles JOIN publication_receipts USING(cycle,kind) "
           "WHERE kind='live' AND cycle>=? AND published<? ORDER BY cycle")
    for issue, recorded, published in db.execute(sql, (START, END)):
        if not issue <= recorded <= published:
            counts["invalidClock"] += 1
            continue
        metadata = defaultdict(list)
        raw = ("SELECT point,p.site,p.source,p.reach,state FROM baseline_snapshots b "
               "JOIN points p ON b.point=p.id WHERE b.kind='live' AND cycle=? "
               "AND p.parameter='discharge' AND p.field='flow'")
        for pid, site, source, reach, state in db.execute(raw, (issue,)):
            if reach in REACHES:
                metadata[site].append((pid, source, reach, state))
        points = {}
        for site, candidates in metadata.items():
            if len(candidates) != 1:
                counts["ambiguous"] += 1
                continue
            pid, source, reach, state = candidates[0]
            track = point(db, issue, pid)
            rows, digest = unpack(state, issue, recorded)
            cache = memory[site, source, reach]
            history = [rows]+[r for t, r, _ in cache if issue-3*DAY <= t <= issue]
            data, why = strict(issue, source, history)
            earlier = [h for t, _, h in cache if issue-3*DAY <= t <= issue]
            cache.append((recorded, [r for r in rows if r[0] >= issue+(FIRST-2)*HOUR], digest))
            if data is None or track is None:
                counts[site+"_"+(why or "missingTrack")] += 1
                continue
            points[site] = dict(reach=reach, source=source, pid=pid, frozen=digest, earlier=earlier,
                                publishedHold=rows[-1][1], **data, **track)
        paired = []
        for key, pair in gauges.items():
            u = points.get(pair["upstream"])
            d = points.get(pair["downstream"])
            if u and d and u["reach"] == d["reach"] == pair["reach"] and u["hours"] == d["hours"]:
                paired.append(key)
        counts["issues"] += 1
        if paired:
            yield dict(issue=issue, pub=published, recorded=recorded, pairs=paired, points=points)


def inventory(path, clocks, gauges):
    counts = Counter()
    pairs = {k: dict(rows=0, days=set(), releases=set(), age=[], dates=[], steps=set(), full=0) for k in gauges}
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        with clocks.open("x") as f:
            for launch in stream(db, gauges, counts):
                f.write(json.dumps(launch, separators=(",", ":"), allow_nan=False)+"\n")
                for k in launch["pairs"]:
                    p = pairs[k]
                    p["rows"] += 1
                    p["days"].add(launch["issue"]//DAY)
                    p["releases"].add(launch["pub"]//DAY)
                    p["full"] += int(launch["issue"]+14*DAY <= END)
                    p["dates"].append(launch["issue"])
                    for site in k.split("-"):
                        x = launch["points"][site]
                        p["age"].append(launch["issue"]-x["last"])
                        p["steps"].update(np.diff(x["hours"]).tolist())
    clocks.chmod(0o400)
    for p in pairs.values():
        p["days"] = len(p["days"])
        p["releases"] = len(p["releases"])
        p["steps"] = sorted(p["steps"])
        age, dates = p.pop("age"), p.pop("dates")
        if p["rows"]:
            p["maxAgeSeconds"] = max(age)
            p["firstUTC"], p["lastUTC"] = [datetime.fromtimestamp(t, timezone.utc).isoformat()
                                          for t in (min(dates), max(dates))]
    return dict(ledgerSHA256=sha(path), clocksSHA256=sha(clocks), map=gauges, audits=counts, pairs=pairs)


if __name__ == "__main__":
    spec = mapped(Path("regions/sf-bay-delta"))
    output = Path(sys.argv[2])
    details = inventory(Path(sys.argv[1]), output/"clocks.jsonl", spec)
    with (output/"inventory.json").open("x") as out:
        json.dump(details, out, indent=2)
        out.write("\n")
