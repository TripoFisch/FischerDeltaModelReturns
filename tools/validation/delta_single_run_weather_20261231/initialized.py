"""Record separate initialized weather runs, held levels and a tide prediction."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_pressure_tide_20261231"
sys.path.insert(0, str(PRIOR))
from marine import GAUGES, SERVICE, digest, save
from hindcast_data import DAY, cases, sf
from incoming import levels

RUN = "https://single-runs-api.open-meteo.com/v1/forecast?"
SITES = dict(zip(GAUGES, ((38.027637, -122.140488), (38.056, -122.0395), (37.9283, -122.4), (37.8063, -122.4659))))
MODELS = ("ecmwf_ifs", "gfs_global")
GFS_START = int(datetime(2026, 4, 2, tzinfo=timezone.utc).timestamp())


def earlier():
    for month in range(1, 13):
        issue = int(datetime(2025, month, 1, 12, tzinfo=timezone.utc).timestamp())
        yield "year" + str(month).zfill(2), issue, issue+14*DAY


def init(issue):
    return (issue - DAY//2) // (DAY//2) * (DAY//2)


def requests():
    for key, issue, end in (*earlier(), *cases()):
        new = key.startswith("year")
        sites = ["MRZ"] if new else list(SITES)
        start = init(issue)
        hours = datetime.fromtimestamp(start, timezone.utc).strftime("%Y-%m-%dT%H:%M")
        for model in MODELS:
            if model == "gfs_global" and start < GFS_START:
                continue
            params = dict(latitude=",".join(str(SITES[s][0]) for s in sites),
                          longitude=",".join(str(SITES[s][1]) for s in sites), run=hours, hourly="pressure_msl",
                          models=model, forecast_days=16, timezone="GMT")
            yield key+"-"+model, model, RUN+urlencode(params)
        if not new:
            continue
        left, right = [datetime.fromtimestamp(t, levels.CIVIL).strftime("%Y-%m-%dT%H:%M")
                       for t in (issue-7*DAY-3600, end+3600)]
        for fmt in ("JSON", "CSV"):
            params = dict(Stations="MRZ", SensorNums=1, dur_code="E", Start=left, End=right)
            yield key+"-"+fmt, fmt, levels.BASE+fmt+"DataServlet?"+urlencode(params)
        for product in ("air_pressure", "predictions"):
            t0, t1 = [datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%d")
                      for t in (issue-7*DAY-3600, end+3*3600)]
            params = dict(product=product, station="9415102", application="sturgeon", begin_date=t0, end_date=t1,
                          time_zone="gmt", units="metric", format="json")
            if product == "predictions":
                params.update(datum="MLLW", interval=15)
            yield key+"-"+product, product, SERVICE+urlencode(params)


def validate(raw, product):
    if product == "CSV":
        data = list(csv.DictReader(StringIO(raw.decode("utf-8-sig"))))
    else:
        data = json.loads(raw)
        if product == "air_pressure" and data.get("error", {}).get("message", "").startswith("No data was found"):
            return 0
        if isinstance(data, dict) and ("error" in data or "reason" in data):
            raise ValueError(str(data)[:120])
        if product in MODELS:
            data = data if isinstance(data, list) else [data]
            return sum(sum(x is not None for x in row["hourly"]["pressure_msl"]) for row in data)
        if product == "air_pressure":
            sf.require(data["metadata"]["id"] == "9415102", "pressure sensor")
            data = data["data"]
        if product == "predictions":
            data = data["predictions"]
    sf.require(isinstance(data, list), "record structure")
    return len(data)


def collect(folder):
    folder.mkdir(parents=True, exist_ok=True)
    registry = {}
    for key, product, url in requests():
        proof = folder / (key+".receipt")
        file = folder / key
        if proof.exists():
            rec = sf.read(proof)
            sf.require(rec["url"] == url and sf.digest(file) == rec["sha256"], "prior data")
        else:
            for retry in range(3):
                try:
                    with urlopen(url, timeout=24) as src:
                        raw = src.read(3_000_001)
                    sf.require(len(raw) < 3_000_001, "response size")
                    count = validate(raw, product)
                    break
                except (OSError, ValueError, KeyError) as e:
                    if retry == 2:
                        raise
                    print(key, "retry", str(e)[:105], flush=True)
                    time.sleep(2**(retry+1))
            with file.open("xb") as output:
                output.write(raw)
            rec = dict(url=url, product=product, received=int(time.time()), records=count, sha256=digest(raw))
            save(proof, rec)
            time.sleep(.7)
        registry[key] = rec
        if len(registry) % 12 == 1:
            print(len(registry), key, rec["records"], flush=True)
    save(folder / "sources.json", registry)
    print(len(registry), "responses archived", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    collect(**vars(p.parse_args()))
