"""Retrieve separately timed historical antecedents, never later observation labels."""

from datetime import datetime
from urllib.parse import urlencode
from marsh import CASES, clock, PACIFIC, sha
from fetch_labels import field, receipts
from sherman import SCR, save
import json


def fetch():
    folder = SCR / "previous"
    folder.mkdir(exist_ok=True)
    keys = {}
    for case in CASES:
        issue, _ = clock(case)
        fmt = lambda a: datetime.fromtimestamp(a, PACIFIC).strftime("%Y-%m-%dT%H:%M")
        for dur in ("E", "H"):
            q = dict(
                Stations="SNC,CYG",
                SensorNums="100",
                dur_code=dur,
                Start=fmt(issue - 8 * 86400),
                End=fmt(issue),
            )
            path = folder / (case + "-pre-" + dur + ".json")
            raw = field(
                path,
                "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
                + urlencode(q, safe=","),
            )
            if not raw:
                break
            data = json.loads(raw)
            assert all(
                d["stationId"] in ("SNC", "CYG")
                and d["SENSOR_NUM"] == 100
                and d["durCode"] == dur
                for d in data
            )
            keys[path.name] = dict(sha256=sha(path), count=len(data), issue=issue)
            print(case, dur, len(data), flush=True)
    save("mud-inputs.json", dict(hashes=keys, urls=receipts))


if __name__ == "__main__":
    fetch()
