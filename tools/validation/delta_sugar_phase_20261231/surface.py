"""Recover the original Sturgeon surfaces. Never accept a different water history."""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys
import time

import fdmr_py
import h5py
import numpy as np
import forecast_origin
from fdmr_plugins.dsm2 import network, operate, qual_driver as qd, shadow_transport
from fdmr_plugins.transport import state
from fdmr_runner import shadow

HERE = Path(__file__).resolve().parent
SUGAR = HERE.parent / "delta_sugar_cut_20261231"
sys.path.insert(0, str(SUGAR))
from entrance import CASES, FOOT, checked, digest, read, require, write, interpolate
from hydro_pair import package

MAP = HERE.parent / "delta_cross_site_20261231/receipt.json"
SITES = {"SGA": 183, "OLD": 71, "ORX": 60, "DGL": 205, "GLE": 206, "TPP": 185}
NATIVE = "bbe66b6114f4f7d1691a551716a0af36b20d783024273be9f518ce261e118761"
CODE = {
    "forecast_origin.py": "e631cb5d35d28eea3bec73d253975c876cd83a28bdc916235cd43d725ece711a",
    "qual_driver.py": "506543c22aedea5569c7bacd7370fb7e1104a2c251ef4a9d8fcbf71aa89bf6ce",
    "operate.py": "3d6238f7fe715c23271dead766f40d46a6aa3e45e1b09e68a9c62b2e45dff0c6",
    "state.py": "e2aff006619e3af6c409356fc309cdd4732552ec7b1e176be9f856ecbe643572",
    "shadow.py": "703603261ee78a612487d1485d9982beda9a2a28910dd5691876a52a580c2e9f",
}


def environment():
    lib = Path(fdmr_py.__file__).with_name("fdmr_py.abi3.so")
    require(digest(lib) == NATIVE, "historical compiled solver required")
    for module in (forecast_origin, qd, operate, state, shadow):
        path = Path(module.__file__)
        require(digest(path) == CODE[path.name], "historical source required " + path.name)


def stations():
    site = read(SUGAR / "crossing.json")["axes"]["model"]
    points = {"SGA": dict(site, fraction=float(site["fraction"]))}
    for code, link in read(MAP)["mapping"].items():
        if code not in SITES:
            continue
        entry = link["model"]
        require(link["eligible"] and SITES[code] == link["channel"] and entry["assignment_m"] <= 100, "station")
        fraction = entry["projected_m"] / entry["length_m"]
        alt = link["reference"]
        require(0 < fraction < 1 and abs(fraction - alt["projected_m"] / alt["length_m"]) < 1e-8, "chainage")
        points[code] = dict(entry, channel=link["channel"], fraction=fraction)
    require(set(SITES) == set(points), "incomplete locations")
    return points


def blend(profile, fraction):
    """Both hydrodynamic grids use uniformly spaced computational points."""
    x = fraction * (profile.shape[1] - 1)
    left = int(x)
    require(0 <= left < profile.shape[1] - 1, "coordinate outside profile")
    return interpolate(profile[:, left:left+2], x - left)


def recover(folder, tf, base, start, steps, first):
    tool = str(folder / "runtime/dsstool")
    net, hydro = network.read(tf, first, steps)
    net, run, op, specs = operate.prepare(tf, net, hydro, first, tool)
    net, run = deepcopy((net, run))
    del hydro
    date = datetime.fromtimestamp(start, timezone.utc).date()
    rivers, _, _ = shadow.expand(net, run, op, folder / "region", date)
    op.sv = operate.solver(net, run, specs)
    operate.run_up(op, tf, first)
    z, q, budget, points = operate.simulate(op, run, specs, first, points=True)
    del z, q
    joins = {r["reach"]: r["node"] for r in rivers}
    grid = shadow_transport._solver_grid(base, net, run, joins, specs["gates"])
    water = state.from_solver(net, run, budget, points, operate.pool_sizes(net, specs), qd.qext_pools(grid))
    return points, grid, water


def exact_water(water):
    check = {}
    for key in ("flow", "volume", "pool_volume", "opening_flow", "qext"):
        check[key] = forecast_origin.array_digest(getattr(water, key))
    for key in ("basin_volume", "basin_flow"):
        check[key] = [forecast_origin.array_digest(v) for v in getattr(water, key)]
    return check


