"""Capture NOAA astronomical tide, observed pressure and validation levels."""
from __future__ import annotations

import argparse
from datetime import date, timedelta
import gzip
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import urlopen

GAUGES = {"MRZ": "9415102", "Port Chicago": "9415144", "Richmond": "9414863", "San Francisco": "9414290"}
START, STOP = date(2025, 12, 3), date(2026, 12, 4)
SERVICE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def save(file, record):
    with file.open("x") as f:
        json.dump(record, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


def plans():
    for name, station in GAUGES.items():
        for product in ("predictions", "air_pressure", "water_level"):
            if name == "MRZ" and product == "water_level":
                continue
            start = START
            while start < STOP:
                end = min(start + timedelta(days=90 if product == "predictions" else 28), STOP)
                key = station + "_" + product + "_" + start.isoformat()
                params = dict(product=product, station=station, application="sturgeon",
                              begin_date=start.strftime("%Y%m%d"),
                              end_date=(end - timedelta(days=1)).strftime("%Y%m%d"),
                              time_zone="gmt", units="metric", format="json")
                if product != "air_pressure":
                    params["datum"] = "MLLW"
                if product == "predictions":
                    params["interval"] = 15
                yield key, product, station, SERVICE + urlencode(params)
                start = end


def collect(folder):
    folder.mkdir(parents=True, exist_ok=True)
    inventory = {}
    for key, product, station, url in plans():
        file, proof = folder / (key + ".json.gz"), folder / (key + ".receipt")
        if proof.exists():
            rec = json.loads(proof.read_bytes())
            if rec["url"] != url or digest(gzip.decompress(file.read_bytes())) != rec["sha256"]:
                raise ValueError("archive changed")
        else:
            for trial in range(4):
                try:
                    with urlopen(url, timeout=28) as r:
                        body = r.read(4_000_001)
                    src = json.loads(body)
                    if "error" in src:
                        raise ValueError(str(src["error"])[:100])
                    if product != "predictions" and src["metadata"]["id"] != station:
                        raise ValueError("station mismatch")
                    records = src["predictions" if product == "predictions" else "data"]
                    if len(body) > 4_000_000 or not records:
                        raise ValueError("size or empty")
                    break
                except (ValueError, KeyError, OSError) as e:
                    if trial == 3:
                        raise
                    print(key, "retry", str(e)[:100], flush=True)
                    time.sleep(2**(trial + 1))
            with file.open("xb") as f:
                f.write(gzip.compress(body, mtime=0))
            rec = dict(url=url, product=product, station=station, received=int(time.time()),
                       count=len(records), sha256=digest(body))
            save(proof, rec)
            time.sleep(.6)
        inventory[key] = rec
        if len(inventory) % 12 == 1:
            print(len(inventory), key, rec["count"], flush=True)
    save(folder / "noaa.json", inventory)
    print(len(inventory), "archived", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    collect(**vars(p.parse_args()))
