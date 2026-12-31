"""Private, append-only station records for the separate 31 December 06 UTC issue."""
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import time
import urllib.request

from fdmr_adapters import cdec

HERE=Path(__file__).resolve().parent
V=HERE.parent
ROOT=V.parents[1]
REGION=ROOT/"regions/sf-bay-delta"
HOUR=3600
DELTA=1798676100
START=1798696800
END=START+336*HOUR
STEP=900
FIRST=DELTA-25*HOUR
LAST=DELTA-STEP
LIMIT=START-HOUR
LOOKUP=V/"bay_reaches_20261229/station-clocks.csv"
UNITS={"uS/cm","US/CM"}
with LOOKUP.open() as f:
    CATALOG={r["site"]:r for r in csv.DictReader(f) if r["case"]=="nov19"}
GROUPS={k:"absent" if r["n"]=="0" else "reserved" if r["excluded"]=="True" else "other"
        for k,r in CATALOG.items()}
SITES=sorted(GROUPS)
MISSING=[k for k in SITES if GROUPS[k]=="absent"]


def require(ok,message):
    if not ok:
        raise ValueError(message)


require([list(GROUPS.values()).count(k) for k in ("absent","reserved","other")]==[18,8,17],
        "different station cohort")
require(all(r["duration"]=="E" and r["source"]=="cdec" for r in CATALOG.values()),"different archive")


def read(path):
    return json.loads(path.read_bytes())


def save(path,data):
    with path.open("x",encoding="utf8") as f:
        json.dump(data,f,sort_keys=True,allow_nan=False,indent=2)
        f.write("\n")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return math.ceil(time.time())


def download(url,path):
    for attempt in range(2):
        try:
            with urllib.request.urlopen(url,timeout=16) as response:
                raw=response.read(4_000_001)
                require(0<len(raw)<=4_000_000,"overlong response")
                meta=dict(url=url,sha256=digest(raw),acquired=now(),
                          modified=response.headers.get("Last-Modified"))
            with path.open("xb") as out:
                out.write(gzip.compress(raw,mtime=0))
            return raw,meta
        except (TimeoutError,urllib.error.URLError):
            if attempt:
                raise
            time.sleep(1.)
    raise ValueError("download failed")


def station(site):
    return "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="+site


def location(raw):
    text=re.sub(r"\s+"," ",re.sub("<[^>]*>"," ",raw.decode("latin1")))
    lat=re.search(r"Latitude\s+(-?\d+\.\d+)",text)
    lon=re.search(r"Longitude\s+(-?\d+\.\d+)",text)
    require(lat and lon,"missing coordinates")
    return [float(lon[1]),float(lat[1])],bool(re.search(r"\b100 \( event \)",text))


def geography(folder):
    folder.mkdir(mode=0o700,exist_ok=False)
    report={}
    for site in SITES:
        try:
            raw,receipt=download(station(site),folder/(site+".html.gz"))
            coordinates,sensor=location(raw)
            report[site]=dict(source=receipt,coordinates=coordinates,sensor=sensor)
        except (OSError,ValueError) as e:
            report[site]=dict(url=station(site),unavailable=type(e).__name__)
    at=now()
    require(at<START,"late coordinates")
    save(folder/"metadata.json",dict(sites=report,saved=at,contracts=sha(LOOKUP)))


def confirmed(folder):
    data=read(folder/"metadata.json")
    require(data["saved"]<START and data["contracts"]==sha(LOOKUP) and
            sorted(data["sites"])==SITES,"changed contracts")
    valid={}
    for site,row in data["sites"].items():
        if "source" not in row:
            continue
        raw=gzip.decompress((folder/(site+".html.gz")).read_bytes())
        coordinates,sensor=location(raw)
        receipt=row["source"]
        require(digest(raw)==receipt["sha256"] and receipt["url"]==station(site) and
                coordinates==row["coordinates"] and sensor==row["sensor"] and
                receipt["acquired"]<=data["saved"],"changed station")
        if sensor:
            valid[site]=coordinates
    return valid


def source(site,a,b):
    return (f"{cdec.BASE}?Stations={site}&SensorNums=100&dur_code=E"
            f"&Start={cdec.day(a)}&End={cdec.end_day(b)}")


