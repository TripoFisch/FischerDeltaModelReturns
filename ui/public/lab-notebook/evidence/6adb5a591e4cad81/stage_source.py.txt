"""Extract only the November pre-existing Gridley level record read-only."""
import csv
import datetime as dt
import hashlib
import json
import sqlite3
import sys
from pathlib import Path


def extract(path, out):
    frozen = Path(__file__).resolve().parents[1] / "bay_clock_20261227/history-source.json"
    receipt = json.loads(frozen.read_bytes())["november"]
    bounds = [dt.datetime.fromisoformat(s).replace(tzinfo=dt.UTC).timestamp()
              for s in receipt["utc_bounds"]]
    for iteration in range(2):
        with path.open("rb") as src:
            assert hashlib.file_digest(src, "sha256").hexdigest() == receipt["sha256"]
        if iteration:
            break
        db = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
        rows = db.execute(
            """SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON s.id=o.series_id
               WHERE s.source='cdec' AND s.site='GRL' AND s.parameter='gage_height'
               AND o.t>=? AND o.t<? AND o.value IS NOT NULL ORDER BY o.t""",
            bounds,
        ).fetchall()
        db.close()
    print(len(rows), {r[2] for r in rows})
    assert rows and {r[2] for r in rows} == {"m"}
    assert len({r[0] for r in rows}) == len(rows)
    with out.open("x", newline="") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(["time", "stage_m"])
        writer.writerows((t, h) for t, h, _ in rows)


if __name__ == "__main__":
    extract(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
