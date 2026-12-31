"""Bounded read-only metadata requests, using only public NOAA and California DWR APIs."""
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import json
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request,urlopen

API="https://api.tidesandcurrents.noaa.gov/"
DWR="https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_SingleBeam_Bathymetry/FeatureServer"
RAD=.01
LON,LAT=-122.12525177001953,38.034629821777344


def sample(path,url,limit=500000):
    if not path.exists():
        time.sleep(.7)
        request=Request(url,headers={"Accept-Encoding":"identity","User-Agent":"SturgeonResearch/2.1"})
        with urlopen(request,timeout=45) as r:
            raw=r.read(limit+1)
        if len(raw)>limit:
            raise ValueError("metadata bound exceeded")
        data=json.loads(raw)
        if "error" in data:
            raise ValueError(str(data["error"])[:160])
        with path.open("xb") as f:
            f.write(raw)
    raw=path.read_bytes()
    return dict(url=url,sha256=sha256(raw).hexdigest(),bytes=len(raw),
                retrieved_utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat())


def params():
    bbox=",".join(str(v) for v in (LON-RAD,LAT-RAD,LON+RAD,LAT+RAD))
    return dict(f="json",geometry=bbox,geometryType="esriGeometryEnvelope",
                inSR=4326,spatialRel="esriSpatialRelIntersects",outSR=4326)


def header(day):
    return API+"api/prod/datagetter?"+urlencode(dict(product="currents_header",
           station="s06010",begin_date=day,end_date=day,time_zone="gmt",format="json",
           units="metric",application="SturgeonBay"))


def catalog():
    yield "datums",API+"mdapi/prod/webapi/stations/9415102/datums.json?units=metric"
    yield "header_june",header("20260620")
    yield "header_dec",header("20261215")
    yield "header_sep_bin",header("20260918").replace("format=json","format=json&bin=16")
    for layer in (3,11):
        root=DWR+"/"+str(layer)
        yield f"layer{layer}",root+"?f=json"
        yield f"count{layer}",root+"/query?"+urlencode(dict(params(),returnCountOnly="true"))
        yield f"first{layer}",root+"/query?"+urlencode(dict(params(),outFields="*",resultRecordCount=3))


if __name__=="__main__":
    folder=Path(sys.argv[1])
    report={}
    for key,url in catalog():
        try:
            report[key]=sample(folder/(key+".json"),url)
            print(key,report[key]["bytes"],flush=True)
        except (ValueError,KeyError,OSError) as error:
            print(key,type(error).__name__,str(error)[:160],flush=True)
    with (folder/"catalog.json").open("x") as f:
        json.dump(report,f,indent=2)
