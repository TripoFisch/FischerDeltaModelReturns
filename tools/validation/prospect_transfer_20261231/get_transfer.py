"""Fetch only the three named, previously open transfer periods at the ten registered gauges."""
from pathlib import Path
import json
import sys
from urllib.parse import urlencode
from urllib.request import urlopen
import time

from get_meter import ROOT,sha

STARTS = {"08-19":("2026-08-19","2026-09-02"),"10-18":("2026-10-18","2026-11-01"),
          "11-19":("2026-11-19","2026-12-03")}
GROUPS = dict(fork=("SUT","SSS"),down=("MIR","RYF","SGG"),main=("FPT","SDC","GES"),other=("DLC","GSS"))
ADDED = ("GSS","DLC")


def requests():
    for station in ADDED:
        yield station+".html",ROOT+"staMeta?station_id="+station
    for date,(start,end) in STARTS.items():
        for group,sites in GROUPS.items():
            params = dict(Stations=",".join(sites),SensorNums="1,20,21",dur_code="E",Start=start,End=end)
            yield date+"-"+group+".json",ROOT+"req/JSONDataServlet?"+urlencode(params)


def fetch(root):
    root.mkdir(mode=0o700,exist_ok=True)
    for name,url in requests():
        dest = root/name
        if not dest.exists():
            with urlopen(url,timeout=55) as stream:
                data = stream.read()
            if name.endswith(".json"):
                assert set(r["stationId"] for r in json.loads(data))==set(GROUPS[name[6:-5]])
            else:
                assert name[:3] in data.decode()
            with dest.open("xb") as stream:
                stream.write(data)
            time.sleep(1.)
        print(name,sha(dest)[:12],flush=True)


if __name__=="__main__":
    fetch(Path(sys.argv[1]))
