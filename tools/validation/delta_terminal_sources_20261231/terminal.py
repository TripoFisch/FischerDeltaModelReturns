"""Chemistry-only blind-end replay. Require unmodified, hash-pinned water."""
from __future__ import annotations

import argparse
from copy import deepcopy
from pathlib import Path
import pickle
import sys
import time

import numpy as np
from fdmr_plugins.dsm2 import qual_driver as driver

HERE = Path(__file__).resolve().parent
SAMPLING = HERE.parent / "delta_channel_sampling_20261231"
sys.path.insert(0, str(SAMPLING))
from seal import CASES, STATIONS, checked, digest, read, require, write

ARMS = ("control", "tag", "fresh", "return")
LOCATIONS = ("node", "cell", "legacy", "projected", "channel")
SOURCE = "bc_151"


def forcing(arm, source, port, prior, first):
    """Use pre-step channel EC for return. Never use observations or later state."""
    if arm == "control":
        return source
    load = np.zeros_like(source.conc[port])
    if arm == "tag":
        load[first + 1:] = 1.
        return driver.Sources(conc={port: load}, boundary={}, names=source.names)
    load[:first + 1] = source.conc[port][:first + 1]
    if arm == "return":
        load[first + 1:] = prior
    else:
        require(arm == "fresh", "unknown source test")
    return driver.Sources(conc={**source.conc, port: load}, boundary=source.boundary, names=source.names)


def terminal(grid, water, channel, first, last):
    """Check terminal orientation and separate external fluxes before transport."""
    net = grid.net
    node = net.up[channel]
    require(grid.node_ids[node] == 151 and grid.node_ids[net.down[channel]] == 152, "orientation")
    require((net.up == node).sum() == 1 and (net.down == node).sum() == 0, "terminal network")
    require(not net.is_boundary[node] and node not in net.open_node, "other connections")
    cols = np.where(~grid.qext_pool & (grid.qext_at == node))[0]
    ports = {grid.qext_names[z]: z for z in cols}
    require(len(cols) == 3 and set(ports) == {SOURCE, "dicu_div_151", "dicu_seep_151"}, "port set")
    rows = slice(first + 1, last + 1)
    q = water.qext[rows]
    ext = q[:, ports[SOURCE]].astype(float)
    div = q[:, ports["dicu_div_151"]].astype(float)
    seep = q[:, ports["dicu_seep_151"]].astype(float)
    flow = water.flow[rows, channel, 0].astype(float)
    residual = float(abs(ext + div + seep - flow).max())
    require(np.allclose(ext, 3 * .3048**3, atol=1e-7, rtol=0.) and max(div.max(), seep.max()) <= 0,
            "source or diversion sign")
    require(residual < 1e-6 and np.isfinite(flow).all(), "local water")
    return dict(flow=flow, external=ext, diversion=div, seepage=seep), residual


