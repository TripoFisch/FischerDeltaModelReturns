"""Read mapped outlet basins, confirm area, intersect GEFS cells."""

import itertools
import json
import sys

import numpy as np
import pyproj
from shapely import transform as reproj
from shapely.geometry import box, shape

from archive_rain import STATIONS
from supply import CACHE, fetch, save


def transform(projection, geometry):
    return reproj(geometry, projection, interleaved=False)


CREEKS = ("Clear", "Cow", "Cottonwood", "Battle")


def collect():
    ledger = {}
    for name, site in STATIONS.items():
        gauge = "USGS-" + site
        u = f"https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/{gauge}?f=json"
        ledger[name] = fetch(u, name + "-location.json", 200000)
        if name in CREEKS:
            u = f"https://api.water.usgs.gov/nldi/linked-data/nwissite/{gauge}/basin?f=json&simplified=false"
            ledger[name + "-map"] = fetch(u, name + "-basin.json", 2500000)
        print(
            name,
            ledger[name]["status"],
            ledger.get(name + "-map", {}).get("status"),
            flush=True,
        )
    save("basin-sources.json", ledger)


def geo():
    proj = pyproj.Transformer.from_crs(4326, 5070, always_xy=True)
    inverse = pyproj.Transformer.from_crs(5070, 4326, always_xy=True)
    basins = {}
    out = {}
    for name, site in STATIONS.items():
        g = json.loads((CACHE / (name + "-location.json")).read_bytes())
        p = g["properties"]
        assert g["id"] == "USGS-" + site and p["time_zone_abbreviation"] == "PST"
        area = float(p["drainage_area"]) * 2.589988110336
        out[name] = {
            "name": p["monitoring_location_name"],
            "km2": area,
            "location": g["geometry"]["coordinates"],
        }
        if name not in CREEKS:
            continue
        f = json.loads((CACHE / (name + "-basin.json")).read_bytes())["features"]
        assert len(f) == 1
        poly = shape(f[0]["geometry"])
        regional = transform(proj.transform, poly)
        if not regional.is_valid:
            regional = regional.buffer(0)
        basins[name] = regional
        center = transform(inverse.transform, regional.centroid)
        grids = []
        for x, y in itertools.product(
            np.arange(-125, -119, 0.5), np.arange(38, 43, 0.5)
        ):
            cell = box(x - 0.25, y - 0.25, x + 0.25, y + 0.25)
            if cell.intersects(poly):
                fraction = (
                    transform(proj.transform, cell.segmentize(0.01))
                    .intersection(regional)
                    .area
                    / regional.area
                )
                if fraction > 0:
                    grids.append([float(x), float(y), fraction])
        assert abs(sum(i[2] for i in grids) - 1) < 1e-6
        out[name].update(
            mapped_km2=regional.area / 1e6,
            eligible=abs(regional.area / 1e6 / area - 1) <= 0.05,
            centroid=[center.x, center.y],
            weights=grids,
            bounds=poly.bounds,
        )

    extra = out["BND"]["km2"] - sum(v["km2"] for k, v in out.items() if k != "BND")
    overlap = {
        a + "-" + b: basins[a].intersection(basins[b]).area / 1e6
        for a, b in itertools.combinations(basins, 2)
    }
    print("extra", extra, "overlap", overlap)
    for name in CREEKS:
        q = out[name]
        print(
            name,
            q["name"],
            q["km2"],
            q["mapped_km2"],
            q["eligible"],
            len(q["weights"]),
            max(r[2] for r in q["weights"]),
        )
    save(
        "basins.json", {"gauges": out, "overlap_km2": overlap, "difference_km2": extra}
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        geo()
