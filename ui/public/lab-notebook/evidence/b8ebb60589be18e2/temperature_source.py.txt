"""Read only the three historical thermometers in the Feather corridor."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
import sqlite3
import sys


def extract(path):
    stamp=lambda x:int(dt.datetime.fromisoformat(x).replace(tzinfo=dt.UTC).timestamp())
    lo,hi=map(stamp,("2026-11-01","2026-12-03T08:00"))
    folder=Path(__file__).resolve().parents[1]/"bay_clock_20261227"
    sha=json.loads((folder/"history-source.json").read_bytes())["november"]["sha256"]
    assert hashlib.file_digest(path.open("rb"),"sha256").hexdigest()==sha
    db=sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)
    with Path("thermometers.csv").open("x",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["site","time","temperature","unit"])
        for site in ("FTA","FOW","GRL"):
            rows=db.execute(
                """SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON o.series_id=s.id
                   WHERE s.site=? AND s.source='cdec' AND s.parameter='water_temperature'
                   AND o.t>=? AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t""",
                (site,lo,hi)).fetchall()
            print(site,len(rows),set(r[2] for r in rows))
            assert len(rows)==len({r[0] for r in rows})
            writer.writerows((site,*r) for r in rows)
    db.close()
    assert hashlib.file_digest(path.open("rb"),"sha256").hexdigest()==sha


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
