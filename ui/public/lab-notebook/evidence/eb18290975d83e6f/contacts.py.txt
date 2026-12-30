"""Which named lines touch the anonymous polygons used in the loose bound?"""

from collections import Counter
import json
from pathlib import Path
import sys

import rasterio
from scipy import ndimage
from shapely.geometry import LineString, Point, shape

from address import query, save, HERE, digest
from receivers import load
from route import receiver, active, key


def main(event, prior, cache):
    network, flows = query(prior, cache)
    areas, water = load(cache)
    assert json.loads((HERE / "source.json").read_bytes()) == flows
    assert json.loads((HERE / "water.json").read_bytes()) == water
    masks = ~ndimage.binary_fill_holes(active)
    receivers = [
        (r["gnis_name"], LineString(r["geom"]["coordinates"]))
        for r in network.values()
        if r["ftype"] != 336 and receiver(r["gnis_name"])
    ]
    ends = {}
    with rasterio.open(event / "terrain.tif") as src:
        for row in network.values():
            if row["ftype"] != 336:
                continue
            xy = row["geom"]["coordinates"]
            for v in (xy[0], xy[-1]):
                i, j = src.index(*v)
                if 0 <= i < src.height and 0 <= j < src.width and masks[i, j]:
                    ends[key(v)] = Point(v)
    intersections = []
    loose = set()
    for obj in areas.get("unnamed", []):
        polygon = shape(obj)
        lines = Counter(k for k, ln in receivers if polygon.intersects(ln))
        if not lines:
            continue
        reached = {k for k, p in ends.items() if polygon.covers(p)}
        intersections.append(
            dict(lines=dict(lines), distinct_ditch_endpoints=len(reached))
        )
        loose.update(reached)
    prior = json.loads((HERE / "results.json").read_bytes())
    assert len(loose) == prior["topology"]["indirect_exterior_nodes"]
    report = dict(
        provenance=digest(HERE / "results.json"),
        source_code=digest(Path(__file__)),
        exterior_endpoints=len(ends),
        unnamed_polygons_with_receiver_lines=intersections,
        distinct_indirect_ditch_endpoints=len(loose),
    )
    save(HERE / "contacts.json", report)
    print(report)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("Supply the three study caches")
    main(*(Path(arg) for arg in sys.argv[1:]))
