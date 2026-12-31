"""Read both materialized DWR tidefiles without using observation values."""
from __future__ import annotations

import argparse
from pathlib import Path
import time

import h5py
import numpy as np
from fdmr_plugins.dsm2 import qual_driver as qd

from entrance import CASES, CROSSING, FOOT, HERE, checked, digest, interpolate, read, require, write

FILES = {
    "frozen-20261204": "8984f98b26ec424b139b47cc23db3db5671a54d2d238b6a55eb5cb676a98a7dd",
    "nov19-frozen": "2460462eefff785752b40921a5aad86901ff680839238d56c0a8a725ea8e995d",
}


def package(folder, label):
    materialized = folder / "materialization.json"
    require(digest(materialized) == FILES[label], "package index")
    data = read(materialized)
    require(len(data["files"]) == 53 and data["hydraulic_changes"] ==
            "Only hydro/input/oprule_time_series FILE references were relocated", "input count or changes")
    for rel, entry in data["files"].items():
        path = folder / rel
        require(path.resolve().is_relative_to(folder.resolve()) and path.stat().st_size == entry["bytes"] and
                digest(path) == entry["sha256"], "input changed " + rel)
    hydro, = [p for p in data["files"] if p.endswith(".h5")]
    path = folder / hydro
    grid = qd.grid(path)
    channel = grid.channel_ids.index(183)
    require((grid.node_ids[grid.net.up[channel]], grid.node_ids[grid.net.down[channel]]) == (149, 58) and
            abs(grid.net.length[channel] - read(CROSSING)["axes"]["model"]["length_m"]) < .1,
            "different channel")
    with h5py.File(path, "r") as f:
        ident = f["hydro"].attrs["Hydro Version"].decode()
        require(ident == "v8.5.1" and int(f["hydro/geometry/channel_number"][channel]) == 183,
                "different HYDRO")
        first = f["hydro/data/channel flow"]
        for name in ("channel flow", "channel avg area", "channel stage"):
            ds = f["hydro/data/" + name]
            require(ds.shape[:2] == first.shape[:2] and qd.tidefile_start(ds.attrs["start_time"][0]) ==
                    grid.t0 and int(qd.interval_s(ds.attrs["interval"][0])) == grid.dt == 300, "clock")
        end = grid.t0 + grid.dt * (len(first) - 1)
    receipt = dict(files=len(data["files"]), package=data["package_manifest_sha256"],
                   manifest=FILES[label], hydro=data["files"][hydro], version=ident,
                   channel=183, up=149, down=58, time_start=grid.t0, time_end=end, step_s=300)
    return path, grid, channel, receipt


def calculate(file, grid, channel, targets, issue):
    pos = read(CROSSING)["axes"]["reference"]["fraction"]
    offset = (issue - grid.t0) // grid.dt
    stop = offset + 3 * len(targets)
    require(offset >= 0 and grid.t0 + offset * grid.dt == issue, "unaligned start")
    np.testing.assert_array_equal(targets, grid.t0 + grid.dt * np.arange(offset + 3, stop + 1, 3))
    take = slice(offset+1, stop+1)
    with h5py.File(file, "r") as f:
        g = f["hydro/data"]
        heads = g["channel flow"][take, channel, :].astype(float)
        area = g["channel avg area"][take, channel].astype(float)
        level = g["channel stage"][take, channel, :].astype(float)
    require(np.all(area > 0) and heads.shape == (len(targets) * 3, 2), "missing area")
    # Cross-check model-native US units against the established SI transport reader.
    with qd._records(file, grid) as reader:
        for index in (0, len(heads)-1):
            q, v, *_ = reader(offset + 1 + index, offset + 2 + index)
            np.testing.assert_allclose(heads[index] * FOOT**3, q[0, channel], rtol=1e-12)
            np.testing.assert_allclose(area[index] * FOOT**2, v[0, channel] / grid.net.length[channel], rtol=1e-12)
    flow = interpolate(heads, pos)
    records = dict(time=targets, flow=flow[2::3], up=heads[2::3, 0], down=heads[2::3, 1],
                   velocity=(flow / area)[2::3], quarter=flow.reshape(-1, 3).mean(axis=1),
                   stage=interpolate(level, pos)[2::3])
    require(all(len(y) == len(targets) and np.isfinite(y).all() for y in records.values()), "unusable estimate")
    return records


def seal(store, archive, own, out):
    original = read(HERE / "entrance-lock.json")
    require(original == read(own / "entrance-lock.json"), "pre-collection lock")
    out.mkdir(exist_ok=False)
    inputs, runs = {}, {}
    for tag in FILES:
        file, grid, j, pact = package(store / tag, tag)
        inputs[tag] = pact
        for key in CASES:
            if (key == "nov19") != (tag == "nov19-frozen"):
                continue
            old = original["runs"][key]
            meta = read(checked(archive, key, "-warm.json"))
            require(meta["package"] == pact["package"] and meta["cache"] == old["cache"] and
                    pact["time_start"] <= old["issue"] < old["end"] <= pact["time_end"], "common inputs")
            own_file = own / (key + ".npz")
            require(digest(own_file) == old["sha256"], "changed estimates")
            with np.load(own_file) as z:
                targets = z["time"]
            data = calculate(file, grid, j, targets, old["issue"])
            f = out / (key + ".npz")
            np.savez_compressed(f, **data)
            runs[key] = dict(source=tag, issue=old["issue"], end=old["end"], targets=len(targets), sha256=digest(f))
            print(key, len(targets), flush=True)
    write(out / "hydro-lock.json", dict(inputs=inputs, runs=runs, locked=int(time.time()),
                                        code=digest(Path(__file__)), own=digest(HERE / "entrance-lock.json")))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("store", "archive", "own", "out"):
        p.add_argument(k, type=Path)
    seal(**vars(p.parse_args()))
