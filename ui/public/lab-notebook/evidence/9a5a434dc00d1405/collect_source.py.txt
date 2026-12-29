"""CDEC public water data only. Do not re-fetch held back data during replay."""

import gzip
import hashlib
import json
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ["RESEARCH"])
CACHE = ROOT / "build" / "thermal-source"
RAW = CACHE / "raw"
BASE = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet"
REQUESTS = (
    (("KWK", "CCR", "BSF", "BND", "RDB"), 25, "H", 72),
    (("KWK", "BND", "RDB"), 20, "H", 72),
    (("THA",), 85, "H", 72),
    (("FTA", "FOW", "GRL"), 25, "E", 43),
    (("GRL",), 20, "E", 72),
    (("SHA", "ORO"), 15, "H", 72),
)
FIT = (2021, 2022)
DEV = 2023
CHALLENGE = (2024, 2026)


def save(name, value):
    (HERE / name).write_text(
        json.dumps(value, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def read(name):
    return json.loads((HERE / name).read_bytes())


def digest(f):
    with f.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def batches(year):
    assert year in (*FIT, DEV, *CHALLENGE)
    for sites, sensor, duration, span in REQUESTS:
        start = date(year, 5, 12)
        while start < date(year, 12, 3):
            end = min(start + timedelta(days=span), date(year, 12, 3))
            src = (
                BASE
                + "?"
                + urlencode(
                    {
                        "Stations": ",".join(sites),
                        "SensorNums": sensor,
                        "dur_code": duration,
                        "Start": start.isoformat(),
                        "End": end.isoformat(),
                    },
                    safe=",",
                )
            )
            key = f"{start.isoformat()}-{sites[0]}-{sensor}"
            yield key, src, sites, sensor, duration
            start = end


def collect(y):
    RAW.mkdir(exist_ok=True)
    for key, src, sites, sensor, duration in batches(y):
        path = RAW / (key + ".json.gz")
        if path.exists():
            continue
        for delay in (1.5, 6, 16):
            time.sleep(delay)
            try:
                req = Request(
                    src, headers={"User-Agent": "Sturgeon Water Temperature Research"}
                )
                with urlopen(req, timeout=50) as response:
                    content = response.read(8_000_000)
                rows = json.loads(content)
                assert isinstance(rows, list)
                assert all(
                    v["stationId"] in sites
                    and v["durCode"] == duration
                    and int(v["SENSOR_NUM"]) == sensor
                    for v in rows
                )
                break
            except (ValueError, OSError, AssertionError, KeyError) as err:
                print(key, type(err).__name__, flush=True)
        else:
            raise RuntimeError(key)
        path.write_bytes(gzip.compress(content, compresslevel=3, mtime=0))
        print(key, len(rows), hashlib.sha256(content).hexdigest()[:10], flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        for year in (*FIT, DEV):
            collect(year)
    elif sys.argv[1:] == ["challenge"]:
        from freeze_source import verify

        verify()
        for year in CHALLENGE:
            collect(year)
    else:
        raise ValueError("Specify development or challenge for a new collection.")
