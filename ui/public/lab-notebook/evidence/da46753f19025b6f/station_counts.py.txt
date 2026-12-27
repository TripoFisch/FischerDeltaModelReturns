"""Count only named December temperature hours using a single read-only snapshot."""
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import time

START = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp())
H = 3600
END = START + 600*H
SITES = {
    "usgs": ("453630122021400", "14211550", "14211720", "01302020", "12113000",
             "11390500", "11447650", "11446500", "11446700", "11446980", "11273400",
             "11274550", "11289650", "11290000", "11302000", "11302500", "11303000"),
    "rws": ("lobith.bovenrijn.haven", "hoekvanholland"),
    "cdec": ("KWK", "CCR", "BSF", "BND", "RDB", "SAC", "FTA", "FOW", "GRL", "NGQ", "SJP", "MRB", "VER"),
}


def qualified(source, flag):
    if source == "usgs":
        return flag in ("Provisional", "Approved")
    if source == "rws":
        code = (flag or "").split(":")[-1]
        return code.isdigit() and int(code) <= 50
    assert source == "cdec"
    return not flag


def capture(db, source, site):
    row = db.execute("SELECT id,unit FROM series WHERE source=? AND site=? AND parameter='water_temperature'",
                     (source, site)).fetchone()
    times, flags, digest = [], Counter(), hashlib.sha256()
    exact = 0
    if row:
        assert row[1] == "degC"
        for t, value, flag in db.execute(
            "SELECT t,value,qualifier FROM obs WHERE series_id=? AND t>=? AND t<? AND t%3600=0 ORDER BY t",
            (row[0], START, END),
        ):
            digest.update(json.dumps([t, value, flag], allow_nan=False).encode()+b"\n")
            flags[flag or "unflagged"] += 1
            if value is not None and -2 <= value <= 40:
                exact += 1
                if qualified(source, flag):
                    times.append((t-START)//H)
    included = set(times)
    return dict(unit=row[1] if row else None, present=exact, flags=dict(flags), usable=len(times),
                missing_or_excluded=[t for t in range(600) if t not in included], digest=digest.hexdigest())


def collect(path):
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        return dict(start=START, end_exclusive=END, captured=int(time.time()),
                    counts={src: {site: capture(db, src, site) for site in group} for src, group in SITES.items()})


if __name__ == "__main__":
    print(json.dumps(collect(sys.argv[1]), indent=2))