def references(tf, base, locations, target):
    data = {}
    errors = {}
    with h5py.File(tf, "r") as h:
        graph = h["hydro/geometry"]
        table = graph["hydro_comp_point"][:]
        model = h["hydro/data"]
        for field in ("inst water surface", "inst flow", "channel stage"):
            ds = model[field]
            require(qd.tidefile_start(ds.attrs["start_time"][0]) == base.t0 and
                    int(qd.interval_s(ds.attrs["interval"][0])) == base.dt == 300, "wrong clock")
        for code, row in locations.items():
            j = base.channel_ids.index(row["channel"])
            pos = row["fraction"]
            require(base.node_ids[base.net.up[j]] == row["up"] and base.node_ids[base.net.down[j]] == row["down"],
                    "archived channel endpoints")
            cp = table[table["channel"] == j + 1]
            indices = cp["comp_index"] - 1
            np.testing.assert_array_equal(np.diff(indices), 1)
            np.testing.assert_allclose(cp["distance"] * FOOT, np.linspace(0, row["length_m"], len(cp)), atol=.1)
            ix = slice(indices[0], indices[-1] + 1)
            levels = model["inst water surface"][target, ix].astype(float)
            bed = graph["channel_bottom"][:, j].astype(float)
            ends = model["channel stage"][target, j].astype(float) + bed
            delta = float(abs(ends - levels[:, [0, -1]]).max())
            require(delta < .001, "stage is depth over bed " + code)
            errors[code] = delta
            data[code + "_dsm2"] = blend(levels, pos)
            data[code + "_dsm2_ends"] = interpolate(ends, pos)
            if code == "SGA":
                data["instant_dsm2"] = blend(model["inst flow"][target, ix].astype(float), pos)
    return data, errors


def replay(store, inputs, previous, stage, key):
    environment()
    out = stage / key
    out.mkdir(exist_ok=False, parents=True)
    old = read(SUGAR / "entrance-lock.json")["runs"][key]
    reference = read(SUGAR / "hydro-lock.json")
    spec = read(checked(inputs, key, "-warm.json"))
    require(spec["cache"] == old["cache"] and spec["origin"] == old["issue"] and spec["end"] == old["end"],
            "changed start")
    label = reference["runs"][key]["source"]
    folder = (store / label).resolve()
    tf, base, _, files = package(folder, label)
    require(files == reference["inputs"][label] and files["package"] == spec["package"], "forcing support")
    start = spec["origin"] - spec["issue"] * 300
    first = (start - base.t0) // 300
    steps = (spec["end"] - start) // 300
    require(first > 0 and first * 300 + base.t0 == start and start + 300 * steps == spec["end"], "warm up")
    sites = stations()
    take = slice(spec["issue"] + 3, steps + 1, 3)
    control, err = references(tf, base, sites, slice(take.start + first, take.stop + first, 3))
    times = np.arange(spec["origin"] + 900, spec["end"] + 1, 900)
    print(key, "base forcing and endpoint checks passed", flush=True)
    points, grid, water = recover(folder, tf, base, start, steps, first)
    hashes = exact_water(water)
    require(hashes == spec["water"], "historical water mismatch " + str(
        [k for k in hashes if hashes[k] != spec["water"][k]]))
    require(water.t0 == start and water.dt == 300, "time basis")
    data = dict(control, times=times)
    for code, row in sites.items():
        j = grid.channel_ids.index(row["channel"])
        require((grid.node_ids[grid.net.up[j]], grid.node_ids[grid.net.down[j]]) == (row["up"], row["down"]),
                "Sturgeon channel orientation")
        profile = points.z[j][take].astype(float) / FOOT
        data[code + "_sturgeon"] = blend(profile, row["fraction"])
        data[code + "_sturgeon_ends"] = interpolate(profile[:, [0, -1]], row["fraction"])
        if code == "SGA":
            data["instant_sturgeon"] = blend(points.q[j][take].astype(float), row["fraction"]) / FOOT**3
            oldfile = previous / "sealed" / (key + ".npz")
            require(digest(oldfile) == old["sha256"], "previous record")
            with np.load(oldfile) as prior:
                np.testing.assert_array_equal(prior["time"], times)
                np.testing.assert_array_equal(prior["flow"],
                                              interpolate(water.flow[take, j].astype(float), row["fraction"]))
    require(all(y.shape == times.shape and np.all(np.isfinite(y)) for y in data.values()), "incomplete trace")
    target = out / "levels.npz"
    np.savez_compressed(target, **data)
    receipt = dict(issue=spec["origin"], end=spec["end"], case=key, package=label, input=spec["cache"],
                   water=hashes, height_error_ft=err, targets=len(times), sha256=digest(target),
                   source=digest(Path(__file__)), received=int(time.time()))
    write(out / "receipt.json", receipt)
    print(key, "verified original water", receipt["sha256"], flush=True)


def seal(stage, inputs):
    runs = {}
    for key in CASES:
        proof = read(stage / key / "receipt.json")
        require(proof["source"] == digest(Path(__file__)) and proof["water"] == read(
            checked(inputs, key, "-warm.json"))["water"], "inconsistent study")
        require(proof["sha256"] == digest(stage / key / "levels.npz"), "changed record")
        runs[key] = proof
    write(stage / "levels-lock.json", dict(runs=runs, native=NATIVE, code=CODE, positions=stations(),
                                          previous=digest(SUGAR / "hydro-lock.json"), sealed=int(time.time())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=(*CASES, "seal"))
    for name in ("store", "inputs", "previous", "stage"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    if args.case == "seal":
        seal(args.stage, args.inputs)
    else:
        replay(args.store, args.inputs, args.previous, args.stage, args.case)
