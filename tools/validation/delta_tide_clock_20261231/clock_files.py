"""Clock study station panel. Request later levels only after all forecasts are fixed."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np

HERE = Path(__file__).resolve().parent
LIBRARY = HERE.parent if (HERE.parent/"delta_pressure_tide_20261231").is_dir() else Path.cwd()/"tools/validation"
EARLIER = LIBRARY/"delta_pressure_tide_20261231"
SUGAR = LIBRARY/"delta_sugar_phase_20261231"
BANDS = LIBRARY/"delta_tide_bands_20261231"
sys.path[:0] = [str(SUGAR),str(EARLIER),str(BANDS)]
import gauge_levels as events
from marine import GAUGES as PRIOR, SERVICE, save
from hindcast_data import DAY, STEP, sf

GAUGES = {**PRIOR, "Alameda":"9414750"}
SUPPLEMENT = "Amorco profiles"
OBSERVATION = {**GAUGES, "MRZ":"CDEC:MRZ", SUPPLEMENT:"9415102"}
PREDICTION = {**GAUGES, "Alameda":"9414290"}
MONTHS = [f"2023-{month:02d}" for month in range(1,13)]


def cutoff(month):
    sf.require(month in MONTHS,"registered date")
    return int(datetime.fromisoformat(month+"-01T12:00+00:00").timestamp())


def requests(month,site,verify):
    t = cutoff(month)
    lo,hi = (t+STEP,t+14*DAY) if verify else (t-7*DAY,t)
    products = [] if verify else ["predictions"]
    if site == "MRZ":
        a,b = [datetime.fromtimestamp(s,events.CIVIL).strftime("%Y-%m-%dT%H:%M") for s in (lo,hi)]
        uv = urlencode(dict(Stations=site,SensorNums=1,dur_code="E",Start=a,End=b))
        for fmt in ("JSON","CSV"):
            yield fmt, events.BASE+fmt+"DataServlet?"+uv
    else:
        products += ["water_level"]
    for product in products:
        bounds = (lo-54000,t+14*DAY+54000) if product=="predictions" else (lo,hi)
        a,b = [datetime.fromtimestamp(s,timezone.utc).strftime("%Y%m%d %H:%M") for s in bounds]
        station = PREDICTION[site] if product=="predictions" else OBSERVATION[site]
        args = dict(product=product, station=station, datum="MLLW", begin_date=a, end_date=b,
                    time_zone="gmt", units="metric", format="json", application="sturgeon")
        if product=="predictions":
            args["interval"] = 15
        yield product, SERVICE+urlencode(args)


def unpack(product,body,station):
    if product=="CSV":
        return list(csv.DictReader(StringIO(body.decode("utf-8-sig"))))
    raw = json.loads(body)
    if product=="JSON":
        sf.require(isinstance(raw,list),"event source")
        return raw
    if raw.get("error",{}).get("message","").startswith("No data was found"):
        return []
    if product=="predictions":
        return raw["predictions"]
    sf.require(raw["metadata"]["id"]==station,"NOAA station")
    return raw["data"]


def folder(base,verify,month,site):
    return base/("later" if verify else "earlier")/month/("Amorco" if site==SUPPLEMENT else GAUGES[site])


def collect(base,months,verify=False):
    if verify:
        lock = sf.read(base/"sealed/clock-lock.json")
        sf.require(time.time()>lock["sealed"] and len(lock["records"])==len(GAUGES)*len(MONTHS), "freeze first")
        sf.require(sf.digest(base/"sealed/clock-lock.json")==(base/"sealed/lock.sha256").read_text().strip(),
                   "seal hash")
    for month in months:
        for site in (list(GAUGES)+([SUPPLEMENT] if verify else [])):
            path = folder(base,verify,month,site)
            path.mkdir(exist_ok=True,parents=True)
            for product,url in requests(month,site,verify):
                station = PREDICTION[site] if product=="predictions" else OBSERVATION[site]
                data = path/product
                file = path/(product+".json")
                if file.exists():
                    row = sf.read(file)
                    sf.require(row["sha256"]==sf.digest(data) and row["url"]==url,"changed receipt")
                    continue
                if site=="Alameda" and product=="predictions":
                    shared = folder(base,False,month,"San Francisco")
                    prior = sf.read(shared/"predictions.json")
                    sf.require(prior["url"]==url and prior["sha256"]==sf.digest(shared/product),"shared tide")
                    with data.open("xb") as fp:
                        fp.write((shared/product).read_bytes())
                    save(file,dict(prior,site=site))
                    continue
                for n in range(3):
                    try:
                        start = int(time.time())
                        with urlopen(url,timeout=20) as f:
                            body = f.read(3_000_001)
                        at = int(time.time())
                        sf.require(0<len(body)<3_000_001,"unexpected size")
                        rows = unpack(product,body,station)
                        break
                    except (ValueError,KeyError,OSError):
                        if n==2:
                            raise
                        time.sleep(3**(n+1))
                with data.open("xb") as f:
                    f.write(body)
                save(file,dict(site=site,station=station,format=product,url=url,sha256=sf.digest(data),
                               requested=start,received=at,records=len(rows),verify=verify))
                time.sleep(1.)
        print(month,"later" if verify else "earlier",flush=True)


def noaa(rows,product):
    parsed = []
    for r in rows:
        t = int(datetime.fromisoformat(r["t"]).replace(tzinfo=timezone.utc).timestamp())
        try:
            value = float(r["v"])
        except (ValueError,TypeError):
            value = np.nan
        parsed.append((t,value,r))
    counts = Counter(t for t,*_ in parsed)
    out = {}
    for t,v,r in parsed:
        if counts[t]>1 or not np.isfinite(v) or v<=-9999:
            continue
        if product=="water_level" and r.get("q")!="v":
            continue
        if r.get("f") and any(x!="0" for x in r["f"].split(",")):
            continue
        sf.require(t%(STEP if product=="predictions" else 360)==0,"gauge clock")
        out[t]=v
    return out


def series(base,month,site,verify=False,sealed=0):
    path = folder(base,verify,month,site)
    values,proof = {},{}
    t = cutoff(month)
    for product,url in requests(month,site,verify):
        file = path/(product+".json")
        row = sf.read(file)
        station = PREDICTION[site] if product=="predictions" else OBSERVATION[site]
        data = path/product
        sf.require(row["url"]==url and row["format"]==product and row["site"]==site and
                   row["station"]==station and row["verify"]==verify and
                   sf.digest(data)==row["sha256"],"bad receipt")
        sf.require(row["received"]>=row["requested"]>=sealed,"receipt time")
        if product in ("CSV","JSON"):
            values[product],_ = events.series(data,row)
        else:
            rows = unpack(product,data.read_bytes(),station)
            sf.require(len(rows)==row["records"],"count mismatch")
            values[product]=noaa(rows,product)
        proof[product] = sf.digest(file)
    if site=="MRZ":
        a,b = values["JSON"],values["CSV"]
        water = {k:v*.3048 for k,v in a.items() if k in b and abs(v-b[k])<=.0001}
    else:
        water = values["water_level"]
    return {k:v for k,v in water.items() if (k>t)==verify},values.get("predictions"),proof


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("months",nargs="+",choices=MONTHS)
    p.add_argument("--verify",action="store_true")
    collect(**vars(p.parse_args()))
