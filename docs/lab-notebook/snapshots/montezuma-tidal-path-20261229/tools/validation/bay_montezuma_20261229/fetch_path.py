"""Read reference water levels only on the six existing windows."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import os
from urllib.parse import urlencode
from fetch_labels import field, receipts

out=Path(os.environ["MC"])
for mo,day in [(8,19),(9,3),(10,3),(10,18),(11,2),(11,19)]:
    last=mo==11 and day==19
    start=datetime(2026,mo,day,12 if last else 8)
    end=start+timedelta(hours=332 if last else 336)
    c=start.strftime("%b%d").lower()
    fmt="%Y%m%d %H:%M"
    q=dict(application="Sturgeon_research",station="9415102",product="water_level",
           begin_date=start.strftime(fmt),end_date=end.strftime(fmt),datum="MLLW",
           time_zone="gmt",units="english",format="json")
    f=out/(c+"-amorco.json")
    data=field(f,"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"+urlencode(q))
    if data:
        j=json.loads(data)
        print(c,len(j.get("data",[])),j.get("error",""))
    p=out/(c+"-path.json")
    delta=timedelta(hours=7 if mo<11 else 8)
    q=dict(Stations="MRZ,SSI,EMM,RVB,ANH",SensorNums="1",dur_code="E",
           Start=(start-delta).strftime("%Y-%m-%dT%H:%M"),End=(end-delta).strftime("%Y-%m-%dT%H:%M"))
    data=field(p,"https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"+urlencode(q,safe=","))
    if data:
        j=json.loads(data)
        print(c,len(j),sorted({r["stationId"] for r in j}))
(out/"path-urls.json").write_text(json.dumps(receipts,indent=2))
