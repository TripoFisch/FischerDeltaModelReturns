"""Retrieve the alternate code in six previously registered windows. No other sites."""
import csv
from datetime import datetime,timedelta,timezone
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
from fetch_labels import receipts,field

OUT=Path(os.environ["MC"])
HERE=Path(__file__).resolve().parent
ZONE=ZoneInfo("America/Los_Angeles")
with (HERE.parent/"bay_reaches_20261229/station-clocks.csv").open(newline="") as f:
    labels=[r["site"] for r in csv.DictReader(f) if r["case"]=="nov19"]
assert len(labels)==len(set(labels))==43 and "BDL" in labels
labels.remove("BDL")
queries=[["BDL"]]+[labels[i:i+6] for i in range(0,42,6)]
for group,sites in enumerate(queries):
    for mo,day in ((8,19),(9,3),(10,3),(10,18),(11,2),(11,19)):
        short=mo==11 and day==19
        issue=datetime(2026,mo,day,12 if short else 8,tzinfo=timezone.utc)
        end=issue+timedelta(hours=332 if short else 336)
        start=issue-timedelta(hours=24 if group==0 else 0)
        c=issue.strftime("%b%d").lower()
        for freq in ("E","H"):
            q=dict(Stations=",".join(sites),SensorNums=324,dur_code=freq,
                   Start=start.astimezone(ZONE).strftime("%Y-%m-%dT%H:%M"),
                   End=end.astimezone(ZONE).strftime("%Y-%m-%dT%H:%M"))
            target=OUT/f"{c}-324-{group}-{freq}.json"
            data=field(target,"https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"+urlencode(q,safe=","))
            if data:
                rows=json.loads(data)
                print(c,group,freq,len(rows),sorted({r["stationId"] for r in rows}),flush=True)
                assert all(r["stationId"] in sites and r["SENSOR_NUM"]==324 for r in rows)
(OUT/"requests-324.json").write_text(json.dumps(receipts,indent=2))
