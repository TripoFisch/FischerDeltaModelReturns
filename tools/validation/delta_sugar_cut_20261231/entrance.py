"""Seal historical process estimates for the Sugar Cut gauge before retrieval."""
from __future__ import annotations

import argparse
from pathlib import Path
import pickle
import sys
import time

import numpy as np
from fdmr_plugins.dsm2 import qual_driver as driver

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_channel_sampling_20261231"
sys.path.insert(0, str(PRIOR))
from seal import CASES, checked, digest, read, require, write

CROSSING = HERE / "crossing.json"
FOOT = .3048


def interpolate(values, fraction):
    require(0 <= fraction <= 1 and values.ndim == 2 and values.shape[1] == 2, "flow geometry")
    return (1 - fraction) * values[:, 0] + fraction * values[:, 1]


def archive(folder, key):
    meta = read(checked(folder, key, "-warm.json"))
    cache = checked(folder, key, ".cache")
    old = read(PRIOR / "sealed.json")["runs"][key]
    require(digest(cache) == meta["cache"] == old["cache"], "changed cache")
    with cache.open("rb") as f:
        # Only trusted private inputs identified in the previous study.
        w, forcing, g, first, last, base, clock, given, held = pickle.load(f)[:9]
    require(first == meta["issue"] and meta["origin"] == old["issue"] == clock[first] and
            meta["end"] == old["end"] == clock[last], "different clock")
    require(w.dt == 300 and np.all(np.diff(clock) == 300) and
            (last - first) == 12 * (332 if key == "nov19" else 336), "duration")
    require(all(g.channel_ids[j] != 183 for _, j, _ in given + held), "earlier station on same reach")
    return w, forcing, g, first, last, base, clock, old


def predict(folder, key):
    entry = read(CROSSING)
    station = entry["axes"]["model"]
    require(station["channel"] == 183 and station["offset_m"] <= 100 < station["nearby"][1][1],
            "assigned station")
    require(entry["primary"]["mid"]["status"] == "accepted" and
            entry["fine"]["supplement"]["planes"]["mid"]["status"] == "accepted", "wet footprint")
    w, forcing, g, first, last, base, clock, old = archive(folder, key)
    j = g.channel_ids.index(station["channel"])
    n = g.net
    f = station["fraction"]
    cell = n.first[j] + int(n.n[j] * f)
    require(int(n.n[j] * f) == 1 and n.n[j] == 6 and
            abs(n.length[j] - station["length_m"]) <= .1, "cell position")
    require(g.node_ids[n.up[j]] == 149 and g.node_ids[n.down[j]] == 58, "sign")
    supply = {g.channel_ids[p] for p in np.flatnonzero(n.down == n.up[j])}
    require(supply == {194, 820} and sum(n.up == n.up[j]) == 1, "shared entrance")
    require(all(n.open_node != n.up[j]) and not n.is_boundary[n.up[j]], "unpictured junction")
    steps = slice(first + 1, last + 1)
    ends = np.asarray(w.flow[steps, j, :], float)
    supply = {k: w.flow[steps, g.channel_ids.index(k), 1].astype(float) for k in sorted(supply)}
    external = np.flatnonzero((g.qext_at == n.up[j]) & ~g.qext_pool)
    side = w.qext[steps][:, external].astype(float).sum(axis=1)
    junction = supply[194] + supply[820] + side - ends[:, 0]
    water = np.asarray(w.volume[first:last + 1, j], float)
    storage = np.diff(water) / w.dt
    residual = storage - (ends[:, 0] - ends[:, 1])
    flux = interpolate(ends, f)
    require(np.isfinite(flux).all() and water.min() > 0, "dry")
    # The archived transport driver partitions each channel volume evenly.
    # Preserve the two measured boundary terms for the timing/position tests.
    t = clock[first + 3:last + 1:3]
    signals = dict(time=t, flow=flux[2::3], up=ends[2::3, 0], down=ends[2::3, 1],
                   quarter=flux.reshape(-1, 3).mean(axis=1), other=side[2::3],
                   slough=supply[194][2::3], cut=supply[820][2::3], storage=storage[2::3])
    data = np.full((len(t), 4), np.nan)

    def observe(r, block, *_):
        if (r - first) % 3:
            return
        slot = (r - first) // 3 - 1
        require(0 <= slot < len(t) and t[slot] == clock[r] and np.isnan(data[slot]).all(), "target")
        region = slice(n.first[j], n.last[j] + 1)
        v = block.v[region]
        require(len(v) == 6 and np.isclose(v.sum(), w.volume[r, j], rtol=1e-6) and v.min() > 0, "volume")
        data[slot] = (np.average(block.c[region], weights=v), block.c[cell], block.c[cell - 1],
                      block.v[cell] / n.dx[cell])

    _, _, _, check = driver.run(w, forcing, g, first, last, [], every=last + 1, start=base, tally=observe)
    relative = abs(check["unaccounted"]) / max(abs(check["mass_start"]) + abs(check["in"]), 1.)
    require(np.isfinite(data).all() and data.min() >= 0 and abs(relative) < 1e-7, "transport")
    require(abs(relative - old["relative_inventory_residual"]) <= 1e-12, "changed transport")
    signals.update(ec=data[:, 0], cell=data[:, 1], neighbor=data[:, 2], area=data[:, 3],
                   velocity=signals["flow"] / data[:, 3])
    for name, values in signals.items():
        require(values.shape == t.shape and np.isfinite(values).all(), name)
    for term, diff in (("junction", junction), ("reach", residual)):
        require(np.isfinite(diff).all() and abs(diff).max() < .001, "water balance " + term)
    info = dict(cache=old["cache"], issue=old["issue"], end=old["end"], targets=len(t),
                cell_dx_m=float(n.dx[cell]), location_m=float(f * n.length[j]),
                area_mean_m2=float(data[:, 3].mean()), relative_inventory_residual=float(relative),
                max_junction_error_m3s=float(abs(junction).max()), max_storage_error_m3s=float(abs(residual).max()),
                external_names=[g.qext_names[k] for k in external])
    return signals, info


def seal(folder, out):
    out.mkdir(exist_ok=False)
    rows = {}
    for key in CASES:
        values, info = predict(folder, key)
        path = out / (key + ".npz")
        np.savez_compressed(path, **values)
        rows[key] = dict(sha256=digest(path), **info)
        print(key, info["targets"], flush=True)
    paths = [CROSSING, HERE / "crossing.py", Path(__file__), PRIOR / "sealed.json", PRIOR / "seal.py"]
    write(out / "entrance-lock.json", dict(runs=rows, sealed=int(time.time()),
                                           inputs={p.name: digest(p) for p in paths}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("out", type=Path)
    seal(**vars(p.parse_args()))
