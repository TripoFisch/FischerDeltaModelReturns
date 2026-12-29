"""Request identical physical intervals using civil query labels for CDEC JSON."""
from datetime import datetime, timedelta
from pathlib import Path
import json
import os
import time
import urllib.parse
import urllib.request

out=Path(os.environ["MC"])
receipts={}
for start in (datetime(2026,8,19,1),datetime(2026,9,3,1),datetime(2026,10,3,1),datetime(2026,10,18,1)):
    end=start+timedelta(days=14)
    for site in ("CSE","MSL","NSL"):
        sensors="1,20,21" if site=="NSL" else "1"
        p=out/(start.strftime("%b%d").lower()+"-"+site+"-exact.json")
        q=dict(Stations=site,SensorNums=sensors,dur_code="E",
               Start=start.strftime("%Y-%m-%dT%H:%M"),End=end.strftime("%Y-%m-%dT%H:%M"))
        u="https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"+urllib.parse.urlencode(q)
        receipts[p.name]=u
        if p.exists():
            continue
        with urllib.request.urlopen(u,timeout=30) as stream:
            raw=stream.read(1800000)
        rows=json.loads(raw)
        print(p.name,rows[0]["date"],rows[-1]["date"])
        p.write_bytes(raw)
        time.sleep(1)
(out/"corrected-inputs.json").write_text(json.dumps(receipts,indent=2))
