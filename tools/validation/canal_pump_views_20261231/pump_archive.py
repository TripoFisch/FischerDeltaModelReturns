"""Immutable provisional DWR snapshots for a pre-issue replay and a separate holdout."""
import argparse
import gzip
import json
from pathlib import Path
import time

import numpy as np

from fdmr_adapters import cdec

from measurements import FIRST, SENSORS, digest, check, get, save

START = 1798696800  # 31 December 2026 at 06 UTC
END = START+336*3600
CLOCK = START+np.arange(1,337)*3600
SITES = {
    "HBP":(-121.620278,37.801944,"swp"),
    "TRP":(-121.585,37.800,"cvp"),
    "BKS":(-121.7965,38.2759,"north_bay"),
    "CPP":(-122.1347,38.2276,"north_bay"),
}
BANDS = {"ec":(1.,60000.,"uS/cm"),"temperature":(.5,35.,"DEG C")}


def read(p):
    return json.loads(p.read_bytes())


def url(site,a,b):
    return (f"{cdec.BASE}?Stations={site}&SensorNums=100,146&dur_code=H"
            f"&Start={cdec.day(a)}&End={cdec.end_day(b)}")


def metadata(site):
    return "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="+site


def collect(destination, *, prior=False):
    """Request a full rolling issue window. A previous vintage is never updated."""
    now = int(time.time())
    begin,end = (FIRST,now) if prior else (START+3600,min(now,END))
    check((prior and now<START) or (not prior and end>=begin), "wrong collection time")
    destination.mkdir(mode=0o700,exist_ok=False)
    records = {}
    for site, (x,y,_) in SITES.items():
        header,geo = get(metadata(site))
        check(all(f"{v:.6f}".encode() in header for v in (x,y)),"station moved")
        with (destination/(site+".html.gz")).open("xb") as f:
            f.write(gzip.compress(header,mtime=0))
        raw,source = get(url(site,begin,end))
        rows = [row for row in json.loads(raw) if begin<=cdec.to_utc(row["date"])<=end]
        file = destination/(site+".json")
        save(file,rows)
        records[site] = dict(header=geo,hourly=source,digest=digest(file.read_bytes()),rows=len(rows))
    receipt = dict(prior=prior, saved_at=int(np.ceil(time.time())), first=begin,last=end,
                   code=digest(Path(__file__).read_bytes()), sources=records)
    check(not prior or receipt["saved_at"]<START, "late initialization")
    save(destination/"capture.json",receipt)
    inspect_snapshot(destination)
    print(receipt["saved_at"], {k:v["rows"] for k,v in records.items()})


def inspect_snapshot(folder):
    meta = read(folder/"capture.json")
    check(meta["code"]==digest(Path(__file__).read_bytes()),"collector changed")
    a,b,at = meta["first"],meta["last"],meta["saved_at"]
    check(b<=at<=int(np.ceil(time.time())),"future measurement")
    if meta["prior"]:
        check(a==FIRST and at<START,"not pre-issue")
    else:
        check(a==START+3600 and a<=b<=END,"outside trial")
    stations,invalid = {},{}
    for site in SITES:
        source = meta["sources"][site]
        check(source["hourly"]["url"]==url(site,a,b) and source["header"]["url"]==metadata(site),
              "wrong gauge")
        head = gzip.decompress((folder/(site+".html.gz")).read_bytes())
        check(source["header"]["sha256"]==digest(head),"changed station record")
        check(b<=source["hourly"]["acquired"]<=at,"incorrect time")
        data = folder/(site+".json")
        check(digest(data.read_bytes())==source["digest"],"changed observation")
        points = {k:{} for k in BANDS}
        rejected = {k:[] for k in BANDS}
        for row in read(data):
            t = cdec.to_utc(row["date"])
            k = SENSORS[row["SENSOR_NUM"]]
            lo,hi,unit = BANDS[k]
            check(a<=t<=b and t%3600==0 and row["stationId"]==site and row["durCode"]=="H" and
                  row["units"]==unit and t not in points[k] and t not in rejected[k],"invalid record")
            v = row["value"]
            if (v is None or not np.isfinite(v) or not lo<=v<=hi or
                    (row.get("dataFlag") or "").strip() or not row.get("obsDate")
                    or cdec.to_utc(row["obsDate"])!=t):
                rejected[k].append(t)
            else:
                points[k][t] = float(v)
        stations[site],invalid[site] = points,rejected
    return meta,stations,invalid


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("new_directory",type=Path)
    p.add_argument("--prior",action="store_true")
    options=p.parse_args()
    collect(options.new_directory,prior=options.prior)
