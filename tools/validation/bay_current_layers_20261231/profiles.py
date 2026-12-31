"""Fetch requested public PORTS ranges serially. Cache outside the research record."""
from __future__ import annotations

from datetime import date,timedelta
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

URL="https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
META="https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/"
SITES=("s06010","s08010","s09010","s10010")
FIRST=date(2026,6,19)
STOP=date(2026,12,16)


def missing(folder):
    start = FIRST
    while start<=STOP:
        end = min(start+timedelta(days=6),STOP)
        for s in SITES:
            path = folder/f"{s}_{start}_{end}.json.gz"
            if path.exists():
                continue
            params = dict(product="currents",station=s,begin_date=start.strftime("%Y%m%d"),
                          end_date=end.strftime("%Y%m%d"),units="metric",time_zone="gmt",
                          format="json",application="SturgeonBay",bin=0)
            yield path,URL+urlencode(params)
        start += timedelta(days=7)


def unpack(p):
    return json.loads(gzip.decompress(p.read_bytes()))


def main(folder):
    folder.mkdir(exist_ok=True)
    for site in SITES:
        dest=folder/(site+".json")
        if not dest.exists():
            time.sleep(1)
            with urlopen(META+site+".json?expand=deployments,bins",timeout=30) as r:
                raw=r.read()
            body=json.loads(raw)["stations"][0]
            assert body["id"]==site and body["deployments"]["sample_interval"]==360
            with dest.open("xb") as fp:
                fp.write(raw)
    # Space queries and interleave sites. Missing intervals are retried only
    # after the remaining locations have been queried.
    for pause in (1.0,1.5,3.0,5.0):
        tasks=list(missing(folder))
        if not tasks:
            break
        print("Remaining weeks",len(tasks),flush=True)
        for dest,url in tasks:
            time.sleep(pause)
            try:
                with urlopen(url,timeout=40) as r:
                    raw=r.read()
                d=json.loads(raw)
                if not d.get("data"):
                    print(dest.name,"no records",flush=True)
                    continue
                with dest.open("xb") as fp:
                    fp.write(gzip.compress(raw,compresslevel=3,mtime=0))
                bins=sorted({int(r["b"]) for r in d["data"]})
                print(dest.name,len(d["data"]),len(bins),sha256(raw).hexdigest()[:10],flush=True)
            except (OSError,ValueError,KeyError) as e:
                print(dest.name,type(e).__name__,str(e)[:120],flush=True)
    print("Missing",len(list(missing(folder))),flush=True)


if __name__=="__main__":
    main(Path(sys.argv[1]))
