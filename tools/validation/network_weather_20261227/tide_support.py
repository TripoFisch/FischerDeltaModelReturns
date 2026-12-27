"""List interior station support without accessing observed levels."""

import datetime as dt
import json
from pathlib import Path
import sqlite3
import sys
from contextlib import closing

start = int(dt.datetime(2026, 12, 23, 0, 15, tzinfo=dt.timezone.utc).timestamp())
stop = int(dt.datetime(2026, 12, 27, 9, tzinfo=dt.timezone.utc).timestamp())
if __name__ == "__main__":
    store = Path(sys.argv[1]).resolve()
    with closing(sqlite3.connect(store.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=1")
        db.execute("BEGIN")
        r = db.execute(
            """SELECT s.site,s.source,s.unit,o.qualifier,COUNT(o.value),min(o.t),max(o.t)
            FROM series s LEFT JOIN obs o ON s.id=o.series_id AND o.t BETWEEN ? AND ?
            WHERE s.site IN ('PUNTA_SALUTE','BURANO','CHIOGGIA_VIGO','MARGHERA')
            AND s.parameter='water_level' GROUP BY s.site,s.source,s.unit,o.qualifier""",
            (start, stop),
        ).fetchall()
        print(json.dumps(dict(start=start, stop=stop, rows=r)))
