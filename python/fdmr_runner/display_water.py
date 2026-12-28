"""Validated, display-only water support; never changes model geometry or state."""

from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import tomllib


def validate(data: dict) -> None:
    if data.get("schema") != 1 or data.get("scope") != "display-only":
        raise ValueError("display water requires schema 1 and display-only scope")
    reaches = data.get("reaches")
    if not isinstance(reaches, list) or not reaches or any(not isinstance(r, str) or not r for r in reaches) or len(set(reaches)) != len(reaches):
        raise ValueError("display water requires unique reach ids")
    bbox = data.get("coverage_bbox", [])
    if len(bbox) != 4 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in bbox):
        raise ValueError("display water requires a finite coverage bbox")
    w, s, e, n = bbox
    if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
        raise ValueError("display water coverage bbox is not ordered longitude/latitude")
    provenance = data.get("provenance", {})
    if not isinstance(provenance, dict) or not provenance.get("source") or not provenance.get("url"):
        raise ValueError("display water requires source provenance")
    fc = data.get("geojson", {})
    if fc.get("type") != "FeatureCollection" or not isinstance(fc.get("features"), list) or not fc["features"]:
        raise ValueError("display water requires polygon features")
    for feature in fc["features"]:
        geo = feature.get("geometry", {})
        if feature.get("type") != "Feature" or geo.get("type") not in {"Polygon", "MultiPolygon"}:
            raise ValueError("display water accepts only Polygon/MultiPolygon features")
        polygons = [geo.get("coordinates")] if geo["type"] == "Polygon" else geo.get("coordinates")
        if not isinstance(polygons, list) or not polygons:
            raise ValueError("display water polygon is empty")
        for polygon in polygons:
            if not isinstance(polygon, list) or not polygon:
                raise ValueError("display water polygon has no rings")
            for ring in polygon:
                if not isinstance(ring, list) or len(ring) < 4 or ring[0] != ring[-1]:
                    raise ValueError("display water ring must be closed")
                for p in ring:
                    if not isinstance(p, list) or len(p) != 2 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in p):
                        raise ValueError("display water needs finite longitude/latitude pairs")
                    if not (w - 1e-6 <= p[0] <= e + 1e-6 and s - 1e-6 <= p[1] <= n + 1e-6):
                        raise ValueError("display water polygon exceeds declared coverage")
    for line in data.get("waterway_lines", []):
        if not isinstance(line, list) or len(line) < 2:
            raise ValueError("mapped waterway requires at least two points")
        for p in line:
            if (not isinstance(p, list) or len(p) != 2
                    or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in p)
                    or not (w <= p[0] <= e and s <= p[1] <= n)):
                raise ValueError("invalid mapped waterway coordinate")
    for item in data.get("unmodelled_connections", []):
        if item.get("reach") not in reaches or not item.get("name") or not item.get("detail"):
            raise ValueError("unmodelled connection requires reach, name and explanation")
        if not all(isinstance(item.get(k), (int, float)) and math.isfinite(item[k]) for k in ("lon", "lat")):
            raise ValueError("unmodelled connection requires finite coordinates")


def read(region_dir: Path) -> dict | None:
    """A configured asset must validate; absence alone means legacy behavior."""
    source = Path(region_dir) / "display_water.json"
    if not source.exists():
        return None
    data = json.loads(source.read_text(encoding="utf-8"))
    validate(data)
    return data


def publish(region_dir: Path, cycle_dir: Path, index: dict) -> None:
    """Copy reviewed bytes when applicable; river-only hindcasts need no tidal mask."""
    source = Path(region_dir) / "display_water.json"
    data = read(region_dir)
    if data is None:
        return
    declared = {r["id"] for r in index["reaches"]}
    masked = set(data["reaches"])
    # Nightly river replays deliberately omit tidal/sea reaches. Their region's
    # mask has no ambient symbols to constrain in that cycle. Still validate
    # the asset above, and refuse a missing mask target in live or mixed cycles.
    if index.get("hindcast") and masked.isdisjoint(declared):
        return
    if not masked <= declared and (region_dir / "region.toml").is_file():
        # The Bay–Delta asset covers both the routed rivers and the externally
        # supplied meshes. River-only replays and cycles awaiting a mesh can
        # use the same banks. Check against the full registry before subsetting
        # so a misspelled reach can never silently disappear.
        config = tomllib.loads((region_dir / "region.toml").read_text(encoding="utf8"))
        known = {r["id"] for r in config["reaches"]}
        rivers = {r["id"] for r in config["reaches"] if r["kind"] == "river-routing"}
        if masked <= known and declared <= known and rivers & declared & masked and rivers <= masked:
            data["reaches"] = [r for r in data["reaches"] if r in declared]
            data["unmodelled_connections"] = [
                c for c in data.get("unmodelled_connections", []) if c["reach"] in declared
            ]
            (cycle_dir / "display_water.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf8")
            index["display_water"] = "display_water.json"
            return
    if not masked <= declared:
        raise ValueError("display water names a reach absent from this cycle")
    shutil.copyfile(source, Path(cycle_dir) / "display_water.json")
    index["display_water"] = "display_water.json"
