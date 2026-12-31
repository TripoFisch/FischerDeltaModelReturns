"""Use the original dual CDEC retrieval and screening on three upstream tide checks."""
from __future__ import annotations

import argparse
import gzip
import html
from pathlib import Path
import re
import sys
import time
from unittest.mock import patch
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent / "delta_sugar_phase_20261231"
sys.path.insert(0, str(PHASE))
import gauge_levels as levels

CODES = ("MRZ", "MAL", "RVB")
URL = "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=MRZ"


def stations(maps, root):
    path = root / "MRZ.html.gz"
    if not (root / "MRZ-meta.json").exists():
        with urlopen(URL, timeout=26) as src:
            text = src.read(2_000_000)
        with path.open("xb") as f:
            f.write(gzip.compress(text))
        levels.write(root / "MRZ-meta.json", dict(url=URL, sha256=levels.digest(path), acquired=int(time.time())))
    proof = levels.read(root / "MRZ-meta.json")
    levels.require(proof["url"] == URL and proof["sha256"] == levels.digest(path), "station page")
    rows = {}
    for code in CODES:
        file = path if code == "MRZ" else maps / (code + ".html.gz")
        body = gzip.decompress(file.read_bytes()).decode(errors="replace")
        clean = " ".join(html.unescape(re.sub("<[^>]*>", " ", body)).split())
        levels.require(all(key in clean for key in ("Station ID " + code, "FEET 1 ( event )",
                                                    "sending data with datum NAVD88")), "station datum")
        if code == "MRZ":
            levels.require("Latitude 38.027637" in clean and "Longitude -122.140488" in clean, "Martinez location")
            rows[code] = dict(sha256=levels.digest(path), coordinates=[-122.140488, 38.027637], navd88=True,
                              boundary=361, url=URL, acquired=proof["acquired"])
        else:
            rows[code] = levels.location(file, code)
    return rows


def collect(maps, root):
    rows = stations(maps, root)
    lock = HERE / "forcing-lock.json"
    levels.require(levels.read(lock)["sealed"] < int(time.time()) and
                   levels.read(lock)["previous"] == levels.digest(PHASE / "levels-lock.json"), "prior seal")
    # The earlier archive iterates GAUGES[1:] because its first site already
    # had measurements. Reuse its exact fetch, retry and immutable receipts.
    with (patch.object(levels, "GAUGES", ("already archived", *CODES)),
          patch.object(levels, "location", lambda p, site: rows[site])):
        levels.collect(maps, root / "inputs")
    registry = levels.read(root / "inputs" / "level-sources.json")
    levels.require(all(r["received"] > levels.read(lock)["sealed"] for r in registry["responses"].values()),
                   "early observation access")
    registry.pop("sga")
    levels.write(root / "tidal-sources.json", dict(registry, forcing=levels.digest(lock)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("maps", type=Path)
    p.add_argument("root", type=Path)
    collect(**vars(p.parse_args()))
