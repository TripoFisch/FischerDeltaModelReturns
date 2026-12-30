"""Compare current water polygons and polylines to the historical record."""

import json

from shapely.geometry import Point, LineString, shape
from shapely.ops import nearest_points
from shapely import transform
import numpy as np
import rasterio
from rasterio.features import rasterize

from imagery import root, HERE, digest
from path import site, scale
from terrain import geo, tr, wc, sr, sc, distance, z, domain, saddle, geom
from elevation import path as survey_grid

origin = Point(0.0, 0.0)


def metres(x, y):
    return (np.asarray(x) - site[0]) * scale[0], (np.asarray(y) - site[1]) * scale[1]


def nearest(geometries):
    g = min(geometries, key=origin.distance)
    pt = nearest_points(g, origin)[0]
    return np.array(pt.coords[0]) / scale + site


def evaluate(points, mask):
    report = {}
    with rasterio.open(survey_grid) as ds:
        for name, xy in points.items():
            r, c = ds.index(*xy)
            v, u = np.rint(np.linspace((r, c), tr, 500)).astype(int).T
            # Require the transect to cross the incident point as a separate check.
            a, b = np.rint(np.linspace((r, c), (sr, sc), 500)).astype(int).T
            i, j = np.rint(np.linspace((sr, sc), tr, 500)).astype(int).T
            early = np.r_[z[a, b], z[i, j]]
            report[name] = dict(
                distance_m=float(np.linalg.norm((xy - site) * scale)),
                nearest=xy.tolist(),
                direct_max_m=float(z[v, u].max()),
                via_incident_max_m=float(early.max()),
                on_nhd=bool(mask[r, c]),
            )
    return report


def main():
    survey = json.loads((HERE / "survey.json").read_bytes())

    def geometry(layer):
        key, rec = next(
            (key, rec)
            for key, rec in survey.items()
            if f"/MapServer/{layer}/" in rec["url"]
        )
        raw = root / (key + ".geojson")
        assert digest(raw) == rec["sha256"]
        return [
            feature["geometry"] for feature in json.loads(raw.read_bytes())["features"]
        ]

    poly = geometry(9)
    assert len(poly) == 1
    polygons = [transform(shape(poly[0]), metres, interleaved=False)]
    hydro_lines = [transform(shape(g), metres, interleaved=False) for g in geometry(6)]
    lines = [
        LineString((np.asarray(line) - site) * scale)
        for line in geo["waterway_lines"]
        if len(line) > 1
    ]
    points = {
        "mapped_stream": nearest(lines),
        "nhd": nearest(polygons),
        "nhd_mokelumne": nearest(hydro_lines),
    }
    with rasterio.open(survey_grid) as ds:
        mask = rasterize(poly, out_shape=z.shape, transform=ds.transform).astype(bool)
        points["mapped_polygons"] = np.array(ds.xy(*wc))
    revised = domain & ~mask
    revised[sr, sc] = True
    # The point itself is a record of an incident, not an elevation of an
    # opening. Examine an intact land route from the surveyed shore to land.
    shore = np.unravel_index(np.argmin(np.where(mask, distance, np.inf)), z.shape)
    revised[shore] = True
    out = dict(
        incident=geom["incident"],
        comparisons=evaluate(points, mask),
        local_threshold_m=saddle(shore, tr, revised, z),
        nearest_nhd_pixel_m=float(distance[shore]),
        incident_on_nhd=bool(mask[sr, sc]),
    )
    print(out)
    (HERE / "bank.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
