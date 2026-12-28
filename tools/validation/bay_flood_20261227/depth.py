"""Count independent Benicia conductivity feeds for the reused November event."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys


def inventory(path):
    control = Path(__file__).resolve().parent.parent/"bay_marsh_20261227/november.json"
    study = json.loads(control.read_bytes())
    with path.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==study["observation_store_sha256"]
    start,end=study["origin"]-604800,study["end"]
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        fields = [r[1] for r in db.execute("PRAGMA table_info(series)")]
        rows = db.execute("SELECT s.id,s.source,s.site,s.parameter,s.unit,count(o.t),min(o.t),max(o.t) "
                          "FROM series s LEFT JOIN obs o ON s.id=o.series_id AND o.t>? AND o.t<=? "
                          "AND o.value IS NOT NULL WHERE lower(s.source) LIKE 'usgs%' AND s.site LIKE '%11455780%' "
                          "GROUP BY s.id,s.source,s.site,s.parameter,s.unit ORDER BY s.id",(start,end)).fetchall()
    return dict(fields=fields,series=[dict(id=j,source=u,site=k,parameter=m,units=v,n=n,first=a,last=b)
                    for j,u,k,m,v,n,a,b in rows],start=start,end=end,store=study["observation_store_sha256"],
                script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


if __name__=="__main__":
    print(json.dumps(inventory(Path(sys.argv[1]).resolve()),allow_nan=False,indent=2))
