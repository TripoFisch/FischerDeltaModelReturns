"""Count time-stamped weather targets and evidence of their prior availability."""
from pathlib import Path
import json
import sqlite3
import sys
import tomllib

import sources

H=3600


def check(path):
    base=json.loads((sources.FLOOD/"mrz-depth.json").read_bytes())
    assert sources.digest(path)==base["store"]
    cfg=tomllib.loads(sources.CFG.read_text("utf8"))["temperature"]
    fc=cfg["forecast"]
    key=f"{fc['office']}/{fc['x']},{fc['y']}"
    assert key=="MTR/116,114"
    temps=[(f["source"],f["site"],f["parameter"]) for f in cfg["water"]]
    temps.extend(("usgs","11455780","water_temperature_"+d) for d in ["upper","lower"])
    weather=["air_temperature","dew_point","cloud_cover","wind_speed"]
    results=[]
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        def times(s,site,f,start,end):
            return db.execute("SELECT o.t,o.fetched_at FROM series s JOIN obs o ON s.id=o.series_id "
                              "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>? AND o.t<=? "
                              "AND o.value IS NOT NULL ORDER BY o.t",(s,site,f,start,end)).fetchall()
        for issue in range(base["start"]+168*H,base["end"]-24*H+1,24*H):
            result={"issue":issue,"water":{},"weather":{}}
            for src,site,p in temps:
                row=times(src,site,p,issue-25*H,issue)
                def support(v):
                    n=len({(issue-t)//H for t in v})
                    age=(issue-max(v)) if v else None
                    return dict(hours=n,age=age,eligible=(n>=20 and age<=7200))
                result["water"][site if src=="cdec" else p]=[
                    support([t for t,r in row]),support([t for t,r in row if 0<r<=issue])]
            for p in weather:
                row=times("nws-forecast",key,p,issue,issue+168*H)
                def count(n):
                    wanted={issue+i*H for i in range(1,n+1)}
                    return [len(wanted.intersection(t for t,r in row)),
                            len(wanted.intersection(t for t,r in row if 0<r<=issue))]
                result["weather"][p]={str(n):count(n) for n in (24,72,168)}
            results.append(result)
    receipt=dict(database=base["store"],code=sources.digest(Path(__file__)),config=sources.digest(sources.CFG))
    return dict(receipt=receipt,key=key,results=results)


if __name__=="__main__":
    out=check(Path(sys.argv[1]).resolve())
    Path("section-receipts.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
