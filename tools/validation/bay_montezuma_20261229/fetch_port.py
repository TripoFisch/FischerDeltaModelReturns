"""Request six historic reference windows directly in UTC. No NOAA predictions."""
from datetime import datetime, timedelta
from pathlib import Path
import json
import os
import urllib.parse
import urllib.request
import time

SOURCE="https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
out=Path(os.environ["MC"])
for mo,day in [(8,19),(9,3),(10,3),(10,18),(11,2),(11,19)]:
    last=mo==11 and day==19
    start=datetime(2026,mo,day,12 if last else 8)
    end=start+timedelta(hours=332 if last else 336)
    f=out/(start.strftime("%b%d").lower()+"-port.json")
    args=dict(application="Sturgeon_research",station="9415144",product="water_level",
              begin_date=start.strftime("%Y%m%d %H:%M"),end_date=end.strftime("%Y%m%d %H:%M"),
              datum="MLLW",time_zone="gmt",units="english",format="json")
    if f.exists():
        continue
    try:
        with urllib.request.urlopen(SOURCE+"?"+urllib.parse.urlencode(args),timeout=25) as r:
            b=r.read(2000000)
        j=json.loads(b)
        if "data" in j:
            print(f.name,len(j["data"]),j["data"][0])
            f.write_bytes(b)
        else:
            print(f.name, j.get("error",{}))
    except OSError as e:
        print(f.name,str(e))
    time.sleep(1)
