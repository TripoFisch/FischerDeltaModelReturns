"""Inventory public NOAA station metadata only. No level values are read."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import time
from urllib.request import urlopen

BASE = "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations.json?type="


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path,data):
    with path.open("x") as f:
        json.dump(data,f,allow_nan=False,indent=2,sort_keys=True)
        f.write("\n")


def metadata(folder,kind):
    path=folder/(kind+".json")
    stamp=folder/(kind+".source")
    url=BASE+kind
    if not stamp.exists():
        with urlopen(url,timeout=25) as response:
            data=response.read(16_000_001)
        if len(data)>16_000_000 or not json.loads(data).get("stations"):
            raise ValueError("station metadata unavailable")
        with path.open("xb") as file:
            file.write(data)
        save(stamp,dict(url=url,sha256=digest(data),received=int(time.time())))
    proof=json.loads(stamp.read_bytes())
    raw=path.read_bytes()
    if proof["sha256"]!=digest(raw) or proof["url"]!=url:
        raise ValueError("station inventory changed")
    return json.loads(raw)["stations"]


def distance(a,b):
    u,v = math.radians(a["lat"]), math.radians(b["lat"])
    dl=math.radians(a["lng"]-b["lng"])
    return 12742*math.asin(math.sqrt(math.sin((u-v)/2)**2+math.cos(u)*math.cos(v)*math.sin(dl/2)**2))


def survey(root):
    path=root/"coastal/catalogue"
    path.mkdir(exist_ok=True,parents=True)
    measured=metadata(path,"waterlevels")
    predictions=metadata(path,"tidepredictions")
    harmonics={r["id"] for r in predictions if r.get("type") in ("R","H","Reference","Harmonic")}
    measured=[r for r in measured if 24<=r["lat"]<=50 and -126<=r["lng"]<=-66]
    items=[]
    print("stations",len(measured),"tides",len(predictions),"regular",len(harmonics),
          "codes",sorted({str(r.get("type")) for r in predictions})[:8])
    for a in measured:
        for b in measured:
            if a["id"]>=b["id"] or a["id"] not in harmonics or b["id"] not in harmonics:
                continue
            km=distance(a,b)
            if .2<=km<=30:
                items.append((round(km,3),a["id"],a["name"],b["id"],b["name"]))
    for row in sorted(items)[:40]:
        print(*row)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    survey(**vars(p.parse_args()))
