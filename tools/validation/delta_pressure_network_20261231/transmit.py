"""Run the two Martinez forcings from one digest-verified hydraulic state."""
from __future__ import annotations

import argparse
from pathlib import Path
import pickle
import json
import time
from unittest.mock import patch

import numpy as np

from additional import PREVIOUS, sf, sites
from grade import predictions
from rerun import budget_identity
from timing import source


def bound(store, inputs, weather, out, key):
    sf.environment()
    lock = sf.read(PREVIOUS / "weather-lock.json")
    name = key+"-9415102-ecmwf_ifs"
    forcing = predictions(weather/"lock", lock, name)
    entry = lock["issues"][name]
    spec = sf.read(sf.checked(inputs, key, "-warm.json"))
    prior = sf.read(sf.SUGAR / "hydro-lock.json")["runs"][key]
    sf.require(spec["origin"] == entry["issue"] == prior["issue"] and
               spec["end"] == entry["end"] == prior["end"], "start mismatch")
    folder = (store / prior["source"]).resolve()
    tf, base = source(folder, prior["source"])
    start = spec["origin"] - spec["issue"]*300
    steps = (spec["end"] - start)//300
    first = (start-base.t0)//300
    sf.require(start == base.t0+first*300 and start+steps*300 == spec["end"], "time")
    # Only the trusted, SHA-checked original control may be deserialized.
    with sf.checked(inputs, key, ".cache").open("rb") as f:
        water0 = pickle.load(f)[0]
    sf.require(sf.exact_water(water0) == spec["water"], "changed original water")
    after = spec["issue"]+1
    take = slice(after+2, steps+1, 3)
    data = dict(time=np.arange(entry["issue"]+900, entry["end"]+1, 900))
    receipt = dict(case=key, source=sf.digest(PREVIOUS/"weather-lock.json"), original=spec["cache"],
                   code=sf.digest(Path(__file__)), forcing=entry["sha256"], runs={})
    control = None
    expand = sf.shadow.expand
    for arm in ("control", "direct"):
        level = forcing[arm]
        applied = []

        def impose(net, run, op, region, date):
            result = expand(net, run, op, region, date)
            node, previous = run.stage[0]
            sf.require(len(run.stage) == 1 and not applied and len(previous) == len(level)*3+after-1, "one tide")
            actual = np.asarray(previous, float).copy()
            prior_level = actual[after-2]
            raw = np.r_[prior_level, level]
            # Preserve the exact epoch-second interpolation arithmetic of the prior replay.
            clock = spec['origin'] + np.arange(len(level)*3+1)*300
            actual[after-1:] = np.interp(clock[1:], clock[::3], raw)
            np.testing.assert_array_equal(actual[after+1::3], level)
            run.stage[0] = (node, actual.tolist())
            applied.append(actual)
            return result

        print(key, arm, "begin", flush=True)
        with patch.object(sf.shadow, "expand", impose):
            points, grid, water = sf.recover(folder, tf, base, start, steps, first)
        np.testing.assert_allclose(points.z[grid.channel_ids.index(441)][1:, -1], applied[0], atol=.00001, rtol=0)
        integrity = budget_identity(water0, water, after)
        proof = receipt["runs"][arm] = dict(budget=integrity, hydraulic=sf.exact_water(water))
        for code, row in sites().items():
            j = grid.channel_ids.index(row["channel"])
            sf.require((grid.node_ids[grid.net.up[j]], grid.node_ids[grid.net.down[j]]) == (row["up"], row["down"]),
                       "orientation "+code)
            data[code+"_"+arm] = sf.blend(points.z[j][take].astype(float), row["fraction"]) / sf.FOOT
            if code == "SGA":
                data["flow_"+arm] = sf.interpolate(water.flow[take, j].astype(float), row["fraction"]) / sf.FOOT**3
        if arm == "control":
            control = (water.volume[after:].copy(), water.flow[after:].copy(), grid.channel_ids)
        else:
            v, q, channels = control
            sf.require(channels == grid.channel_ids, "channel order")
            data.update(compare_sections(v, q, water.volume[after:], water.flow[after:], channels))
        if key == "nov19":
            original = (spec["water"] if arm == "control" else
                        sf.read(PREVIOUS/"propagation.json")["arms"]["direct"]["inherited"]["water"])
            # DSS stores six decimal digits. Reapplying an unrounded control
            # is a numerical sensitivity. The prior trial must match exactly.
            proof["original_match"] = proof["hydraulic"] == original
            if arm == "direct":
                sf.require(proof["original_match"], "November pressure identity")
        del points, grid, water
    sf.require(all(np.isfinite(a).all() for k, a in data.items() if k != "channels"), "output")
    destination = out/key
    destination.mkdir(parents=True, exist_ok=False)
    save = destination/"pair.npz"
    np.savez_compressed(save, **data)
    sf.write(destination/"receipt.json", dict(receipt, saved=int(time.time()), paired=sf.digest(save)))
    print(key, "paired", data["flow_control"].shape, flush=True)


def compare_sections(v1, q1, v2, q2, channels):
    # A tiny sign change at slack water has little transport consequence.
    # Publish the unfiltered count as well as the stricter count.
    dv, dq = v2.astype(float)-v1, q2.astype(float)-q1
    changed = np.signbit(q1) != np.signbit(q2)
    over = (np.abs(q1) >= 1.) & (np.abs(q2) >= 1.)
    return dict(channels=np.array([json.dumps(c) for c in channels]), count=np.array([v1.shape[0]]),
                volume_mean_m3=np.mean(abs(dv), axis=0), volume_peak_m3=np.max(abs(dv), axis=0),
                discharge_mean_m3s=np.mean(abs(dq), axis=(0, 2)),
                discharge_peak_m3s=np.max(abs(dq), axis=(0, 2)),
                signs=np.sum(changed, axis=(0, 2)), signs_over_one=np.sum(changed & over, axis=(0, 2)),
                eligible=np.sum(over, axis=(0, 2)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("store", "inputs", "weather", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("key", choices=sf.CASES)
    bound(**vars(p.parse_args()))
