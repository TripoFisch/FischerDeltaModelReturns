"""Extract historical drivers only in a read-only transaction. No verification data."""

import base64
from contextlib import closing
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import sqlite3
import sys
import time

DAY = 86400
START = int(datetime(2026, 12, 17, tzinfo=timezone.utc).timestamp())
END = START + 9 * DAY
INPUTS = {
    "noaa-tides": ("water_level", ["9418767", "8761305", "8760922", "8761724", "8764227"]),
    "usgs": ("discharge", ["11477000", "07374000", "07381490"]),
    "ispra": ("water_level", ["BLACK_SEA_NORTH", "MARMARA_SOUTH"]),
}


def selection():
    for source, (quantity, sites) in INPUTS.items():
        for site in sites:
            yield source, site, quantity
    yield "ispra", "eyupsultan_halic", "precipitation"


def extract(store):
    cutoff = int(time.time())
    records = []
    with closing(sqlite3.connect(store.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=1")
        db.execute("BEGIN")
        for source, site, q in selection():
            lo = START - (11 if q == "precipitation" else 2) * DAY
            series = db.execute(
                """SELECT o.t,o.value,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id
                WHERE s.source=? AND s.site=? AND s.parameter=? AND o.value IS NOT NULL
                AND o.t BETWEEN ? AND ? AND o.fetched_at<=? ORDER BY o.t""",
                (source, site, q, lo, END, cutoff),
            ).fetchall()
            records.append(dict(source=source, site=site, quantity=q, readings=series))
    return dict(captured=cutoff, start=START, end=END, records=records)


if __name__ == "__main__":
    raw = json.dumps(extract(Path(sys.argv[1])), separators=(",", ":"), allow_nan=False).encode()
    print(base64.b64encode(gzip.compress(raw, mtime=0)).decode())
