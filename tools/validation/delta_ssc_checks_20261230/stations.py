"""Compare configured stations and channel chainages with the independently retained map."""
import json
import sys
import tomllib
from pathlib import Path

import fdmr_geo
from check import CONFIG, sha


def distances(path):
    g = json.loads(path.read_bytes())
    overlays = CONFIG.parent / "overlays.toml"
    stations = {s["site"]: s for s in tomllib.loads(overlays.read_text())["stations"]}
    channels = tomllib.loads(CONFIG.read_text())["sediment_checks"]
    tests = {}
    for spec in channels:
        st = stations[spec["site"]]
        xy = st["lon"], st["lat"]
        match = {}
        for elem, line in zip(g["elements"], g["lines"], strict=True):
            if len(line) < 2:
                continue
            _, _, off, along = fdmr_geo.nearest_on_line([tuple(p) for p in line], xy)
            if elem["id"] == spec["channel"]:
                extent = elem["end_m"] - elem["start_m"]
                scaled = along * extent / fdmr_geo.along(line)[-1]
            match[elem["id"]] = off
        closest = min(match, key=match.get)
        tests[spec["site"]] = dict(channel=spec["channel"], station_xy=xy,
                                  station_distance_m=match[spec["channel"]],
                                  closest=closest, nearest_distance_m=match[closest],
                                  projected_distance_m=scaled, output_distance_m=spec["distance"]*.3048)
    return dict(geometry_sha256=sha(path), overlays_sha256=sha(overlays), stations=tests)


if __name__ == "__main__":
    print(json.dumps(distances(Path(sys.argv[1])), indent=2))
