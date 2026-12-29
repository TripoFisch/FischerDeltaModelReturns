"""Bounded CDEC metadata and acquisition for the Sacramento thermal challenge."""

import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
CACHE = Path(os.environ["SCR"])
THERMAL = ROOT.parent / "bay_thermal_source_20261229"
CDEC = "https://cdec.water.ca.gov/dynamicapp/"
SITES = (
    "FTA",
    "THA",
    "FRA",
    "FOW",
    "GRL",
    "ORO",
    "KWK",
    "CCR",
    "BSF",
    "BND",
    "RDB",
    "HMC",
    "ORD",
    "TAH",
    "VNA",
    "FBL",
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(stem, v):
    path = ROOT / (stem + ".json")
    path.write_text(
        json.dumps(v, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def read(stem, root=ROOT):
    return json.loads((root / (stem + ".json")).read_bytes())


def get(key, url):
    assert url.startswith(CDEC) and "2025-" not in url
    assert re.fullmatch(r"[a-zA-Z0-9_-]+", key)
    path = CACHE / (key + ".bin")
    if not path.is_file():
        time.sleep(2.2)
        req = Request(
            url, headers={"User-Agent": "Sturgeon/2.1.3 river temperature replay"}
        )
        with urlopen(req, timeout=45) as res:
            raw = res.read(5600000)
            assert res.status == 200 and 1 < len(raw) < 5600000
            assert res.geturl().startswith(CDEC)
            if "JSONDataServlet" in url:
                assert isinstance(json.loads(raw), list)
            else:
                assert "html" in res.headers["Content-Type"]
            path.write_bytes(raw)
        meta = {
            "url": url,
            "retrieved": time.time(),
            "bytes": len(raw),
            "sha256": digest(path),
        }
        path.with_suffix(".receipt").write_text(json.dumps(meta, indent=1) + "\n")
    meta = json.loads(path.with_suffix(".receipt").read_bytes())
    assert meta["url"] == url and digest(path) == meta["sha256"]
    return path.read_bytes(), meta


def station():
    records = {}
    for s in SITES:
        _, records[s] = get("station-" + s, CDEC + "staMeta?station_id=" + s)
        print(s, records[s]["bytes"], flush=True)
    save("stations", records)


def data(sites, sensor, duration, y, a, b, key):
    assert y in (2021, 2022, 2023, 2024, 2026)
    assert "05-01" <= a < b <= "08-10"
    params = {
        "Stations": ",".join(sites),
        "SensorNums": sensor,
        "dur_code": duration,
        "Start": f"{y}-{a}",
        "End": f"{y}-{b}",
    }
    v, meta = get(key, CDEC + "req/JSONDataServlet?" + urlencode(params, safe=","))
    rows = json.loads(v)
    assert all(
        k["stationId"] in sites
        and k["durCode"] == duration
        and int(k["SENSOR_NUM"]) == sensor
        for k in rows
    )
    return rows, meta


def pilot():
    log = {}
    for sensor in (20, 25):
        for d in ("H", "E"):
            k = "pilot-" + str(sensor) + d
            rows, log[k] = data(SITES, sensor, d, 2023, "06-01", "06-03", k)
            print(k, Counter((v["stationId"], v["units"]) for v in rows), flush=True)
    save("pilot", log)


if __name__ == "__main__":
    if sys.argv[1:] == ["pilot"]:
        pilot()
    elif sys.argv[1:] == ["station"]:
        station()
    else:
        raise ValueError("Specify an acquisition action")
