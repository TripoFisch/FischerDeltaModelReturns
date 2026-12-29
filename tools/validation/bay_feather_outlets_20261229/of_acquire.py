"""Feather River release and water quality acquisition, small calendar subsets."""

import itertools
import json
import sys
from collections import Counter

from of_fetch import CACHE, FORM, fetch, spec

WINDOWS = ("05-12", "06-08", "07-05", "08-01")
FEEDS = {"H": ("TFB,TAB", "20,46,272,15"), "E": ("WQ4,WQ5,ORF", "25,61,20")}
GOALS = (2023, 2024, 2026)
STATIONS = ("TFB", "ORF", "WQ4", "WQ5", "TAB", "TMT")


def sites():
    area = {
        "loc_chk": "on",
        "lon1": "121.40",
        "lon2": "121.72",
        "lat1": "39.35",
        "lat2": "39.60",
    }
    yield "search", FORM, 850000
    yield "bbox", spec("staSearch", area), 800000
    for sensor in (25, 20, 85):
        yield (
            "sensor-" + str(sensor),
            spec("staSearch", area | {"sensor_chk": "on", "sensor": sensor}),
            800000,
        )
    for code in STATIONS:
        yield "station-" + code.lower(), spec("staMeta", {"station_id": code}), 550000


def sources(y):
    assert y in GOALS
    for a, b in itertools.pairwise(WINDOWS):
        for d, (stations, signals) in FEEDS.items():
            url = spec(
                "req/JSONDataServlet",
                {
                    "Stations": stations,
                    "SensorNums": signals,
                    "dur_code": d,
                    "Start": f"{y}-{a}",
                    "End": f"{y}-{b}",
                },
            )
            yield f"branch-{y}-{a}-{d.lower()}", url, 12000000


def obtain(y, pilot=False):
    for i, (key, url, limit) in enumerate(sources(y)):
        if pilot and i >= 2:
            break
        receipt = fetch(key, url, limit)
        rows = json.loads((CACHE / (key + ".bin")).read_bytes())
        assert isinstance(rows, list)
        print(
            key,
            receipt["bytes"],
            Counter(
                (r["stationId"], r["SENSOR_NUM"], r["durCode"], r["units"])
                for r in rows
            ),
            flush=True,
        )


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "sites":
        for request in sites():
            fetch(*request)
    elif mode == "pilot":
        obtain(2023, True)
    elif mode == "dev":
        for y in GOALS[:2]:
            obtain(y)
    elif mode == "transfer":
        from of_lock import selected

        selected()
        obtain(2026)
    else:
        raise ValueError("choose one calendar")
