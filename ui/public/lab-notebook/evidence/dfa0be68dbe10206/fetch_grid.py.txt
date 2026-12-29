"""Dated NOAA static mesh request, guarded against time-variable fields."""
from datetime import UTC,datetime
from pathlib import Path
from hashlib import sha256
from urllib.request import HTTPRedirectHandler,Request,build_opener
from urllib.error import HTTPError
from xml.etree import ElementTree
import json
import os
import re
import sys
import time

SH=Path(os.environ["SHELF"])
WORK=Path(os.environ["ST"])
RAW=WORK/"raw"
FILE=Path("mesh-requests.json")
PREFIX="model-sfbofs-files/2021/01/"
CYCLE="20210105.t09z.nc"
TARGET=PREFIX+"nos.sfbofs.fields.n000."+CYCLE
BASE="https://www.ncei.noaa.gov/thredds/dodsC/"+TARGET
NAMES=("x","y","lon","lat","h","art1","nv")
LIMIT=12_000_000


def catalog():
    receive=json.loads((SH/"ncei.json").read_bytes())["sources"]["tds-01"]
    raw=(Path(os.environ["RESEARCH"])/"build"/"shelf"/"ofs"/"tds-01").read_bytes()
    assert len(raw)==receive["bytes"] and sha256(raw).hexdigest()==receive["sha256"]
    rows=[node.attrib["urlPath"] for node in ElementTree.fromstring(raw).findall(".//{*}dataset") if "urlPath" in node.attrib]
    choices=[path for path in rows if path.endswith(CYCLE)]
    forecasts=[p for p in choices if re.search(r"\.fields\.f\d{3}\.",p)]
    assert not forecasts and choices.count(TARGET)==1
    assert PREFIX+"nos.sfbofs.stations.forecast."+CYCLE in choices
    return {"catalogue":receive,"selected_cycle":sorted(choices),"spatial_forecasts":forecasts,
            "all_month_spatial_forecasts":len([p for p in rows if ".fields.f" in p]),"target":TARGET}


class Static(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        raise ValueError("reject redirect")


def request(key,ext,cap):
    log=json.loads(FILE.read_bytes())
    assert log["source"]==catalog()
    ledger=log["responses"]
    assert key not in ledger
    assert all(not v.get("failure") for v in ledger.values())
    assert sum(row["bytes"] for row in ledger.values())+cap+1<=LIMIT
    assert ext in (".dds",".das",".dods?"+",".join(NAMES))
    path=RAW/key
    assert not path.exists()
    stamp={"url":BASE+ext,"utc":datetime.now(UTC).isoformat(),"bytes":cap+1,"limit":cap}
    ledger[key]=stamp
    FILE.write_text(json.dumps(log,indent=2,sort_keys=True)+"\n")
    try:
        req=Request(BASE+ext,headers={"User-Agent":"Sturgeon static Bay mesh study"})
        with build_opener(Static).open(req,timeout=100) as response:
            stamp["status"]=response.status
            if int(response.headers.get("Content-Length") or 0)>cap:raise ValueError("oversize")
            body=response.read(cap+1)
            if not body or len(body)>cap or body.lstrip().startswith(b"<"):raise ValueError("invalid response")
            stamp.update(bytes=len(body),sha256=sha256(body).hexdigest(),content_type=response.headers.get("Content-Type"))
            path.write_bytes(body)
    except (OSError,ValueError) as exc:
        if isinstance(exc,HTTPError):stamp.update(status=exc.code)
        stamp["failure"]=str(exc)[:200]
    FILE.write_text(json.dumps(log,indent=2,sort_keys=True)+"\n")
    print(key,stamp.get("status"),stamp["bytes"],stamp.get("failure"),flush=True)
    if "failure" in stamp:raise RuntimeError("stopped acquisition")
    time.sleep(3)


def main():
    arg=sys.argv[1]
    if arg=="headers":
        assert not FILE.exists()
        FILE.write_text(json.dumps({"source":catalog(),"responses":{},"limit":LIMIT},indent=2,sort_keys=True)+"\n")
        request("types",".dds",180000)
        declarations=(RAW/"types").read_text()
        for name in NAMES:
            [s]=[row.strip() for row in declarations.splitlines() if re.search(r"\b"+name+r"\[",row)]
            assert "time" not in s
            print(s)
        request("units",".das",480000)
    elif arg=="data":
        assert (RAW/"types").exists() and (RAW/"units").exists()
        request("geometry",".dods?"+",".join(NAMES),6500000)
    else:raise ValueError(arg)


if __name__=="__main__":main()
