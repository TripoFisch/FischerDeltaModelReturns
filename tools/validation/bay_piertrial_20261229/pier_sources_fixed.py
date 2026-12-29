"""Fixed identities for the issued-weather transfer."""

import json
import os
from contextlib import chdir
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

ST = Path(os.environ["ST"])
HEAT = Path(os.environ["HEAT"])
HEATWORK = Path(os.environ["HEATWORK"])
SPAWNWORK = Path(os.environ["SPAWNWORK"])
HY = Path(os.environ["HY"])
assert ST.name == "piertrial" and Path.cwd().name == "bay_piertrial_20261229"
YEARS = (2023, 2024)


def raw(path):
    return json.loads(Path(path).read_bytes())


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def identity(name):
    f = Path(name + ".sha256")
    for row in f.read_text().splitlines():
        h, p = row.split("  ", 1)
        assert Path(p).name == p and digest(p) == h
    return digest(f)


def check(name):
    d = raw(name + ".json")
    assert d["identity"] == identity(name)
    return d


def save(name, data):
    with Path(name + ".json").open("x") as out:
        out.write(
            json.dumps({"identity": identity(name), **data}, allow_nan=False, indent=1)
            + "\n"
        )


def start(year):
    assert year in YEARS
    return datetime(year, 5, 26, 6, tzinfo=UTC)


def target(year):
    assert year in YEARS
    return datetime(year, 6, 9, 6, tzinfo=UTC)


def label(dt):
    return dt.strftime("%Y%m%d%H")


with chdir(HEAT), patch.dict(os.environ, {"ST": str(HEATWORK)}):
    assert all(digest(k) == h for k, h in raw("sources.json")["evidence"].items())
    import memory_sources as donor
    import thermal_memory as energy

    assert (
        donor.lock("frozen")
        == "3b87b6a9a172ed258792600db40e332b197a8576453033cec185c1adb60cb136"
    )
    for mod in (donor, energy):
        assert Path(mod.__file__).parent == HEAT
PIERS = donor.PIERS
COORDS = {s: donor.setup.COORDS[s] for s in PIERS}
assert set(PIERS) == {"9414290", "9414750"}
