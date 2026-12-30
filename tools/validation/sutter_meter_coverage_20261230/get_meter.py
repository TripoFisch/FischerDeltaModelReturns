"""Retrieve the paired state publications on the three registered clocks only."""
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = "https://cdec.water.ca.gov/dynamicapp/"
DATES = {"sep03": ("2026-09-03", "2026-09-17"), "oct03": ("2026-10-03", "2026-10-17"),
         "nov02": ("2026-11-02", "2026-11-16")}
SITES = ("SUT", "SSS")


def requests():
    for site in SITES:
        yield site + ".html", ROOT + "staMeta?station_id=" + site
    for k, (start, end) in DATES.items():
        params = dict(Stations=",".join(SITES), SensorNums="1,20,21", dur_code="E", Start=start, End=end)
        yield k + ".json", ROOT + "req/JSONDataServlet?" + urlencode(params)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def collect(dest):
    for name, url in requests():
        path = dest / name
        if not path.exists():
            with urlopen(url, timeout=55) as r:
                content = r.read()
            if name.endswith(".json"):
                data = json.loads(content)
                assert isinstance(data, list) and data
                assert set(row["stationId"] for row in data) == set(SITES)
                print(name, len(data), list(data[0]), flush=True)
            with path.open("xb") as f:
                f.write(content)
            time.sleep(1)
        print(name, sha(path), flush=True)


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
