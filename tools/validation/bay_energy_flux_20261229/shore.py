"""Retrieve hourly CO-OPS records. Distinguish pre-launch inputs from later diagnostics."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import urlopen
import sys

SOURCES=[("9414290","2012-06-18"),("8557380","2021-08-13"),("8557380","2021-10-12")]
URL="https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"


def download():
    where=Path("shore")
    where.mkdir(exist_ok=True)
    log={}
    book=Path("shore-receipts.json")
    if book.exists():
        log=json.loads(book.read_bytes())
    for station,date in SOURCES:
        start=dt.date.fromisoformat(date)
        for side in ["before","after"]:
            first,last=(-8,-1) if side=="before" else (0,13)
            for kind in ("hourly_height","predictions","wind"):
                fields=dict(begin_date=(start+dt.timedelta(days=first)).strftime("%Y%m%d"),
                            end_date=(start+dt.timedelta(days=last)).strftime("%Y%m%d"),
                            station=station,product=kind,time_zone="gmt",units="metric",
                            format="json",application="SturgeonResearch")
                if kind!="wind":
                    fields["datum"]="MLLW"
                if kind!="hourly_height":
                    fields["interval"]="h"
                request=URL+"?"+urlencode(fields)
                name=f"{date}-{side}-{kind}.json"
                dest=where/name
                if dest.exists():
                    assert hashlib.sha256(dest.read_bytes()).hexdigest()==log[name]["sha256"]
                    continue
                record=dict(url=request)
                for attempt in range(3):
                    try:
                        with urlopen(request,timeout=22) as response:
                            raw=response.read(3000000)
                        obj=json.loads(raw)
                        assert len(raw)<3000000
                        record.update(sha256=hashlib.sha256(raw).hexdigest(),
                                      count=len(obj.get("predictions",obj.get("data",[]))),
                                      issue=obj.get("error",None),metadata=obj.get("metadata"),
                                      fetched=dt.datetime.now(dt.timezone.utc).isoformat())
                        dest.write_bytes(raw)
                        break
                    except (OSError,ValueError) as exc:
                        if attempt==2:
                            record["issue"]=type(exc).__name__
                        time.sleep(1+attempt)
                log[name]=record
                print(name,record.get("count",0),record.get("issue"),flush=True)
                book.write_text(json.dumps(log,sort_keys=True,indent=2)+"\n")
                time.sleep(.35)
    return 0


if __name__=="__main__":
    sys.exit(download())
