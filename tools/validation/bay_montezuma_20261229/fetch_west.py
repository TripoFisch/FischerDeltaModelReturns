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
    delta=timedelta(hours=7 if mo<11 else 8)
    for freq in ("E","H"):
        for label,n,k in (("stage","GZL,HUN,BDL,MAL",1),("support","BDL",100)):
            p=out/(c+"-west-"+freq+"-"+label+".json")
            q=dict(Stations=n,SensorNums=str(k),dur_code=freq,Start=(start-delta).strftime("%Y-%m-%dT%H:%M"),
                   End=(end-delta).strftime("%Y-%m-%dT%H:%M"))
            data=field(p,"https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"+urlencode(q,safe=","))
            if data:
                j=json.loads(data)
                print(c,label,freq,len(j),sorted({r["stationId"] for r in j}))
(out/"west-urls.json").write_text(json.dumps(receipts,indent=2))
