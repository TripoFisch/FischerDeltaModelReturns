"""Repeat on the released transport with no research patches to the solver."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins import transport
from gradient import HOL
from transport_trials import load, qd, receipt, setup, stations, water_check

import pool_start
import western
from audit import series
from ledger import HERE


def run(case, arm):
    path = Path(transport.__file__)
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "4abd878fb7a6e1b789871e5d3f2b070411465e15eb21e019152e184ee2f75cff"
    )
    st = load(case)
    water, src, g, issue, last, tr, clock, given, held, *_ = st
    proof = HERE / (case + "-inputs.json")
    hashes = json.loads(proof.read_bytes()) if proof.exists() else receipt(case)
    water_check(water, hashes)
    setup(case, "river", st, False)
    prior = tr.c.copy()
    report = western.apply(st)
    assert report == series(case, "west")[0]["western"]
    obs = stations("river", case, g, given, held) + [
        next(x for x in given if x[0] == HOL)
    ]
    obs.extend(o for o in given if o[1:] not in [s[1:] for s in obs])
    base = tr.mass()
    dt = {"native": 0, "prior": 90000, "short": 45000}[arm]
    added = 0.0
    if dt:
        added = pool_start.apply(g, water, tr, issue, "franks_tract", tr.c - prior, dt)
    assert abs(tr.mass() - base - added) < 1e-9 * base
    assert not hasattr(tr, "partition")
    minimum = float("inf")

    def check(i, tr, *_):
        nonlocal minimum
        assert np.isfinite(tr.c).all() and np.isfinite(tr.cp).all()
        minimum = min(minimum, float(tr.c.min()), float(tr.cp.min()))

    rr, y, _, budget = qd.run(
        water, src, g, issue, last, obs, every=3, start=tr, tally=check
    )
    water_check(water, hashes)
    residual = abs(budget["unaccounted"]) / budget["mass_start"]
    assert residual < 1e-6 and minimum >= 0 and np.isfinite(y).all()
    old = series(case, "history" if arm == "prior" else "west")[1]
    np.testing.assert_array_equal(clock[rr], old["t"])
    diff = float(np.max(np.abs(y - old["y"])))
    if arm != "short":
        assert diff < 1e-5
    dest = HERE / (case + "-" + arm + ".npz")
    np.savez_compressed(dest, y=y, t=clock[rr])
    meta = {
        "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
        "budget": residual,
        "minimum": minimum,
        "seconds": dt,
        "increment": added,
        "max_difference": diff,
    }
    dest.with_suffix(".json").write_text(
        json.dumps(meta, indent=2, allow_nan=False) + "\n"
    )
    print(case, arm, residual, diff)


if __name__ == "__main__":
    for mode in sys.argv[2:]:
        run(sys.argv[1], mode)