def replay(folder, locked, key):
    m = read(checked(folder, key, "-warm.json"))
    cache = checked(folder, key, ".cache")
    entry = read(locked / "sealed.json")["runs"][key]
    original = locked / (key + ".npz")
    require(digest(cache) == entry["cache"] == m["cache"] and digest(original) == entry["sha256"], "prior")
    # Trusted, previously registered private inputs only.
    with cache.open("rb") as f:
        water, src, grid, first, last, restored, clock, given, held = pickle.load(f)[:9]
    require(water.dt == 300 and np.all(np.diff(clock) == 300) and last == len(clock) - 1, "time axis")
    require(first == m["issue"] and m["origin"] == clock[first] == entry["issue"] and
            m["end"] == clock[last] == entry["end"], "target bounds")
    with np.load(original) as f:
        old = {a: f[a] for a in ("sites", "times", *LOCATIONS[1:])}
    np.testing.assert_array_equal(clock[first + 3:last + 1:3], old["times"])
    sites = old["sites"]
    mapping = read(STATIONS)["mapping"]
    require([mapping[s]["name"] for s in sites] == m["names"] == [r[0] for r in given + held], "sites")
    net = grid.net
    channels = np.array([r[1] for r in given + held])
    distances = np.array([r[2] for r in given + held])
    projected = []
    for s, j in zip(sites, channels, strict=True):
        require(mapping[s]["channel"] == grid.channel_ids[j], "channel")
        item = mapping[s]["model"]
        x = item.get("projected_m")
        projected.append(None if x is None else net.length[j] * (x / item["length_m"]))
    cells = net.first[channels] + np.minimum((distances * net.n[channels] / net.length[channels]).astype(int),
                                             net.n[channels] - 1)
    t = sites.tolist().index("TPP")
    j = grid.channel_ids.index(185)
    node, cell = net.up[j], net.first[j]
    require(channels[t] == j and cell == cells[t], "terminal volume")
    half = float(.5 * net.length[j] / net.n[j])
    require(0 <= projected[t] <= half and 0 <= distances[t] <= half, "terminal brackets")
    series, residual = terminal(grid, water, j, first, last)
    meta = dict(cache=entry["cache"], issue=entry["issue"], end=entry["end"], arms={},
                water_error_m3s=residual, node_weight={"legacy": 1 - float(distances[t] / half),
                                                        "projected": 1 - float(projected[t] / half)})
    records = dict(**series, concentration=src.conc[SOURCE][first + 1:].astype(float),
                   times=old["times"], sites=sites, records=clock[first + 1:last + 1])
    pre = None
    for arm in ARMS:
        source = forcing(arm, src, SOURCE, pre, first)
        tag = arm == "tag"
        values = {a: np.full(old["channel"].shape, np.nan) for a in LOCATIONS[1:]}
        trace = np.empty((last - first, len(LOCATIONS)))
        bounds = [0., 0.]
        done = np.zeros(last - first, dtype=bool)

        def sample(r, b, *_):
            n = r - first - 1
            require(0 <= n < len(done) and not done[n], "clock")
            done[n] = True
            m = np.bincount(net.channel_of, b.c * b.v)
            v = np.bincount(net.channel_of, b.v)
            require(v[j] > 0 and b.v[cell] > 0, "dry terminal")
            if tag:
                for vec in (b.c, b.cn, b.cp, *b.cb):
                    vec = np.asarray(vec)
                    if vec.size:
                        require(np.isfinite(vec).all(), "non-finite tag")
                        bounds[0] = min(bounds[0], float(vec.min()))
                        bounds[1] = max(bounds[1], float(vec.max()))
            trace[n] = b.cn[node], b.c[cell], b.at(j, distances[t]), b.at(j, projected[t]), m[j] / v[j]
            if (n + 1) % 3:
                return
            k = n // 3
            require(np.all(v[channels] > 0) and np.all(b.v[cells] > 0), "unresolved sampling")
            values["channel"][k] = m[channels] / v[channels]
            values["cell"][k] = b.c[cells]
            values["legacy"][k] = [b.at(ch, x) for ch, x in zip(channels, distances, strict=True)]
            values["projected"][k] = [b.at(ch, x) if x is not None else np.nan
                                      for ch, x in zip(channels, projected, strict=True)]

        _, _, _, budget = driver.run(water, source, grid, first, last, [], every=last + 1,
                                      tally=sample, start=None if tag else deepcopy(restored),
                                      concentration_unit="fraction" if tag else "uS/cm")
        require(done.all() and np.isfinite(trace).all() and trace.min() >= -1e-6, "tracer samples")
        scale = max(1., abs(budget["mass_start"]) + abs(budget["in"]))
        err = float(abs(budget["unaccounted"]) / scale)
        require(err < 1e-7, "tracer inventory")
        info = dict(relative_residual=err, incoming=float(budget["in"]), exiting=float(budget["out"]),
                    initial=float(budget["mass_start"]), final=float(budget["mass_end"]))
        if tag:
            require(bounds[0] >= -1e-6 and bounds[1] <= 1 + 1e-6, f"unsupported fractions {bounds}")
            require(info["initial"] == 0 and np.isclose(info["incoming"], series["external"].sum() * 300,
                                                        rtol=1e-7, atol=1e-8), "tag denominator")
            info["bounds"] = bounds
        if arm == "control":
            pre = np.r_[restored.c[cell], trace[:-1, 1]]
        for offset, (name, x) in enumerate(values.items(), start=1):
            if arm == "control":
                np.testing.assert_array_equal(x, old[name])
            require(np.array_equal(np.isnan(x), np.isnan(old[name])) and np.isfinite(x[~np.isnan(x)]).all(),
                    "changed support")
            np.testing.assert_array_equal(trace[2::3, offset], x[:, t])
            records[arm + "_" + name] = x
        for z, k in enumerate(("legacy", "projected"), start=2):
            weight = meta["node_weight"][k]
            np.testing.assert_allclose(trace[:, z], weight * trace[:, 0] + (1 - weight) * trace[:, 1],
                                       rtol=1e-12, atol=1e-10)
        records[arm] = trace
        meta["arms"][arm] = info
    return records, meta


def solve(folder, locked, out):
    out.mkdir(exist_ok=False)
    require(read(locked / "sealed.json") == read(SAMPLING / "sealed.json"), "old lock")
    receipt = dict(runs={}, dependencies={p.name: digest(p) for p in
                   (Path(__file__), STATIONS, SAMPLING / "seal.py", locked / "sealed.json")})
    for key in CASES:
        records, metadata = replay(folder, locked, key)
        path = out / (key + ".npz")
        np.savez_compressed(path, **records)
        receipt["runs"][key] = dict(**metadata, sha256=digest(path))
        print(key, metadata["arms"]["tag"]["bounds"], flush=True)
    receipt["sealed"] = int(time.time())
    write(out / "terminal-lock.json", receipt)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("prior", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    solve(args.archive, args.prior, args.output)
