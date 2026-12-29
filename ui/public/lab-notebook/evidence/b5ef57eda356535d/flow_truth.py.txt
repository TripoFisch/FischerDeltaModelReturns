"""Public provisional USGS discharge is evaluation data only."""

import hashlib
import json
import os
import zipfile
from datetime import datetime
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, Point

from replay_tide import CASES, HERE, WEST, save

ROOT = Path(os.environ["RESEARCH"]) / "input"
SITES = {106: "11313405", 144: "11312676", 310: "11337080", 430: "11455420"}
DAYS = ["2026-08-19", "2026-10-11"]
TRANSFORM = Transformer.from_crs(4326, 26910, always_xy=True).transform
FACTOR = 0.3048**3


def discharge(ch):
    values = {}
    details = {}
    for day in DAYS:
        prefix = "" if ch == 310 else SITES[ch] + "-"
        name = f"usgs-{prefix}{day}.json"
        z = (ROOT / name).read_bytes()
        data = json.loads(z)
        features = data["features"]
        assert not any(e["rel"] == "next" for e in data["links"])
        details[name] = {"sha256": hashlib.sha256(z).hexdigest(), "n": len(features)}
        for r in features:
            p = r["properties"]
            assert (
                p["parameter_code"] == "00060"
                and p["monitoring_location_id"] == "USGS-" + SITES[ch]
            )
            assert p["unit_of_measure"] == "ft^3/s"
            t = int(datetime.fromisoformat(p["time"]).timestamp())
            if p["value"] is None:
                continue
            q = float(p["value"]) * FACTOR
            assert abs(q) < 20000 and (t not in values or values[t] == q)
            values[t] = q
    return values, r["geometry"]["coordinates"], details


def channels():
    p = ROOT / "extract.zip"
    assert (
        hashlib.sha256(p.read_bytes()).hexdigest()
        == "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
    )
    with zipfile.ZipFile(p) as z:
        g = json.loads(z.read("geometry.json"))
    nodes = {e["id"]: Point(TRANSFORM(e["lon"], e["lat"])) for e in g["nodes"]}
    out = {}
    for s, xy in zip(g["elements"], g["lines"], strict=True):
        if len(xy) < 2:
            continue
        line = LineString(list(zip(*TRANSFORM(*np.array(xy).T))))
        n = nodes[s["up"]]
        if Point(line.coords[-1]).distance(n) < Point(line.coords[0]).distance(n):
            line = LineString(line.coords[::-1])
        out[s["id"]] = (s, line)
    return out


def make():
    meta = {}
    geo = channels()
    series = {}
    for ch, id in SITES.items():
        _s, line = geo[ch]
        q, coord, details = discharge(ch)
        point = Point(TRANSFORM(*coord))
        pos = line.project(point) / line.length
        meta[ch] = {
            "site": id,
            "gauge": coord,
            "axis": line.length,
            "offset": line.distance(point),
            "fraction": pos,
            "files": details,
        }
        series[ch] = q
    for c in CASES:
        with np.load(WEST / (c + "-bounded.npz")) as f:
            t = f["t"]
            discharge_m3s = np.array(
                [[series[k].get(i, np.nan) for k in SITES] for i in t]
            )
        np.savez_compressed(
            HERE / (c + "-usgs.npz"), t=t, flow=discharge_m3s, keys=list(SITES)
        )
        print(
            c,
            np.isfinite(discharge_m3s).sum(0),
            np.nanmean(discharge_m3s, axis=0).round(2),
        )
    save("public-flow.json", meta)
    print(
        [(k, round(v["fraction"], 3), round(v["offset"], 1)) for k, v in meta.items()]
    )


if __name__ == "__main__":
    make()
