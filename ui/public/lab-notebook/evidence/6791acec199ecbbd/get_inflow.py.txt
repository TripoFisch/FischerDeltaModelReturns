"""Download the selected public pages without changing a previously archived response."""
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

from get_meter import DATES, ROOT, sha

STATIONS = ("FPT", "SDC", "GES")


def sources():
    for site in STATIONS:
        yield site + ".html", ROOT + "staMeta?station_id=" + site
    for label, (start, end) in DATES.items():
        params = dict(Stations=",".join(STATIONS), SensorNums="1,20,21", dur_code="E", Start=start, End=end)
        yield label+".json", ROOT+"req/JSONDataServlet?"+urlencode(params)


def fetch(folder):
    folder.mkdir(mode=0o700, exist_ok=True)
    for filename, url in sources():
        target = folder/filename
        if target.exists():
            continue
        with urlopen(url, timeout=55) as stream:
            blob = stream.read()
        if filename.endswith(".json"):
            rows = json.loads(blob)
            assert isinstance(rows,list) and rows
            assert set(r["stationId"] for r in rows).issubset(STATIONS)
        else:
            assert filename[:3] in blob.decode()
        with target.open("xb") as f:
            f.write(blob)
        print(filename,sha(target),flush=True)
        time.sleep(1.)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
