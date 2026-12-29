"""Immutable station, map and thermal donors for the marine-exchange transfer."""

import json
import os
from contextlib import chdir
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

ST = Path(os.environ["ST"])
SOURCE = Path(os.environ["TPLAN"])
ORIGINAL = Path(os.environ["PLANWORK"])
assert ST.name == "marineheat" and Path.cwd().name == "bay_marineheat_20261229"
assert SOURCE.name == "bay_shoreheat_20261229" and ORIGINAL.name == "shoreheat"


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def lock(name):
    file = Path(name + ".sha256")
    for line in file.read_text().splitlines():
        h, p = line.split("  ", 1)
        assert Path(p).name == p and digest(p) == h
    return digest(file)


def save(name, data):
    with Path(name + ".json").open("x") as out:
        out.write(json.dumps(data, indent=2, allow_nan=False) + "\n")


def read(name):
    data = json.loads(Path(name + ".json").read_bytes())
    assert data["identity"] == lock(name)
    return data


def known(key):
    with chdir(SOURCE):
        return pier_sources.read(key)


entries = json.loads((SOURCE / "sources.json").read_bytes())["evidence"]
assert all(digest(SOURCE / name) == h for name, h in entries.items())
with chdir(SOURCE), patch.dict(os.environ, {"ST": str(ORIGINAL)}):
    import heat_core
    import heat_geometry
    import pier_sources
    import stations
    import thermal_score
for module in (pier_sources, stations, heat_geometry, heat_core, thermal_score):
    assert Path(module.__file__).resolve().parent == SOURCE

PIERS = stations.PIERS
CREEK = stations.CREEK
OLD = stations.donor.OLDER
LEGACY = stations.donor.WORK
COORDS = known("clock")["positions"]
DATES = tuple(f"{year}07{d}00" for year in (2016, 2017) for d in (15, 29))
