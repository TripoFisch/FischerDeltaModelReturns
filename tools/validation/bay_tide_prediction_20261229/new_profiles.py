"""Collect only the two additional NOAA weeks per instrument plus two early Bay days."""

import hashlib
import json
import time
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from urllib.error import HTTPError
from datetime import datetime, timedelta
from acquire import RAW, BASE, SITES

def window(site):
    begin = datetime.strptime(SITES[site], "%Y%m%d")
    return begin if site.startswith("NYH") else begin-timedelta(days=2)


def retrieve():
    store = Path("profiles")
    store.mkdir(exist_ok=True)
    records = {}
    for site in SITES:
        start = window(site)
        original = datetime.strptime(SITES[site], "%Y%m%d")
        groups = []
        if start < original:
            groups.append((start, original-timedelta(days=1)))
        stop = start+timedelta(days=42)
        t = original+timedelta(days=28)
        while t < stop:
            groups.append((t,min(t+timedelta(days=7),stop)-timedelta(days=1)))
            t += timedelta(days=7)
        for i, (a,b) in enumerate(groups):
            k = site+"-new"+str(i)+".json"
            path = store/k
            params = dict(product="currents",station=site,bin=0,time_zone="gmt",
                units="metric",begin_date=a.strftime("%Y%m%d"),end_date=b.strftime("%Y%m%d"),
                format="json",application="FischerDeltaNotebook")
            url = BASE+"api/prod/datagetter?"+urlencode(params)
            if not path.exists():
                with urlopen(Request(url,headers={"User-Agent":"Sturgeon public tide study"}),timeout=65) as r:
                    data = r.read(12_000_001)
                assert len(data) < 12_000_001 and "data" in json.loads(data)
                path.write_bytes(data)
                time.sleep(1.2)
            data = path.read_bytes()
            records[k] = dict(url=url, sha256=hashlib.sha256(data).hexdigest(),size=len(data))
            Path("new-profiles.json").write_text(json.dumps(records,indent=2)+"\n")
            print(k, len(data), flush=True)

if __name__ == "__main__":
    retrieve()
