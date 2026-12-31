"""Single-input sensitivity checks, each with its own unaltered prior state."""
from __future__ import annotations

import argparse
from pathlib import Path
import pickle
import time
from unittest.mock import patch

import numpy as np

from timing import HERE, PHASE, sf, source
from incoming import levels
from tidefit import fit, level_score

ARMS = {"tracy": ("oct18", "oldr", "old_r@tracy_barrier"),
        "middle": ("nov19", "midr", "middle_r_barrier"),
        "tide": ("nov19", None, None)}


def targets(root, case):
    forcing = sf.read(HERE / "forcing-lock.json")
    sf.require(forcing["previous"] == sf.digest(PHASE / "levels-lock.json"), "support")
    entry = forcing["runs"][case]
    file = root / "clocks" / (case + ".npz")
    sf.require(sf.digest(file) == entry["sha256"], "changed forcing")
    with np.load(file) as z:
        data = dict(z)
    registry = sf.read(HERE / "tidal-sources.json")
    sf.require(registry["forcing"] == sf.digest(HERE / "forcing-lock.json"), "source link")
    observed, _, _ = levels.field(None, root / "inputs", registry, case, "MRZ", entry)
    return entry, data, observed


def restore_tide(run, data, obs, issue, at):
    node, values = run.stage[0]
    raw = np.asarray(values, float)
    sf.require(len(run.stage) == 1 and raw.shape == (run.steps,), "single prescribed boundary")
    np.testing.assert_allclose(raw[issue + 2::3] / sf.FOOT, data["MRZ_hydro"], rtol=0, atol=1e-5)
    np.testing.assert_array_equal(at[issue + 2::3], data["time"])
    errors = level_score(obs, data["MRZ_dss"])
    phase = fit(np.flatnonzero(np.isfinite(obs)), dict(observed=obs, dss=data["MRZ_dss"]), .1)
    sf.require(errors["qualified"] and phase["status"] == "ok" and
               (errors["rms_ft"] > .10 or abs(phase["estimates"]["dss"]["error_min"]) > 10), "diagnostic gate")
    # Keep the issued value. Between two valid readings, follow DSS linear
    # interpolation. Where a neighbor is absent, retain the source record.
    levels_ft = np.r_[raw[issue - 1] / sf.FOOT, obs]
    left, right = levels_ft[:-1], levels_ft[1:]
    interpolated = np.column_stack(((2 * left + right) / 3, (left + 2 * right) / 3, right)).ravel()
    eligible = np.flatnonzero(np.isfinite(interpolated))
    actual = raw.copy()
    actual[issue + eligible] = sf.FOOT * interpolated[eligible]
    run.stage[0] = (node, actual.tolist())
    changed = np.flatnonzero(actual != raw)
    sf.require(len(changed) and changed[0] >= issue, "clock")
    return dict(start=int(at[changed[0]]), steps=len(changed), usable=len(eligible),
                retained=len(interpolated) - len(eligible), actual=actual)


def restore_barrier(op, gate, effect, at, first):
    state = op.ts[gate + "_install"]
    idx = first + 1 + np.flatnonzero((at >= effect["start"]) & (at <= effect["last"]))
    sf.require(len(idx) == effect["steps"] and np.all(state[idx] == 1), "installed window differs")
    expected = state[first + 1:first + 1 + len(at)].copy()
    expected[idx - first - 1] = 0
    state[idx] = 0
    # The rule tests after solving its trigger step. The action first
    # appears in the next step's hydraulic parameters.
    expected = np.r_[state[first], expected[:-1]]
    return dict(trigger=effect["start"], start=effect["start"] + 300, last=effect["last"] + 300,
                steps=effect["steps"], expected=expected)


def budget_identity(old, new, stop):
    for key in ("flow", "volume", "pool_volume", "opening_flow", "qext", "basin_flow", "basin_volume"):
        lhs, rhs = getattr(old, key), getattr(new, key)
        if key.startswith("basin"):
            for a, b in zip(lhs, rhs, strict=True):
                np.testing.assert_array_equal(a[:stop], b[:stop])
        else:
            np.testing.assert_array_equal(lhs[:stop], rhs[:stop])

    def closure(w):
        q = w.flow[1:].astype(float)
        v = w.volume.astype(float)
        diff = np.diff(v, axis=0) - w.dt * (q[:, :, 0] - q[:, :, 1])
        high = float(np.max(np.abs(diff) / np.maximum(v[:-1], 1.)))
        sf.require(high < 1e-6 and v.min() >= 0, "channel volume continuity")
        return high

    return dict(through_step=int(stop - 1), control=closure(old), candidate=closure(new))


