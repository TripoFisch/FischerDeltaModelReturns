"""Test synchronous and map-shifted thermometer changes without using future data."""

import json
import sys
import tomllib
from contextlib import closing
from pathlib import Path

import numpy as np
from mixture import KEYS, REGION, connect, day_mean, digest, load, upstream

PAIRS = {"feather": ("GRL", "FTA", "FOW"), "american": ("11446500", "11446700", "11446980")}


def project(line, point):
    lat = point["lat"]
    coords = (np.array(line["coords"]) - [point["lon"], lat]) * [111320 * np.cos(np.deg2rad(lat)), 111320]
    along = np.array(line["chainage_m"])
    a = coords[:-1]
    diff = np.diff(coords, axis=0)
    t = np.clip(-np.sum(a * diff, axis=1) / np.maximum(1e-12, np.sum(diff * diff, axis=1)), 0, 1)
    offset = np.linalg.norm(a + diff * t[:, None], axis=1)
    i = int(np.argmin(offset))
    return float(along[i] + t[i] * (along[i + 1] - along[i])), float(offset[i])


def signature(values, earlier, later):
    start = day_mean(values, earlier)
    end = day_mean(values, later)
    return end - start if start is not None and end is not None else None


def compare(db, reach, records, issue, base):
    chart = load(REGION / (reach + ".json"))
    sites = PAIRS[reach]
    primary = sites[0]
    temps = {}
    details = {}
    for s in sites:
        (station,) = [v for v in records if v["reach"] == reach and v["site"] == s]
        position, offset = project(chart, station)
        v, info = upstream(db, s, "water_temperature", issue)
        assert station["source"] == info["source"]
        details[s] = {"name": station["name"], "position": position, "offset": offset, "support": info}
        if offset > 2000:
            v = np.full_like(v, np.nan)
        temps[s] = v
    tau = base["lag_h"]
    lag = {
        s: round((base["distance_m"] + details[primary]["position"] - r["position"]) / 1800)
        for s, r in details.items()
    }
    assert lag[primary] == tau and min(lag.values()) > 0 and max(lag.values()) <= 144
    for s, v in temps.items():
        details[s].update(
            hours=lag[s], same=signature(v, tau, 0), travel=signature(v, lag[s], lag[s] - min(lag.values()))
        )
    assert details[primary]["same"] == base["change"][-1]
    return details


def run(archive, out):
    inventory = REGION / "region.toml"
    records = tomllib.loads(inventory.read_text())["stations"]
    earlier = load(out / "supply.json")["starts"]
    found = {}
    with closing(connect(archive)) as db:
        for d in KEYS:
            prior = earlier[d]
            found[d] = {k: compare(db, k, records, prior["issue"], prior["path"]["branch"][k]) for k in PAIRS}
            for k, group in found[d].items():
                print(d, k, [(s, v["same"], v["travel"]) for s, v in group.items()])
    (out / "neighbors.json").write_text(
        json.dumps({"registry": digest(inventory), "records": found}, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
