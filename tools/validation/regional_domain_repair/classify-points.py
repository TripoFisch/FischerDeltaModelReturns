"""Read-only checks against captured published geometry and basemap water."""
import hashlib
import json
from pathlib import Path

import numpy as np
from shapely.geometry import Point, shape

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mesh_hits(g, lon, lat):
    xy = np.column_stack((g["lon"], g["lat"]))
    tri = np.asarray(g["triangles"])
    result = []
    for i, nodes in enumerate(tri):
        a, b, c = xy[nodes]
        if not (min(a[0], b[0], c[0]) <= lon <= max(a[0], b[0], c[0]) and min(a[1], b[1], c[1]) <= lat <= max(a[1], b[1], c[1])):
            continue
        v = np.linalg.solve(np.column_stack((a - c, b - c)), [lon - c[0], lat - c[1]])
        if min(v) >= -1e-9 and sum(v) <= 1 + 1e-9:
            depths = np.asarray(g["depth_m"])[nodes]
            result.append({"triangle": i, "nodes": nodes.tolist(), "vertex_lonlat": xy[nodes].tolist(),
                           "vertex_depths_m": depths.tolist(), "interpolated_depth_m": float(np.dot(np.r_[v, 1 - v.sum()], depths))})
    return result


def nearest_channel(g, lon, lat):
    scale = np.array([111195. * np.cos(np.deg2rad(lat)), 111195.])
    best = None
    for element, line in zip(g["elements"], g["lines"]):
        p = (np.asarray(line) - [lon, lat]) * scale
        d = np.diff(p, axis=0)
        length = np.einsum("ij,ij->i", d, d)
        f = np.clip(-np.einsum("ij,ij->i", p[:-1], d) / np.maximum(length, 1e-30), 0, 1)
        projected = p[:-1] + f[:, None] * d
        distance = np.linalg.norm(projected, axis=1)
        ix = int(np.argmin(distance))
        row = {"name": element["name"], "element": element["id"], "distance_m": float(distance[ix]),
               "published_width_m": element["width_m"], "inside_mean_width_strip": bool(distance[ix] <= element["width_m"] / 2),
               "nearest_centerline_lonlat": (projected[ix] / scale + [lon, lat]).tolist()}
        if best is None or row["distance_m"] < best["distance_m"]:
            best = row
    return best


out = {"classification": "read-only diagnostic, no hydraulic changes", "points": [], "sources": {}}
for region in ("rhine-meuse", "columbia"):
    source = read(ROOT / f"{region}-water-source.json")
    water = read(ROOT / f"{region}-probe-water.geojson")
    polygons = [(shape(f["geometry"]), f["properties"]) for f in water["features"]]
    network = read(ROOT / f"{region}-geometry-tidal.json")
    sea = read(ROOT / f"{region}-geometry-sea.json") if region == "rhine-meuse" else None
    for name, lon, lat in source["probes"]:
        matches = [props for polygon, props in polygons if polygon.covers(Point(lon, lat))]
        out["points"].append({"region": region, "label": name, "lon": lon, "lat": lat,
            "point_selection": "representative candidate location near the screenshot label; water classification is from the same retained public basemap tile",
            "basemap_polygon_water": bool(matches), "water_feature_properties": matches,
            "sea_triangles": mesh_hits(sea, lon, lat) if sea else [],
            "nearest_network_channel": nearest_channel(network, lon, lat)})
    out["sources"][region] = {"basemap_url": source["url"], "basemap_zoom": source["z"],
                              "basemap_metadata": source["metadata"], "cycle": read(ROOT / f"{region}-index.json")["cycle"]}
out["source_hashes"] = {p.name: digest(p) for p in ROOT.iterdir() if p.suffix in (".json", ".geojson", ".mvt", ".py", ".mjs")}
with (ROOT / "point-checks.json").open("x", encoding="utf-8") as stream:
    json.dump(out, stream, indent=2)
for row in out["points"]:
    print(json.dumps({"region": row["region"], "point": row["label"], "water": row["basemap_polygon_water"],
                      "sea": row["sea_triangles"], "network": row["nearest_network_channel"]}))
