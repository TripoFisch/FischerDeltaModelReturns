"""Public CDEC historical water temperature only. No credential or private request."""

import gzip
import hashlib
import json
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GROUPS = [
    ("E", "FPT,LIS,MOK"),
    ("E", "RRI,MAL,RVB"),
    ("E", "BDL,HOL,OH4"),
    ("E", "TRN"),
    ("H", "VER,MRZ"),
]


def batches(year):
    for duration, names in GROUPS:
        day = date(year, 1, 1)
        end = date(year, 12, 4)
        span = timedelta(days=30 if duration == "E" and "," in names else 86)
        while day < end:
            stop = min(day + span, end)
            query = {
                "Stations": names,
                "SensorNums": 25,
                "dur_code": duration,
                "Start": day.isoformat(),
                "End": stop.isoformat(),
            }
            src = (
                "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
                + urlencode(query, safe=",")
            )
            yield (
                day.isoformat() + "-" + names.split(",")[0],
                src,
                names.split(","),
                duration,
            )
            day = stop


def get(year):
    d = Path("input") / str(year)
    d.mkdir(exist_ok=True)
    for key, url, codes, duration in batches(year):
        file = d / (key + ".json.gz")
        if file.is_file():
            continue
        for delay in (2, 7, 20):
            time.sleep(delay)
            try:
                with urlopen(
                    Request(
                        url,
                        headers={
                            "User-Agent": "Sturgeon/2.1.3 water-temperature research"
                        },
                    ),
                    timeout=65,
                ) as resp:
                    raw = resp.read(6000000)
                records = json.loads(raw)
                assert isinstance(records, list) and all(
                    r["stationId"] in codes
                    and r["durCode"] == duration
                    and int(r["SENSOR_NUM"]) == 25
                    for r in records
                )
            except (ValueError, OSError, AssertionError, KeyError) as exc:
                print(key, type(exc).__name__, flush=True)
                continue
            file.write_bytes(gzip.compress(raw, compresslevel=3, mtime=0))
            print(key, len(records), hashlib.sha256(raw).hexdigest(), flush=True)
            break
        else:
            raise RuntimeError(key)


if __name__ == "__main__":
    for target in (2024, 2025):
        get(target)
