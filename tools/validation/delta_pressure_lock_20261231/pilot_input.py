"""Acquire a single issue. Every gauge request stops at the nominal cutoff."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "delta_single_run_weather_20261231"
sys.path.insert(0, str(PREVIOUS))
from initialized import DAY, MODELS, RUN, SERVICE, SITES, levels, save, sf, validate

REQUEST = int(datetime(2026, 12, 31, 6, tzinfo=timezone.utc).timestamp())
RUN_AT = REQUEST-18*3600
FLOOR = REQUEST-3*3600
TAG = "yearpilot"


def plans():
    lat, lon = SITES["MRZ"]
    t0 = FLOOR-7*DAY
    for model in MODELS:
        stamp = datetime.fromtimestamp(RUN_AT, timezone.utc).strftime("%Y-%m-%dT%H:%M")
        query = dict(latitude=lat, longitude=lon, run=stamp, hourly="pressure_msl", models=model,
                     forecast_days=16, timezone="GMT")
        yield model, RUN+urlencode(query)
    left, right = [datetime.fromtimestamp(t, levels.CIVIL).strftime("%Y-%m-%dT%H:%M") for t in (t0, REQUEST)]
    for fmt in ("JSON", "CSV"):
        params = dict(Stations="MRZ", SensorNums=1, dur_code="E", Start=left, End=right)
        yield fmt, levels.BASE+fmt+"DataServlet?"+urlencode(params)
    for product in ("air_pressure", "predictions"):
        last = REQUEST if product == "air_pressure" else REQUEST+14*DAY+3*3600
        t1, t2 = [datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%d %H:%M") for t in (t0, last)]
        params = dict(product=product, station="9415102", application="sturgeon", begin_date=t1, end_date=t2,
                      time_zone="gmt", units="metric", format="json")
        if product == "predictions":
            params.update(datum="MLLW", interval=15)
        yield product, SERVICE+urlencode(params)


def collect(folder):
    folder.mkdir(exist_ok=True, parents=True)
    registry = {}
    for product, url in plans():
        name = TAG+"-"+product
        proof = folder / (name+".receipt")
        file = folder / name
        if proof.exists():
            entry = sf.read(proof)
            sf.require(entry["url"] == url and entry["sha256"] == sf.digest(file), "changed source")
        else:
            for trial in range(3):
                requested = int(time.time())
                try:
                    with urlopen(url, timeout=24) as resp:
                        body = resp.read(3_000_001)
                        date = resp.headers.get("Date")
                        modified = resp.headers.get("Last-Modified")
                    received = int(time.time())
                    sf.require(len(body) < 3_000_001, "too large")
                    rows = validate(body, product)
                    break
                except (ValueError, KeyError, OSError) as e:
                    if trial == 2:
                        raise
                    print(product, "retry", str(e)[:100], flush=True)
                    time.sleep(2**(trial+1))
            with file.open("xb") as stream:
                stream.write(body)
            entry = dict(product=product, url=url, requested=requested, received=received, records=rows,
                         server_date=date, modified=modified, sha256=sf.digest(file))
            save(proof, entry)
            time.sleep(.6)
        registry[name] = entry
        print(product, entry["records"], entry["received"], flush=True)
    save(folder / "issue-inputs.json", registry)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    collect(**vars(p.parse_args()))
