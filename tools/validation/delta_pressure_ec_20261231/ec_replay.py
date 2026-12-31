"""Repeat the exact two hydraulic arms and freeze concentrations before scoring."""
from __future__ import annotations

import argparse
from pathlib import Path
import pickle
import sys
import time
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parent
WIDE = HERE.parent/"delta_pressure_network_20261231"
sys.path.insert(0, str(WIDE))
import transmit
from additional import sf


def context(inputs, case, original):
    # Only the historical files named in the earlier digest ledger can enter.
    file = sf.checked(inputs, case, ".cache")
    sf.require(sf.digest(file) == original["cache"], "cache")
    with file.open("rb") as f:
        prior, src, g, first, last, tr, clock, given, held = pickle.load(f)[:9]
    sf.require(sf.exact_water(prior) == original["water"] and
               sf.forecast_origin.state_digest(tr) == original["state"], "initial states")
    sf.require(original["names"] == [k for k, _, _ in given+held] and len(held) == 8, "station list")
    sf.require(first == original["issue"] and clock[first] == original["origin"] and
               clock[last] == original["end"] and np.all(np.diff(clock) == 300), "transport clock")
    return src, g, first, last, tr, clock, given, held


def trial(inputs, case, original, grid, water):
    src, g, first, last, tr, clock, given, held = context(inputs, case, original)
    sf.require(g.channel_ids == grid.channel_ids and g.node_ids == grid.node_ids and
               g.qext_names == grid.qext_names and water.dt == 300 and water.t0 == clock[0], "grid")
    # Each call takes a new copy of the original transport. The driver
    # advances that state in place. No data are assimilated after issue.
    r, y, final, check = sf.qd.run(water, src, g, first, last, given+held, every=3, start=tr)
    np.testing.assert_array_equal(r, np.arange(first+3, last+1, 3))
    sf.require(y.shape == (len(r), len(given)+len(held)) and np.isfinite(y).all(), "concentrations")
    budget = sf.forecast_origin.budget(check, t0=water.t0, dt=300, first=first, last=last)
    sf.require(abs(budget["unaccounted_over_mass"]) < 1e-5 and
               abs(budget["unaccounted_over_throughput"]) < 1e-5, "transport closure")
    proof = dict(initial=original["state"], final=sf.forecast_origin.state_digest(final), budget=budget,
                 minimum=float(np.min(y)), maximum=float(np.max(y)))
    return clock[r], y, [x[0] for x in held], proof


def paired(store, inputs, forecasts, network, folder, case):
    # Verify both water histories before any modified concentration is kept.
    original = sf.read(sf.checked(inputs, case, "-warm.json"))
    previous = sf.read(WIDE/"network.json")
    target = sf.read(network/"aligned"/case/"receipt.json")
    sf.require(target == previous["runs"][case] and target["code"] == sf.digest(WIDE/"transmit.py"), "prior water")
    meta = dict(case=case, source=sf.digest(WIDE/"network.json"), cache=original["cache"],
                script=sf.digest(Path(__file__)), stations=original["names"], runs={})
    calls = iter(("control", "direct"))
    values = {}
    known = sf.recover

    def paired_trace(*args):
        arm = next(calls)
        points, grid, water = known(*args)
        expected = target["runs"][arm]["hydraulic"]
        sf.require(sf.exact_water(water) == expected, "different water")
        t, ec, held, summary = trial(inputs, case, original, grid, water)
        sf.require(sf.exact_water(water) == expected, "transport changed water")
        if "time" not in values:
            values["time"] = t
            meta["held"] = held
        np.testing.assert_array_equal(t, values["time"])
        sf.require(meta["held"] == held, "changed exclusion")
        values[arm] = ec
        meta["runs"][arm] = summary
        return points, grid, water

    with patch.object(sf, "recover", paired_trace):
        transmit.bound(store, inputs, forecasts, folder/"recheck", case)
    a, b = (meta["runs"][k]["budget"] for k in ("control", "direct"))
    sf.require(a["mass_start"] == b["mass_start"], "initial inventory")
    destination = folder/case
    destination.mkdir(exist_ok=False)
    file = destination/"concentrations.npz"
    np.savez_compressed(file, **values)
    sf.write(destination/"source.json", dict(meta, estimates=sf.digest(file), saved=int(time.time())))
    print(case, "transport locked", sf.digest(file), flush=True)


def seal(folder):
    locked = {}
    for case in sf.CASES:
        rec = sf.read(folder/case/"source.json")
        sf.require(rec["script"] == sf.digest(Path(__file__)) and
                   rec["estimates"] == sf.digest(folder/case/"concentrations.npz"), "different experiment")
        locked[case] = rec
    sf.write(folder/"ec-lock.json", dict(cases=locked, sealed=int(time.time())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=(*sf.CASES, "seal"))
    for name in ("store", "inputs", "forecasts", "network", "folder"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    if args.case == "seal":
        seal(args.folder)
    else:
        paired(**vars(args))
