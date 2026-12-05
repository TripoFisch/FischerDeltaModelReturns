"""Mapped potential footprint, not observed wet area or connected storage."""

import hashlib
import html
import json
import re
import tarfile
from pathlib import Path

import numpy as np
from pyproj import Geod, Transformer
from shapely.geometry import Point, Polygon, mapping, shape
from shapely.geometry.polygon import orient
from shapely.ops import transform, unary_union


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def coordinates(audit_path, archive_path, stations):
    audit = json.loads(Path(audit_path).read_text())
    if sha(archive_path) != audit["archive_sha256"]:
        raise ValueError("Archived metadata bytes changed")
    locations = {}
    with tarfile.open(archive_path, "r:gz") as archive:
        for station in stations:
            receipt = audit["stations"][station]["receipt"]
            raw = archive.extractfile(receipt["path"]).read()
            if hashlib.sha256(raw).hexdigest() != receipt["sha256"]:
                raise ValueError("Station metadata changed")
            text = re.sub(
                r"\s+",
                " ",
                html.unescape(
                    re.sub("<[^>]+>", " ", raw.decode("utf-8", errors="replace"))
                ),
            )
            lat = re.findall(r"Latitude\s+(-?\d+\.\d+)", text)
            lon = re.findall(r"Longitude\s+(-?\d+\.\d+)", text)
            if len(lat) != 1 or len(lon) != 1:
                raise ValueError("Station coordinate parsing ambiguous")
            locations[station] = [float(lon[0]), float(lat[0])]
    return locations


def partition(footprint, points):
    """Exact Euclidean nearest-station half-plane intersection in metric CRS."""
    bounds = footprint.bounds
    radius = 10 * np.hypot(bounds[2] - bounds[0], bounds[3] - bounds[1])
    areas = {}
    shapes = {}
    for name, here in points.items():
        cell = footprint
        here = np.asarray(here, float)
        for other, there in points.items():
            if name == other:
                continue
            there = np.asarray(there, float)
            norm = np.linalg.norm(there - here)
            if norm == 0:
                raise ValueError("Distinct station positions required")
            direction = (there - here) / norm
            tangent = np.array([-direction[1], direction[0]])
            mid = (here + there) / 2
            half = Polygon(
                [
                    mid - radius * tangent,
                    mid + radius * tangent,
                    mid + radius * tangent - 2 * radius * direction,
                    mid - radius * tangent - 2 * radius * direction,
                ]
            )
            cell = cell.intersection(half)
        areas[name] = cell.area
        shapes[name] = cell
    if abs(sum(areas.values()) - footprint.area) > 1e-9 * footprint.area:
        raise ValueError("Spatial partition area failed")
    return areas, shapes


def prepare(folder, audit, archive, plan):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text())
    for row in manifest:
        if "path" in row and sha(folder / row["path"]) != row["sha256"]:
            raise ValueError("Geometry source changed")
    data = json.loads((folder / "sutter_polygons.json").read_text())
    if (
        data.get("type") != "FeatureCollection"
        or len(data["features"]) != plan["footprint"]["expected_features"]
    ):
        raise ValueError("Expected exactly the declared bypass polygons")
    polygons = []
    for feature in data["features"]:
        if feature["properties"]["Feature_Name"] != plan["footprint"]["feature_name"]:
            raise ValueError("Wrong bypass identity")
        poly = shape(feature["geometry"])
        if not poly.is_valid or poly.is_empty:
            raise ValueError("Invalid source polygon; no silent repair")
        polygons.append(poly)
    geographic = unary_union(polygons)
    forward = Transformer.from_crs(4326, 3310, always_xy=True).transform
    backward = Transformer.from_crs(3310, 4326, always_xy=True).transform
    metric = transform(forward, geographic)
    locations = coordinates(audit, archive, plan["stations"])
    points = {k: forward(*p) for k, p in locations.items()}
    areas, parts = partition(metric, points)
    geod = Geod(ellps="WGS84")
    geodesic = sum(
        abs(geod.geometry_area_perimeter(orient(p, sign=1.0))[0])
        for p in (
            geographic.geoms if geographic.geom_type == "MultiPolygon" else [geographic]
        )
    )
    receipt = {
        "area_m2_epsg3310": metric.area,
        "area_m2_wgs84_geodesic": geodesic,
        "reported_attribute_area_m2": sum(
            f["properties"]["Area_Acres"] for f in data["features"]
        )
        * 4046.8564224,
        "geographic_bounds_lon_lat": list(geographic.bounds),
        "station_coordinates_lon_lat": locations,
        "nearest_station_partition_area_m2": areas,
        "station_distance_to_mapped_footprint_m": {
            k: Point(v).distance(metric) for k, v in points.items()
        },
        "source_polygon_ids": [f["properties"]["OBJECTID"] for f in data["features"]],
        "overlap_area_m2": sum(transform(forward, p).area for p in polygons)
        - metric.area,
        "partition_area_error_m2": sum(areas.values()) - metric.area,
        "source_manifest": manifest,
        "coordinate_source_sha256": sha(archive),
        "meaning": "Historical potential footprint and fixed geographic interpolation regions. Neither area nor partition is an observed connected wet-storage volume.",
    }
    features = [
        {
            "type": "Feature",
            "properties": {"station": name, "area_m2": areas[name]},
            "geometry": mapping(transform(backward, p)),
        }
        for name, p in parts.items()
    ]
    return receipt, {"type": "FeatureCollection", "features": features}
