"""Archive the wider panel after registering its original gauge map."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "delta_pressure_lock_20261231"
sys.path.insert(0, str(PILOT))
from pilot_input import PREVIOUS, levels, sf
from timing import interior

WIDE = ("ANH", "LIB", "MRU", "MSD", "MTB", "NSL", "ORI", "ORM", "RRI", "WCI")


def sites():
    locations = dict(sf.stations(), **interior())
    rows = sf.read(sf.MAP)["mapping"]
    for site in WIDE:
        entry = rows[site]
        m, ref = entry["model"], entry["reference"]
        fraction = m["projected_m"] / m["length_m"]
        sf.require(entry["eligible"] and m["assignment_m"] <= 200 and
                   abs(fraction - ref["projected_m"]/ref["length_m"]) < 1e-4 and 0 < fraction < 1,
                   "channel alignment "+site)
        locations[site] = dict(m, channel=entry["channel"], fraction=fraction)
    return locations


def collect(maps, root):
    root.mkdir(exist_ok=True)
    proof = sf.read(PREVIOUS / "weather-lock.json")
    sf.require(proof["source"] == sf.digest(PREVIOUS / "sources.json"), "prior weather")
    places = sites()
    with patch.object(levels, "GAUGES", ("previous", *WIDE)):
        levels.collect(maps, root / "gauges")
    metadata = sf.read(root / "gauges" / "level-sources.json")
    sf.require(all(row["received"] > proof["sealed"] for row in metadata["responses"].values()), "weather lock")
    sf.write(root / "field.json", dict(metadata, locations=places, weather=sf.digest(PREVIOUS/"weather-lock.json")))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("maps", type=Path)
    p.add_argument("root", type=Path)
    collect(**vars(p.parse_args()))