def replay(store, inputs, root, arm):
    sf.environment()
    case, gate, gate_name = ARMS[arm]
    meta, supplied, obs = targets(root, case)
    spec = sf.read(sf.checked(inputs, case, "-warm.json"))
    prior = sf.read(PHASE / "levels-lock.json")["runs"][case]
    sf.require(spec["water"] == prior["water"] and meta["issue"] == prior["issue"] == spec["origin"] and
               meta["end"] == prior["end"] == spec["end"], "control pairing")
    folder = (store / meta["package"]).resolve()
    tf, base = source(folder, meta["package"])
    start = spec["origin"] - spec["issue"] * 300
    first = (start - base.t0) // 300
    steps = (meta["end"] - start) // 300
    at = start + np.arange(1, steps + 1) * 300
    sf.require(base.t0 + first * 300 == start and at[-1] == meta["end"], "time basis")
    touch = {}
    observed_gate = []
    expand = sf.shadow.expand
    settings = sf.operate.Operated.gate_settings

    def change(net, run, op, region, date):
        result = expand(net, run, op, region, date)
        sf.require(not touch and run.t0 == start and run.dt == 300, "one intervention")
        if gate:
            touch.update(restore_barrier(op, gate, meta["effects"]["exploratory"][gate], at, first))
        else:
            touch.update(restore_tide(run, supplied, obs, spec["issue"], at))
        return result

    def watch(op, name):
        values = settings(op, name)
        if name.lower() == gate_name:
            observed_gate.append(values[0])
        return values

    print(arm, "begin", flush=True)
    # The wrap only changes the fields named above in this isolated process.
    with (patch.object(sf.shadow, "expand", change), patch.object(sf.operate.Operated, "gate_settings", watch)):
        points, grid, water = sf.recover(folder, tf, base, start, steps, first)
    if gate:
        np.testing.assert_array_equal(observed_gate, touch.pop("expected"))
    else:
        applied = touch.pop("actual")
        np.testing.assert_allclose(points.z[grid.channel_ids.index(441)][1:, -1], applied, rtol=0, atol=.00001)
    before = (touch["start"] - start) // 300
    sf.require(before > spec["issue"], "would change pre-issue data")
    # Load only the original digest-checked private control. Never unpickle external inputs.
    with sf.checked(inputs, case, ".cache").open("rb") as f:
        original = pickle.load(f)[0]
    sf.require(sf.exact_water(original) == spec["water"], "prior water identity")
    consistency = budget_identity(original, water, before)
    del original
    take = slice(spec["issue"] + 3, steps + 1, 3)
    data = dict(times=supplied["time"])
    for site, row in sf.stations().items():
        j = grid.channel_ids.index(row["channel"])
        data[site] = sf.blend(points.z[j][take].astype(float), row["fraction"]) / sf.FOOT
        if site == "SGA":
            data["flow"] = sf.interpolate(water.flow[take, j].astype(float), row["fraction"]) / sf.FOOT**3
            data["instant"] = sf.blend(points.q[j][take].astype(float), row["fraction"]) / sf.FOOT**3
    sf.require(all(v.shape == supplied["time"].shape and np.all(np.isfinite(v)) for v in data.values()), "trace")
    out = root / "replays" / arm
    out.mkdir(parents=True, exist_ok=False)
    file = out / "trial.npz"
    np.savez_compressed(file, **data)
    sf.write(out / "record.json", dict(software=sf.digest(Path(__file__)), arm=arm, case=case, change=touch,
                                       controls=sf.digest(PHASE / "levels-lock.json"), water=sf.exact_water(water),
                                       budget=consistency, trial=sf.digest(file), complete=int(time.time())))
    print(arm, touch, consistency, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("store", "inputs", "root"):
        p.add_argument(arg, type=Path)
    p.add_argument("arm", choices=ARMS)
    replay(**vars(p.parse_args()))