def database(path,a,b):
    """Read a detached store snapshot only. Disallow silently ignoring a live WAL."""
    require(path.is_file() and not Path(str(path)+"-wal").exists(),"need a detached store")
    before=sha(path)
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        rows=db.execute("""
          SELECT s.site,s.unit,o.t,o.value,o.qualifier,o.fetched_at
          FROM series s JOIN obs o ON s.id=o.series_id
          WHERE s.source='cdec' AND s.parameter='specific_conductance'
              AND o.t BETWEEN ? AND ?
          ORDER BY s.site,o.t""",(a,b)).fetchall()
    finally:
        db.close()
    require(sha(path)==before,"store changed during capture")
    return [row for row in rows if row[0] in SITES and row[0] not in MISSING],before


def collect(folder,db=None,*,prior=False):
    requested=int(time.time())
    a,b=(FIRST,LIMIT) if prior else (START+STEP,min(END,requested))
    require(a<=b and (not prior or LIMIT<=requested<START),"wrong collection window")
    folder.mkdir(mode=0o700,exist_ok=False)
    held=None
    if db is not None:
        stored,checksum=database(db,a,b)
        if prior:
            require(sorted(set(r[0] for r in stored))==sorted(set(SITES)-set(MISSING)),
                    "wrong donor cohort")
        save(folder/"store.json",stored)
        held=dict(snapshot=checksum,rows=len(stored),saved=sha(folder/"store.json"),read_at=now())
    elif prior:
        raise ValueError("missing initial store")
    sources={}
    for k in MISSING:
        url=source(k,a,b)
        try:
            payload,stamp=download(url,folder/(k+".json.gz"))
            require(isinstance(json.loads(payload),list),"invalid station response")
            sources[k]=stamp
        except (OSError,ValueError) as e:
            sources[k]=dict(url=url,unavailable=type(e).__name__)
    at=now()
    require(not prior or at<START,"missed collection time")
    save(folder/"sources.json",dict(prior=prior,first=a,last=b,saved_at=at,requested=requested,
         network=sources,store=held,source_code=sha(Path(__file__))))
    snapshot(folder)


def snapshot(folder):
    info=read(folder/"sources.json")
    a,b,at=info["first"],info["last"],info["saved_at"]
    require(at<=now() and b<=info["requested"]<=at and
            info["source_code"]==sha(Path(__file__)) and sorted(info["network"])==MISSING,
            "invalid vintage")
    if info["prior"]:
        require(a==FIRST and b==LIMIT and at<START and info["store"],"not a genuine prior")
    else:
        require(a==START+STEP and b<=END,"invalid verification")
    sites={k:{} for k in SITES}
    invalid={k:set() for k in SITES}

    def accept(site,t,value,unit,flag,when):
        require(site in sites and a<=t<=b,"invalid station or time")
        if t in sites[site] or t in invalid[site]:
            sites[site].pop(t,None)
            invalid[site].add(t)
            return
        if (t%STEP or when is None or not t<=when<=at or (flag or "").strip()
                or unit not in UNITS or value is None or not math.isfinite(value)
                or not 1.<=value<=60000.):
            invalid[site].add(t)
            return
        sites[site][t]=(float(value),when)

    if info["store"]:
        record=info["store"]
        require(sha(folder/"store.json")==record["saved"] and record["read_at"]<=at,"changed store")
        for site,unit,t,value,flag,when in read(folder/"store.json"):
            require(site not in MISSING,"incorrect cohort")
            accept(site,t,value,unit,flag,when)
    for k,row in info["network"].items():
        require(row["url"]==source(k,a,b),"wrong URL")
        if "unavailable" in row:
            continue
        raw=gzip.decompress((folder/(k+".json.gz")).read_bytes())
        require(digest(raw)==row["sha256"] and b<=row["acquired"]<=at,"changed downloads")
        for r in json.loads(raw):
            t=cdec.to_utc(r["date"])
            if not a<=t<=b:
                continue
            require(r["stationId"]==k and r["durCode"]=="E" and r["SENSOR_NUM"]==100,
                    "different station or series")
            flag=r.get("dataFlag") if (r.get("obsDate") and cdec.to_utc(r["obsDate"])==t) else "time"
            accept(k,t,r["value"],r["units"],flag,row["acquired"])
    return info,sites,invalid


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--metadata",action="store_true")
    p.add_argument("--prior",action="store_true")
    p.add_argument("--store",type=Path)
    arg=p.parse_args()
    if arg.metadata:
        geography(arg.folder)
    else:
        collect(arg.folder,arg.store,prior=arg.prior)
