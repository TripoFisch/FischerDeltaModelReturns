"""Separate state-issued archive experiment on standardized and seasonal clocks."""

from datetime import datetime, timedelta
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from time import sleep
import json
import sys

import numpy as np

from comparison216 import ZONES
from state216 import dates, file, URL
from history216 import response
from sources216 import CACHE, HERE, YEARS, read, digest, report
from banks216 import inputs


def windows():
    for day, t in sorted(dates().items()):
        before = (t - timedelta(days=3)).date()
        assert before.year == t.year and t.year in YEARS and t.month <= 5
        url = URL + urlencode(
            dict(Stations="YBY", SensorNums=1, dur_code="E", Start=str(before), End=day)
        )
        yield day, t, url, CACHE / ("river-" + day + ".json")


def acquire():
    for day, t, url, path in windows():
        if path.exists():
            continue
        try:
            with urlopen(
                Request(url, headers={"User-Agent": "Sturgeon educational hydrology"}),
                timeout=16,
            ) as r:
                assert url == r.url
                raw = r.read(350000)
            assert len(raw) < 350000
            items = json.loads(raw)
            assert isinstance(items, list)
            print(day, len(items), flush=True)
            with path.open("xb") as f:
                f.write(raw)
            sleep(0.85)
        except (OSError, AssertionError, ValueError) as e:
            print(day, type(e).__name__, getattr(e, "code", None), flush=True)
            if getattr(e, "code", None) == 429:
                return


def calculate(t, h, raw, zone):
    points = {}
    ignored = 0
    for r in raw:
        assert r["stationId"] == "YBY" and r["SENSOR_NUM"] == 1 and r["durCode"] == "E"
        assert r["units"] == "FEET" and r["sensorType"] == "RIV STG"
        when = datetime.strptime(r["obsDate"], "%Y-%m-%d %H:%M").replace(tzinfo=zone)
        dt = (when - t).total_seconds()
        if not -72 * 3600 <= dt < 0:
            continue
        if r["value"] is None or float(r["value"]) < -100 or r["dataFlag"].strip():
            ignored += 1
            continue
        value = float(r["value"])
        assert dt not in points or points[dt] == value
        points[dt] = value
    if not points:
        return {"support": {"available": False, "n": 0}}
    sec = np.array(sorted(points))
    z = np.array([points[q] * 0.3048 for q in sec])
    reference = read(HERE / "reference.json")["forward"]["usgs"]["converted_m"]
    gap = float(np.diff(np.r_[-72 * 3600.0, sec, 0.0]).max())
    result = {
        "support": dict(
            available=gap <= 1800, n=len(sec), excluded=ignored, max_gap_seconds=gap
        )
    }
    if gap <= 1800:
        observed = np.r_[z + reference, h]
        result.update(
            change_m=h - observed[0], levels_m=response(np.r_[sec, 0.0], observed)
        )
    return result


def run():
    support = inputs()
    receipt = {}
    fed = read(HERE / "memory.json")["dates"]
    modes = {k: {} for k in ZONES}
    for day, t, url, path in windows():
        first = file(day, "E")
        if not path.exists():
            receipt[day] = dict(url=url, available=False)
            continue
        raw = read(path) + read(first)
        receipt[day] = dict(
            url=url, available=True, previous_sha=digest(path), day_sha=digest(first)
        )
        for k, v in ZONES.items():
            case = modes[k][day] = calculate(t, support[day]["stage"], raw, v)
            if case["support"]["available"] and fed[day]["support"]["available"]:
                case["paired_delta_m"] = {
                    a: b - fed[day]["levels_m"][a] for a, b in case["levels_m"].items()
                }
    return dict(source=receipt, methods=modes)


if __name__ == "__main__":
    if "fetch" in sys.argv:
        acquire()
    else:
        d = run()
        for k, study in d["methods"].items():
            print(k, [x for x, v in study.items() if not v["support"]["available"]])
        report(d, "statememory")
