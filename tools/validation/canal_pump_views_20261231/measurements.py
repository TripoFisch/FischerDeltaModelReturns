"""Retain only preregistered, historical CDEC pump observations for this replay."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import time
import urllib.request

from fdmr_adapters import cdec

FIRST = cdec.to_utc("2026-12-24 08:00")
LAST = cdec.to_utc("2026-12-30 16:00")
SITES = {"HRO":(-121.623,37.798), "TRP":(-121.585,37.800)}
SENSORS = {100:"ec",146:"temperature"}


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path,data):
    with path.open("x",encoding="utf8") as f:
        json.dump(data,f,sort_keys=True,indent=2,allow_nan=False)
        f.write("\n")


def get(url):
    with urllib.request.urlopen(url,timeout=30) as response:
        raw = response.read(2_000_001)
        meta = dict(url=url, source_modified=response.headers.get("Last-Modified"),
                    acquired=int(time.time()),sha256=digest(raw))
    check(0<len(raw)<=2_000_000,"bad data length")
    return raw,meta


def capture(destination):
    destination.mkdir(mode=0o700,exist_ok=False)
    info = {}
    for site in SITES:
        header, geo = get("https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="+site)
        check(all(f"{v:.6f}".encode() in header for v in SITES[site]), "station coordinates")
        with (destination/(site+".html.gz")).open("xb") as out:
            out.write(gzip.compress(header,mtime=0))
        url = (f"{cdec.BASE}?Stations={site}&SensorNums=100,146&dur_code=H"
               "&Start=2026-12-24&End=2026-12-31")
        data,product = get(url)
        rows = json.loads(data)
        chosen = []
        for row in rows:
            t = cdec.to_utc(row["date"])
            if not FIRST<=t<=LAST:
                continue
            check(row["stationId"]==site and row["durCode"]=="H"
                  and row["SENSOR_NUM"] in SENSORS,"wrong series")
            chosen.append(row)
        saved = destination/(site+".json")
        save(saved,chosen)
        counts = Counter((r["SENSOR_NUM"],r.get("units"),r.get("dataFlag")) for r in chosen)
        print(site,len(chosen),counts)
        info[site] = dict(header=geo,hourly=product,saved=digest(saved.read_bytes()),rows=len(chosen))
    save(destination/"source.json",dict(start=FIRST,end=LAST,sources=info,
                                       code=digest(Path(__file__).read_bytes())))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("new_directory",type=Path)
    capture(p.parse_args().new_directory)
