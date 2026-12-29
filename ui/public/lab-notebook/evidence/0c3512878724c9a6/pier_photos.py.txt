"""Two bounded NAIP four-band scenes, with candidate source-flight dates."""

import json
import os
import sys
import time
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

from pier_sources import ST, lock, read, save, sha

OLD = Path(os.environ["RIMS"])
prior = json.loads((OLD / "sources.json").read_bytes())
assert prior["evidence"]["airborne.py"] == sha(OLD / "airborne.py")
with chdir(OLD), patch.dict(os.environ, {"ST": os.environ["NAIP"]}):
    import airborne as donor

SITES = ("11169750", "372525121584701")


def prepare():
    coordinates = read("clock")["positions"]
    report = {
        "identity": lock("aerial"),
        "credit": donor.CREDIT,
        "service": donor.BASE,
        "catalog": donor.CATALOG,
        "crs": donor.GRID,
        "limits": donor.BOUNDS,
        "views": {},
    }
    for site in SITES:
        origin = donor.grids.PROJ.transform(*coordinates[site])
        x, y = map(round, origin)
        bounds = [x - 1800, y - 1800, x + 1800, y + 1800]
        box = ",".join(map(str, bounds))
        params = {
            "bbox": box,
            "bboxSR": donor.GRID,
            "imageSR": donor.GRID,
            "size": "1200,1200",
            "format": "tiff",
            "pixelType": "U8",
            "interpolation": "RSP_NearestNeighbor",
            "bandIds": "0,1,2,3",
            "compression": "LZ77",
            "adjustAspectRatio": "false",
            "f": "image",
        }
        query = {
            "where": "Category=1",
            "geometryType": "esriGeometryEnvelope",
            "geometry": box,
            "inSR": donor.GRID,
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "Name",
            "returnGeometry": "false",
            "f": "json",
        }
        report["views"][site] = {
            "station": coordinates[site],
            "point": origin,
            "bounds": bounds,
            "index": donor.BASE + "/query?" + urlencode(query),
            "tile": donor.BASE + "/exportImage?" + urlencode(params),
        }
    save("aerial.json", report)


def collect():
    assert not Path("images.json").exists()
    views = read("aerial")
    assert tuple(views["views"]) == SITES and views["limits"] == {
        "index": 256000,
        "tile": 8000000,
    }
    output = {"identity": lock("images"), "records": {}}
    with patch.multiple(donor, DATA=ST / "lab", PANELS=SITES):
        for site in SITES:
            for kind in ("index", "tile"):
                if output["records"]:
                    time.sleep(3)
                event = donor.request(site, kind, views["views"][site][kind])
                output["records"][site + "_" + kind] = event
                if not event["usable"]:
                    save("images.json", output)
                    return
    save("images.json", output)


if __name__ == "__main__":
    {"--plan": prepare, "--collect": collect}[sys.argv[1]]()
