"""Inspect Portland temperature retrieval timestamps only, December 1–25 in UTC."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import sys
import time

START = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp())
END = START + 600*3600
SITE = "14211720"


def timing(path):
    with closing(sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        (sid, unit), = db.execute(
            "SELECT id,unit FROM series WHERE source='usgs' AND parameter='water_temperature' AND site=?", (SITE,)
        )
        assert unit == "degC"
        rows = db.execute(
            "SELECT t, fetched_at, qualifier, value IS NOT NULL FROM obs "
            "WHERE series_id=? AND t>=? AND t<? AND t%3600=0 ORDER BY t", (sid, START, END)
        )
        return dict(start=START, end_exclusive=END, captured=int(time.time()), site=SITE, unit=unit,
                    columns=["observed_utc", "fetched_utc", "status", "present"], hours=list(rows))


if __name__ == "__main__":
    print(json.dumps(timing(sys.argv[1]), indent=2))
