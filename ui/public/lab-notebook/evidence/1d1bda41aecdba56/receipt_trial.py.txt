"""Compare original receipt availability with later copies. Never write an archive."""
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import time

ISSUE = int(datetime(2026, 12, 31, 4, 45, tzinfo=timezone.utc).timestamp())
H = 3600
FILES = ("9968f4604ab5b879b5546f0c7b774d4ff79c67be213b96dd333779985788a3b9",
         "ce19cf132cb6bb338bc5cd8034ca95ada120305c417ddcaddb09fc17a1736ef5")
SOURCES = {"ndbc", "cdec", "usgs", "noaa-tides"}
UPSERT = """INSERT INTO readings VALUES (?,?,?,?)
 ON CONFLICT(t) DO UPDATE SET value=excluded.value,q=excluded.q,receipt=excluded.receipt"""
CHANGED = " WHERE readings.value IS NOT excluded.value OR readings.q IS NOT excluded.q"


def memory():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE readings(t INTEGER PRIMARY KEY,value REAL,q TEXT,receipt INTEGER);
        CREATE TABLE contact(id INTEGER PRIMARY KEY,t INTEGER,receipt INTEGER);
    """)
    return db


def load(db, rows, preserve):
    """One untagged buoy series. Tagged forecast contacts are outside this trial."""
    if not rows:
        return 0
    before = db.total_changes
    with db:
        db.executemany(UPSERT + (CHANGED if preserve else ""), rows)
        if preserve:
            latest = max(reversed(rows), key=lambda r:r[0])
            db.execute("""INSERT INTO contact VALUES (1,?,?) ON CONFLICT(id) DO UPDATE
                SET t=excluded.t,receipt=excluded.receipt WHERE excluded.t>=contact.t""",
                       (latest[0], latest[3]))
    return db.total_changes-before


def endpoint(db):
    return db.execute("""SELECT r.t,coalesce(c.receipt, r.receipt)
        FROM readings r LEFT JOIN contact c ON c.t=r.t ORDER BY r.t DESC LIMIT 1""").fetchone()


def dataset(db, since):
    keys = db.execute("SELECT source,site,parameter,unit,id FROM series")
    return {tuple(key):db.execute("""SELECT t,value,qualifier,fetched_at FROM obs
                            WHERE series_id=? AND t BETWEEN ? AND ? ORDER BY t""",
                            (sid, since, ISSUE)).fetchall()
            for *key, sid in keys if key[0] in SOURCES and key[2] != "tide_prediction"}


def compare(before, after):
    """An exact repeat of the value and qualifier is not a new measurement."""
    new = {t:(x,q,r) for t,x,q,r in after}
    counts = Counter()
    for t, x, q, r in before:
        if x is None or not math.isfinite(x) or not t <= r <= ISSUE:
            continue
        counts["eligible"] += 1
        if t not in new:
            counts["absent"] += 1
            continue
        value, flag, receipt = new[t]
        if (x, q) != (value, flag):
            counts["revised"] += 1
            continue
        if receipt > ISSUE:
            counts["lost"] += 1
        elif receipt >= t:
            counts["retained"] += 1
        else:
            counts["clock"] += 1
    if counts["eligible"]:
        counts["series"] = 1
        counts["all_lost"] = int(counts["lost"] == counts["eligible"])
    return counts


def replay(stations, preserve, repeat):
    """Repeat just the refreshed subset, with the exact second snapshot times."""
    changes = elapsed = incoming = 0
    for old, new in stations:
        with closing(memory()) as db:
            load(db, old, preserve)
            started = time.perf_counter()
            changes += load(db, new, preserve)
            elapsed += time.perf_counter()-started
            incoming += len(new)
            expected = {}
            for t, v, q, r in old + new:
                if not preserve or t not in expected or expected[t][:2] != (v,q):
                    expected[t] = (v,q,r)
            got = {t:(v,q,r) for t,v,q,r in db.execute("SELECT * FROM readings")}
            assert got == expected
            last = {t:r for t,_,_,r in old+new}
            assert endpoint(db) == (max(last), last[max(last)])
    return dict(repeat=repeat, preserve=preserve, samples=incoming, writes=changes, seconds=elapsed)


def run(early, later, out):
    for path, sha in zip((early, later), FILES, strict=True):
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == sha
    def connect(p):
        return sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)
    with closing(connect(early)) as a, closing(connect(later)) as b:
        since = max(ISSUE-240*H+1, b.execute("SELECT min(t) FROM obs").fetchone()[0])
        x, y = dataset(a, since), dataset(b, since)
    summary = defaultdict(Counter)
    series = []
    for key in sorted(x):
        old, new = x[key], y.get(key, [])
        source, site, param, _ = key
        summary[source].update(compare(old, new))
        if (source,site,param) == ("cdec", "GZL", "specific_conductance"):
            def window(rows):
                return [r for r in rows if ISSUE-31*H < r[0] <= ISSUE-6*H]
            summary["GZL_lagged"].update(compare(window(old), window(new)))
        if source == "ndbc" and old and new:
            refresh = [row for row in new if row[-1] > ISSUE]
            if refresh:
                series.append((old, refresh))
    assert series
    results = [replay(series, keep, i) for i in range(5)
               for keep in ((True,False) if i % 2 == 0 else (False,True))]
    out.mkdir()
    receipt = dict(sha256=FILES, cutoff=ISSUE, first=since, refreshed_series=len(series), sources=summary)
    (out/"support.json").write_text(json.dumps(receipt, indent=2)+"\n")
    with (out/"repeat.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    print(json.dumps(summary))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
