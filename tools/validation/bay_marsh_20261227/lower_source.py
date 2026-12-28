"""Recheck the same read-only snapshot at configured Feather network gauges."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
import sqlite3
import sys



def read(path, out):
    base = Path(__file__).resolve().parents[1]/"bay_clock_20261227"
    sha = json.loads((base/"history-source.json").read_bytes())["november"]["sha256"]
    assert hashlib.file_digest(path.open("rb"), "sha256").hexdigest() == sha
    db = sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1", uri=True)
    start, end = (int(dt.datetime(2026,11,n,tzinfo=dt.UTC).timestamp()) for n in (10,21))
    with out.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["site","time","flow"])
        for src, site in (("usgs","11407150"), ("usgs","11421000"), ("usgs","11424000"),
                          ("cdec","YRE"), ("cdec","YUB"), ("cdec","NIC"), ("cdec","FSB")):
            rows = db.execute(
                """SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON s.id=o.series_id
                   WHERE s.source=? AND s.site=? AND s.parameter='discharge'
                   AND o.t>=? AND o.t<? AND o.value IS NOT NULL ORDER BY o.t""",
                (src,site,start,end)).fetchall()
            assert all(unit == "m3/s" for t,q,unit in rows)
            print(site, len(rows))
            assert len({t for t,q,unit in rows}) == len(rows)
            writer.writerows((site,t,q) for t,q,unit in rows)
    db.close()
    assert hashlib.file_digest(path.open("rb"), "sha256").hexdigest() == sha


if __name__ == "__main__":
    read(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
