"""Read the planned Delta thermometers and weather in one SQLite snapshot.

Run with the path to fdmr.sqlite. Save stdout as a private gzip file using
a binary stream. No rows observed after the cutoff enter the export.
"""

from contextlib import closing
from datetime import datetime, timezone
import gzip
import json
import math
from pathlib import Path
import sqlite3
import sys

HOUR = 3600
DAY = HOUR * 24
END = int(datetime(2026, 12, 27, 8, tzinfo=timezone.utc).timestamp())
GRID = "MTR/116,114"
SITES = ("MAL", "RVB", "BDL", "HOL", "OH4", "TRN")
INFLOWS = ("FPT", "LIS", "VER", "MOK", "RRI")
WEATHER = {
    "ghcnh": ("USW00023232", "USW00023237", "USW00023202"),
    "nws": ("KSAC", "KSCK", "KSUU"),
    "ndbc": ("SFXC1",),
    "nws-forecast": (GRID,),
}
FIELDS = dict(air_temperature="degC", dew_point="degC", cloud_cover="1", wind_speed="m/s")


def series():
    for site in SITES + INFLOWS:
        yield "cdec", site, "water_temperature", "degC"
    for source, sites in WEATHER.items():
        for site in sites:
            for field, unit in FIELDS.items():
                if source == "ndbc" and field == "cloud_cover":
                    continue
                yield source, site, field, unit


def snapshot(path):
    result = []
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        for source, site, field, unit in series():
            key = [source, site, field]
            sid = db.execute(
                "SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?", key
            ).fetchone()
            forecast = source == "nws-forecast"
            start = END - 30 * DAY if forecast else END - (32 if source == "cdec" else 30) * DAY
            end = END + 14 * DAY if forecast else END
            record = dict(key=key, unit=sid[1] if sid else None, too_late=0, rows=[])
            result.append(record)
            if sid is None or sid[1] != unit:
                continue
            params = (sid[0], start, end, END)
            record["too_late"] = db.execute(
                "SELECT count(*) FROM obs WHERE series_id=? AND t>=? AND t<=? AND fetched_at>?", params
            ).fetchone()[0]
            for t, x, q, f in db.execute(
                "SELECT t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t>=? AND t<=? AND fetched_at<=? AND value IS NOT NULL ORDER BY t",
                params,
            ):
                if math.isfinite(x):
                    record["rows"].append([t, x, q if forecast else None, f])
        db.rollback()
    return dict(cutoff=END, series=result)


if __name__ == "__main__":
    with gzip.GzipFile(fileobj=sys.stdout.buffer, mode="wb", mtime=0) as stream:
        stream.write(json.dumps(snapshot(sys.argv[1]), separators=(",", ":"), allow_nan=False).encode())
