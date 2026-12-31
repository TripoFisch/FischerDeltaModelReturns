"""Holdout controls at nearby connected gauges, chosen by location only."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"delta_tide_clock_20261231"))
from clock_files import DAY, SERVICE, STEP, events, noaa, save, sf, unpack

SITES={
    "MRZ":("MRZ","9415102"),
    "South Padre":("8779748","8779749"),
    "Delaware City":("8551762","8551910"),
    "Long Beach":("9410678","9410660"),
}
MONTHS=[f"2022-{i:02d}" for i in range(1,13)]


def issue(key):
    sf.require(key in MONTHS,"registered issue")
    return int(datetime.fromisoformat(key+"-01T12:00+00:00").timestamp())


def files(key,site,later):
    observed,predictor=SITES[site]
    t=issue(key)
    lo,hi=(t+STEP,t+14*DAY) if later else (t-7*DAY,t)
    products={}
    if site=="MRZ":
        a,b=[datetime.fromtimestamp(s,events.CIVIL).strftime("%Y-%m-%dT%H:%M") for s in (lo,hi)]
        q=urlencode(dict(Stations=site,SensorNums=1,dur_code="E",Start=a,End=b))
        for fmt in ("CSV","JSON"):
            yield fmt,observed,fmt,events.BASE+fmt+"DataServlet?"+q
    else:
        products["target"]=observed,"water_level"
        if not later:
            products["local"]=observed,"predictions"
    products["reference"]=predictor,("water_level" if later else "predictions")
    for name,(station,product) in products.items():
        bounds=(lo-54000,t+14*DAY+54000) if product=="predictions" else (lo,hi)
        a,b=[datetime.fromtimestamp(s,timezone.utc).strftime("%Y%m%d %H:%M") for s in bounds]
        args=dict(product=product,station=station,datum="MLLW",begin_date=a,end_date=b,
                  time_zone="gmt",units="metric",format="json",application="sturgeon")
        if product=="predictions":
            args["interval"]=15
        yield name,station,product,SERVICE+urlencode(args)


def collect(base,months,later=False):
    base=base/"coastal"
    if later:
        lock=base/"sealed/edge-lock.json"
        sf.require(sf.digest(lock)==(lock.parent/"lock.sha256").read_text().strip() and
                   sf.read(lock)["sealed"] < int(time.time()),"seal first")
    for key in months:
        for site,(identifier,_) in SITES.items():
            dest=base/("later" if later else "earlier")/key/identifier
            dest.mkdir(exist_ok=True,parents=True)
            for name,station,product,url in files(key,site,later):
                path=dest/name
                proof=dest/(name+".receipt")
                if proof.exists():
                    row=sf.read(proof)
                    sf.require(row["url"]==url and sf.digest(path)==row["sha256"],"source revision")
                    continue
                for n in range(3):
                    started=int(time.time())
                    try:
                        with urlopen(url,timeout=22) as res:
                            raw=res.read(3_000_001)
                        ended=int(time.time())
                        sf.require(0<len(raw)<3_000_001,"unexpected body")
                        rows=unpack(product,raw,station)
                        break
                    except (ValueError,KeyError,OSError):
                        if n==2:
                            raise
                        time.sleep(3**(1+n))
                with path.open("xb") as f:
                    f.write(raw)
                save(proof,dict(url=url,requested=started,received=ended,sha256=sf.digest(path),
                     site=site,station=station,format=product,records=len(rows)))
                time.sleep(1.)
        print(key,"measurements" if later else "history",flush=True)


def series(base,key,site,later=False,sealed=0):
    dest=base/"coastal"/("later" if later else "earlier")/key/SITES[site][0]
    t=issue(key)
    records,keys={},{}
    for name,station,product,url in files(key,site,later):
        file=dest/name
        receipt=dest/(name+".receipt")
        row=sf.read(receipt)
        sf.require(row["url"]==url and row["station"]==station and row["site"]==site
                   and row["received"]>=row["requested"]>=sealed and
                   row["format"]==product and sf.digest(file)==row["sha256"],"source or clock")
        keys[name]=sf.digest(receipt)
        if product in ("JSON","CSV"):
            data,_=events.series(file,row)
        else:
            rows=unpack(product,file.read_bytes(),station)
            sf.require(len(rows)==row["records"],"count")
            data=noaa(rows,product)
        if product!="predictions":
            data={k:v for k,v in data.items() if (k>t)==later}
        records[name]=data
    if site=="MRZ":
        a,b=records["CSV"],records["JSON"]
        records["target"]={k:v*.3048 for k,v in a.items() if k in b and abs(v-b[k])<=.0001}
    return records,keys


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("months",choices=MONTHS,nargs="+")
    p.add_argument("--later",action="store_true")
    collect(**vars(p.parse_args()))
