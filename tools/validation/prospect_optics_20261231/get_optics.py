"""Retrieve only complete inner calendar days in the six authorized development windows."""
from datetime import date, datetime, timedelta
from pathlib import Path
import json
import sys
from urllib.parse import urlencode
from urllib.request import urlopen
import time

from get_meter import ROOT, sha

SITES = ("MIR", "RYF")
CLOCKS = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")


def requests():
    for k in CLOCKS:
        first = date.fromisoformat("2026-" + k)
        # Date-only CDEC calls can include the entire final day.
        params = dict(Stations=",".join(SITES), SensorNums="221,100", dur_code="E",
                      Start=(first + timedelta(days=1)).isoformat(),
                      End=(first + timedelta(days=13)).isoformat())
        yield k, ROOT+"req/JSONDataServlet?"+urlencode(params)


def get(dest):
    dest.mkdir(mode=0o700, exist_ok=True)
    for day,url in requests():
        f = dest/(day+".json")
        if not f.exists():
            with urlopen(url,timeout=55) as stream:
                data = stream.read()
            rows = json.loads(data)
            assert isinstance(rows,list)
            assert set(r["stationId"] for r in rows) <= set(SITES)
            start = date.fromisoformat("2026-"+day)
            for r in rows:
                delta = (datetime.strptime(r["date"],"%Y-%m-%d %H:%M").date()-start).days
                assert 1<=delta<=13 or (delta==0 and r["date"].split()[1].startswith("23:"))
            with f.open("xb") as stream:
                stream.write(data)
            time.sleep(1.)
        rows = json.loads(f.read_bytes())
        print(day,len(rows),sorted(set(r["units"] for r in rows)),sha(f)[:12],flush=True)


if __name__=="__main__":
    get(Path(sys.argv[1]))
