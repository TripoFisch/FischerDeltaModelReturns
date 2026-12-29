"""Public Rio Vista temperature sensor cards and two 2026 summer issue windows only."""
from datetime import datetime
from pathlib import Path
import hashlib
import json
import os
from urllib.parse import urlencode
from urllib.request import urlopen

OUT=Path(os.environ["MC"])
BASE="https://cdec.water.ca.gov/dynamicapp/"
ledger={}


def pull(name,url):
    p=OUT/name
    if not p.exists():
        with urlopen(url,timeout=35) as response:
            raw=response.read(3000000)
            assert len(raw)<3000000
        if name.endswith(".json"):
            assert isinstance(json.loads(raw),list)
        p.write_bytes(raw)
    raw=p.read_bytes()
    ledger[name]=dict(url=url,sha256=hashlib.sha256(raw).hexdigest())
    return raw


def main():
    for code in ("RVB","RIV"):
        pull(code+"-card.html",BASE+"staMeta?station_id="+code)
        for sensor,freq in ([(25,"E"),(25,"H"),(25,"D"),(146,"D")] if code=="RVB" else [(25,"H")]):
            q=dict(Stations=code,SensorNums=sensor,dur_code=freq,
                   Start="2026-08-05T01:00",End="2026-09-17T01:00")
            raw=pull(f"{code}-{sensor}-{freq}.json",BASE+"req/JSONDataServlet?"+urlencode(q))
            rows=json.loads(raw)
            print(code,freq,len(rows),rows[:1])
    (OUT/"temperature-sources.json").write_text(json.dumps(ledger,indent=1))


if __name__=="__main__":
    main()
