"""Seal six independent historic channel estimates before reading observations."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import pickle
import time

import numpy as np
from fdmr_plugins.dsm2 import qual_driver as qd

from profile_ec import Locations

HERE = Path(__file__).resolve().parent
V = HERE.parent
SOURCE = V / "bay_channels_20261229/case-inputs.json"
STATIONS = V / "delta_cross_site_20261231/receipt.json"
CASES = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")
ARMS = ("channel", "legacy", "cell", "linear", "direction", "projected")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, data):
    with path.open("x") as f:
        json.dump(data, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def checked(folder, key, suffix):
    f = folder / key / (key + suffix)
    entry = read(SOURCE)["hypothesis/" + key + "/" + f.name]
    require(entry["bytes"] == f.stat().st_size and digest(f) == entry["sha256"], "changed source " + key)
    return f


def solve(folder, key):
    meta = read(checked(folder, key, "-warm.json"))
    # Only use locally trusted archives with previously published digests.
    cache = checked(folder, key, ".cache")
    with cache.open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == meta["cache"], "cache")
        f.seek(0)
        water, forcing, grid, at, last, block, clock, given, held = pickle.load(f)[:9]
    require(clock[at] == meta["origin"] and clock[last] == meta["end"], "times")
    require(water.dt == 300 and at % 3 == last % 3 == 0 and np.all(np.diff(clock) == 300), "grid")
    require((last - at) * water.dt <= 336 * 3600 and at == meta["issue"], "duration")

    mapping = read(STATIONS)["mapping"]
    by_name = {spec["name"]: s for s, spec in mapping.items()}
    stations = given + held
    names = [name for name, _, _ in stations]
    require(names == meta["names"] and set(names) == set(by_name) and len(names) == 43, "catalog")
    sites = [by_name[n] for n in names]
    projected = []
    for site, (_, channel, position) in zip(sites, stations, strict=True):
        ref = mapping[site]
        line = ref["model"]
        require(grid.channel_ids[channel] == ref["channel"], "wrong channel " + site)
        require(abs(position - ref["distance_m"]) < 1e-4, "wrong chainage " + site)
        require(grid.node_ids[grid.net.up[channel]] == line["up"] and
                grid.node_ids[grid.net.down[channel]] == line["down"], "changed orientation")
        require(abs(grid.net.length[channel] - line["length_m"]) < .1, "length")
        along = line.get("projected_m")
        projected.append(None if along is None else grid.net.length[channel] * (along / line["length_m"]))

    channels = np.array([j for _, j, _ in stations])
    points = Locations(grid.net, channels, [x for _, _, x in stations])
    times = clock[at + 3:last + 1:3]
    values = {k: np.full((len(times), len(names)), np.nan) for k in (*ARMS, "flow")}
    done = np.zeros(len(times), dtype=bool)

    def observe(r, b, *_):
        if (r - at) % 3:
            return
        k = (r - at) // 3 - 1
        require(0 <= k < len(times) and times[k] == clock[r] and not done[k], "sample clock")
        mass = np.bincount(b.net.channel_of, b.c * b.v)
        volume = np.bincount(b.net.channel_of, b.v)
        require(np.all(volume[channels] > 0) and np.all(b.v[points.i] > 0), "dry")
        values["channel"][k] = mass[channels] / volume[channels]
        values["legacy"][k] = [b.at(j, x) for _, j, x in stations]
        values["projected"][k] = [b.at(j, x) if x is not None else np.nan
                                  for j, x in zip(channels, projected, strict=True)]
        for field, vector in zip(("cell", "linear", "direction", "flow"),
                                 points.read(b, water.flow[r - 2:r + 1], 900), strict=True):
            values[field][k] = vector
        done[k] = True

    _, _, _, balance = qd.run(water, forcing, grid, at, last, [], every=last + 1,
                              tally=observe, start=block)
    scale = max(abs(balance["mass_start"]) + abs(balance["in"]), 1.)
    residual = abs(balance["unaccounted"]) / scale
    require(residual < 1e-7 and done.all(), "inventory or missing sample")
    for field, values_at in values.items():
        mask = np.array([x is not None for x in projected]) if field == "projected" else np.ones(len(sites), bool)
        require(np.all(np.isfinite(values_at[:, mask])), "invalid " + field)
        if field != "flow":
            require(values_at[:, mask].min() >= -1e-8, "negative " + field)
    meta = dict(cache=meta["cache"], issue=int(clock[at]), end=int(clock[last]), targets=len(times),
                relative_inventory_residual=float(residual), historical_analysis_sites=len(given),
                reserved_sites=len(held))
    return dict(times=times, sites=np.asarray(sites), **values), meta


def seal(folder, output):
    output.mkdir(exist_ok=False)
    report = {}
    for key in CASES:
        values, meta = solve(folder, key)
        file = output / (key + ".npz")
        np.savez_compressed(file, **values)
        report[key] = dict(**meta, sha256=digest(file))
        print(key, meta, flush=True)
    dependencies = {p.name: digest(p) for p in (Path(__file__), HERE / "profile_ec.py", HERE / "compare.py",
                                                SOURCE, STATIONS)}
    write(output / "sealed.json", dict(runs=report, dependencies=dependencies, sealed=int(time.time())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    seal(args.archive, args.output)
