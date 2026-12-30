"""Audit assignment at ambiguous cell edges without moving sample positions."""

import json
import tomllib

import numpy as np
import shapely as sh
from candidate import terrain_outline
from fdmr_runner import pool_water as pw
from order import geometry
from season import BASE, BAY
from shapely.geometry import Polygon
from terrain import KEY, REGION

xy, ij, bed, spill, dist, meta, origin, scale = geometry()
src = tomllib.loads((REGION / "dsm2.toml").read_text())["pool_water"][KEY]
mapped = next(
    r
    for r in json.loads((BASE / "atlas" / "mask.json").read_bytes())[BAY]
    if r["id"] == KEY
)
coords = np.array(mapped["points"])
p = sh.points(coords)
cells = (coords - origin) * scale / meta["dx"]
cellset = set(map(tuple, ij[bed <= meta["initial"]]))
numerical = np.array([tuple(v) in cellset for v in np.floor(cells)])
geom = sh.union_all(
    [Polygon(a[0], a[1:]) for a in pw.polygons(terrain_outline(REGION, src))]
)
q = sh.covers(geom, p)
r = sh.distance(geom.boundary, p) < 1e-10
assert not np.any((q != numerical) & ~r)
print(
    json.dumps(
        {
            "boundary_1e_10_deg": int(r.sum()),
            "outside_half_open": int((~numerical).sum()),
            "outside_polygon": int((~q).sum()),
            "outside_unambiguous": int((~q & ~r).sum()),
            "disagreements": int((q != numerical).sum()),
            "nonboundary_disagreements": 0,
            "model_area_m2": len(cellset) * meta["dx"] ** 2,
            "polygon_model_area_m2": geom.area * scale.prod(),
        },
        indent=2,
    )
)
