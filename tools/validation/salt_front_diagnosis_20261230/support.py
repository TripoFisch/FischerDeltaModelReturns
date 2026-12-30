"""Check same-code geographic support without moving gauges or using outcomes."""

import csv
import json
import sys
import tomllib
from pathlib import Path

import shapely as sh
from chainage import UTM, points

BASE = Path(__file__).resolve().parent.parent
REGION = BASE.parents[1] / "regions/sf-bay-delta"


def coordinates():
    data = tomllib.loads((REGION / "overlays.toml").read_text())
    lookup = {}
    for row in data["stations"]:
        key = row["site"]
        position = row["lon"], row["lat"], "overlay station"
        assert key not in lookup or position == lookup[key]
        lookup[key] = position
    for row in data["isohalines"]:
        if row["id"] == "x2":
            for record in row["anchors"]:
                lookup.setdefault(
                    record["site"], (record["lon"], record["lat"], "X2 anchor")
                )
    audit = json.loads((BASE / "bay_montezuma_20261229/audit.json").read_bytes())
    for key, g in audit["gauges"].items():
        lookup[key] = g["longitude"], g["latitude"], "CDEC station metadata"
    return lookup


def position(row, coords, paths, lengths):
    key = row["site"]
    channel = int(row["channel"])
    fraction = float(row["fraction"])
    axis = paths[channel]
    sample = sh.Point(float(row["easting"]), float(row["northing"]))
    delta = sample.distance(axis.interpolate(fraction, normalized=True))
    result = {"site": key, "channel": channel, "axis_reproduction_m": round(delta, 3)}
    if key not in coords:
        return dict(result, source="no same code match")
    x, y, source = coords[key]
    p = sh.Point(*UTM(x, y))
    near = min(paths, key=lambda i: paths[i].distance(p))
    return dict(
        result,
        source=source,
        lon=x,
        lat=y,
        sample_gap_m=round(sample.distance(p), 2),
        channel_gap_m=round(axis.distance(p), 2),
        along_hydraulic_m=round(
            (axis.project(p, normalized=True) - fraction) * lengths[channel], 2
        ),
        nearest_channel=near,
        nearest_gap_m=round(paths[near].distance(p), 2),
    )


if __name__ == "__main__":
    coords = coordinates()
    paths, lengths = points(Path(sys.argv[1]))
    with (BASE / "bay_reaches_20261229/aligned-locations.csv").open() as f:
        rows = [position(row, coords, paths, lengths) for row in csv.DictReader(f)]
    assert len({r["site"] for r in rows}) == len(rows) == 43
    w = csv.DictWriter(
        sys.stdout, fieldnames=list(max(rows, key=len)), lineterminator="\n"
    )
    w.writeheader()
    w.writerows(rows)
