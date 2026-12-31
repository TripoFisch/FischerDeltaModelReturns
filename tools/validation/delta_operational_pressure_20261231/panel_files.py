"""Separate historical lookbacks from later verification at every station."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

from pressure_messages import DATES, HERE, SITES, digest, epoch, read, require, write
PHASE = HERE.parent / "delta_sugar_phase_20261231"
sys.path.insert(0, str(PHASE))
import gauge_levels as levels

SERVICE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
DAY = 86400


def bounds(day, target):
    cutoff = epoch(day)+12*3600
    return (cutoff+3*3600, cutoff+14*DAY) if target else (cutoff-7*DAY, cutoff)


def requests(day, site, target):
    station = SITES[site][0]
    start, stop = bounds(day, target)
    products = ["air_pressure"]
    if not target:
        products.append("predictions")
    if site == "MRZ":
        for fmt in ("CSV","JSON"):
            a, b = [datetime.fromtimestamp(t, levels.CIVIL).strftime("%Y-%m-%dT%H:%M") for t in (start, stop)]
            args = dict(Stations="MRZ", SensorNums=1, dur_code="E", Start=a, End=b)
            yield fmt, levels.BASE+fmt+"DataServlet?"+urlencode(args)
    else:
        products.append("water_level")
    for product in products:
        end = epoch(day)+(12+336+3)*3600 if product == "predictions" else stop
        a, b = [datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%d %H:%M") for t in (start, end)]
        args = dict(product=product, station=station, application="sturgeon", begin_date=a, end_date=b,
                    time_zone="gmt", units="metric", format="json")
        if product != "air_pressure":
            args["datum"] = "MLLW"
        if product == "predictions":
            args["interval"] = 15
        yield product, SERVICE+urlencode(args)


def count(body, product, station):
    if product == "CSV":
        return len(list(csv.DictReader(StringIO(body.decode("utf-8-sig")))))
    source = json.loads(body)
    if product == "JSON":
        require(isinstance(source, list), "unrecognized event series")
        return len(source)
    if source.get("error", {}).get("message", "").startswith("No data was found"):
        return 0
    if product == "predictions":
        return len(source["predictions"])
    require(source["metadata"]["id"] == station, "wrong station")
    return len(source["data"])


def station_files(root, day, site, target):
    station = SITES[site][0]
    folder = root/day/station
    folder.mkdir(exist_ok=True, parents=True)
    for product, url in requests(day, site, target):
        file = folder/product
        proof = folder/(product+".receipt")
        if proof.exists():
            row = read(proof)
            require(row["url"] == url and digest(file.read_bytes()) == row["sha256"], "prior station response")
            continue
        for trial in range(3):
            sent = int(time.time())
            try:
                with urlopen(url, timeout=22) as src:
                    body = src.read(3_000_001)
                finished = int(time.time())
                require(0 < len(body) < 3_000_001, "station response length")
                n = count(body, product, station)
                break
            except (OSError, KeyError, ValueError):
                if trial == 2:
                    raise
                time.sleep(2**(trial+1))
        with file.open("xb") as stream:
            stream.write(body)
        write(proof, dict(url=url, received=finished, requested=sent, sha256=digest(body), records=n,
                          site=site, station=station, format=product, target=target))
        time.sleep(.8)


def collect(base, dates, target=False):
    require(set(dates) <= set(DATES), "registered dates")
    folder = base/("targets" if target else "history")
    if target:
        proof = read(HERE/"panel-lock.json")
        require(proof == read(base/"sealed/panel-lock.json") and proof["sealed"] < int(time.time()), "seal first")
    for day in dates:
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(station_files, folder, day, s, target) for s in SITES]
            for work in futures:
                work.result()
        print(day, "targets" if target else "lookbacks", len(list((folder/day).glob("*/*.receipt"))), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("dates", nargs="+")
    p.add_argument("--target", action="store_true")
    collect(**vars(p.parse_args()))
