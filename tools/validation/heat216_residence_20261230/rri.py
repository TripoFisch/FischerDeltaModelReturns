"""Two locators for RRI. Neither alone is an instrument cross-reference."""

import json
import os
import tomllib
from pathlib import Path

import shapely as sh
from chainage import UTM, points
from pondchannels import ROOT, digest
from pyproj import Transformer

USGS_CODE = "USGS-375747121215401"


def place(pt, lines, details):
    code = details["channel"]
    target = lines[code]
    pos = float(target.project(pt, normalized=True))
    distances = sorted((float(path.distance(pt)), k) for k, path in lines.items())
    return {
        "fraction": pos,
        "line_gap_m": float(target.distance(pt)),
        "hydraulic_m": pos * details["length_m"],
        "near": distances[:4],
        "inside_500m": sum(x <= 500 for x, c in distances),
    }


def run():
    region = Path("regions/sf-bay-delta/overlays.toml")
    assert "CDEC RRI, San Joaquin R at Rough and Ready Island" in region.read_text()
    overlays = tomllib.loads(region.read_text())
    (label,) = [r for r in overlays["landmarks"] if r["id"] == "stockton"]
    current = sh.Point(*UTM(label["lon"], label["lat"]))
    filename = Path(os.environ["X"]) / "turner/web/sites.json"
    sites = json.loads(filename.read_bytes())["features"]
    (record,) = [item for item in sites if item["properties"]["id"] == USGS_CODE]
    desc = record["properties"]
    assert desc["original_horizontal_datum"] == "NAD83"
    assert desc["horizontal_positional_accuracy"] == "Accurate to + or - 1 min."
    lon, lat = record["geometry"]["coordinates"]
    project = Transformer.from_crs(4269, 32610, always_xy=True).transform
    nearby = sh.Point(*project(lon, lat))
    radii = [
        nearby.distance(sh.Point(*project(lon + x / 60, lat + y / 60)))
        for x, y in [(1, 0), (-1, 0), (0, 1), (0, -1)]
    ]
    geo = Path(os.environ["OPTICS_MAP"])
    lines, _ = points(geo)
    details = json.loads((ROOT / "pondchannels.json").read_bytes())["details"]["RRI"]
    results = {
        "assessment": details,
        "source": digest(filename),
        "shape": digest(geo),
        "overlay": digest(region),
        "location": {
            k: desc[k]
            for k in (
                "id",
                "monitoring_location_name",
                "horizontal_positional_accuracy",
                "original_horizontal_datum",
            )
        },
        "landmark_lonlat": [label["lon"], label["lat"]],
        "usgs_lonlat": [lon, lat],
        "one_minute_m": radii,
        "separation_m": float(current.distance(nearby)),
        "positions": {
            "landmark": place(current, lines, details),
            "usgs": place(nearby, lines, details),
        },
        "verified_equivalent": False,
    }
    (Path(os.environ["U"]) / "rri.json").write_text(
        json.dumps(results, allow_nan=False, indent=2) + "\n"
    )
    print(results["positions"], radii, results["separation_m"])


if __name__ == "__main__":
    run()
