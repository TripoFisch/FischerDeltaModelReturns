"""Preserve independent historic SGA responses after the model estimates are sealed."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
from io import StringIO
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from entrance import HERE, CASES, digest, read, require, write

CIVIL = ZoneInfo("America/Los_Angeles")
BASE = "https://cdec.water.ca.gov/dynamicapp/req/"
SENSORS = {20: "CFS", 21: "FT/SEC", 1: "FEET", 100: "uS/cm"}


def request(metadata, sensor, fmt):
    left, right = [datetime.fromtimestamp(t, CIVIL).strftime("%Y-%m-%dT%H:%M")
                   for t in (metadata["issue"] - 21600, metadata["end"])]
    return BASE + fmt + "DataServlet?" + urlencode(dict(Stations="SGA", SensorNums=str(sensor),
                                                        dur_code="E", Start=left, End=right))


def collect(lock, destination):
    stamp = read(lock)
    require(stamp == read(HERE / "entrance-lock.json") and time.time() > stamp["sealed"], "before lock")
    destination.mkdir(exist_ok=True)
    rows = {}
    for case in CASES:
        meta = stamp["runs"][case]
        for sensor in SENSORS:
            for fmt in ("JSON", "CSV"):
                url = request(meta, sensor, fmt)
                key = f"{case}-{sensor}.{fmt.lower()}"
                file = destination / key
                note = destination / (key + ".receipt")
                if note.exists():
                    record = read(note)
                    require(record["sha256"] == digest(file) and record["url"] == url, "prior response")
                    rows[key] = record
                    continue
                require(not file.exists(), "unregistered response")
                for trial in range(3):
                    try:
                        with urlopen(url, timeout=30) as response:
                            raw = response.read(4000001)
                        require(0 < len(raw) <= 4000000, "response length")
                        samples = json.loads(raw) if fmt == "JSON" else list(csv.DictReader(
                            StringIO(raw.decode("utf-8-sig"))))
                        require(isinstance(samples, list) and len(samples) > 0, "no samples")
                    except (OSError, ValueError):
                        if trial == 2:
                            raise
                        time.sleep(2 ** (trial + 1))
                    else:
                        break
                with file.open("xb") as f:
                    f.write(raw)
                record = dict(received=int(time.time()), url=url, sha256=digest(file), records=len(samples),
                              bytes=len(raw), case=case, sensor=sensor, format=fmt)
                write(note, record)
                rows[key] = record
                time.sleep(.65)
        print(case, len(rows), flush=True)
    write(destination / "retrieval.json", dict(lock=digest(lock), responses=rows))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lock", type=Path)
    p.add_argument("destination", type=Path)
    collect(**vars(p.parse_args()))
