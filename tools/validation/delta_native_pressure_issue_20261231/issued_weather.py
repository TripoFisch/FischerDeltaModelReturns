"""Capture the single identified pressure run on its original clock."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/"delta_operational_pressure_20261231"
sys.path.insert(0, str(PRIOR))

from pressure_messages import ECMWF, TIMES, capture, digest, epoch, read, require, write

DAY = "20261231"
CUTOFF = epoch(DAY)+12*3600
CLOSE = CUTOFF+50*60
SLOTS = [15,30,40]


def archive(base):
    start = int(time.time())
    require(epoch(DAY) <= start < CUTOFF, "weather collection window")
    root = base/"raw"
    folder = root/DAY
    folder.mkdir(exist_ok=True, parents=True)
    available = {}
    faults = {}
    for lead in TIMES:
        if time.time() >= min(start+570, CUTOFF-65):
            break
        try:
            path = folder/f"{lead:03}.json"
            key = capture(root, DAY, lead, ECMWF)
            item = read(path)
            require(item["source"] == ECMWF and item["received"] <= CUTOFF and item["received"] >= item["message"]["modified"],
                    "pressure received outside weather window")
            available[str(lead)] = key
        except (OSError, ValueError, TypeError, KeyError) as e:
            faults[str(lead)] = str(e)[:100]
    stamp = int(time.time())
    write(base/f"weather-read-{start}.json",
          dict(start=start, stop=stamp, received=len(available), faults=faults))
    print("native",len(available),"of",len(TIMES),"failures",len(faults), list(faults.items())[:2])
    if len(available) == len(TIMES) and stamp <= CUTOFF:
        f = folder/"native.json"
        if f.exists():
            require(read(f)==available,"pressure already sealed")
        else:
            write(f,available)
        print("weather",digest(f.read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    archive(**vars(parser.parse_args()))
