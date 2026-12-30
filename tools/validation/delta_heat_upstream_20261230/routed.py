"""Reuse measured pulse responses, then check against a fresh full replay."""

import json
import sys
from pathlib import Path

import events
import numpy as np
from mixture import KEYS, PULSE, digest, load
from projection import evaluate
from report import CONTROL, SITES, check, kernel

CHANGES = (
    "branch",
    "slow",
    "fast",
    "join",
    "anchor",
    "path",
    "atmos",
    "omit_river",
    "omit_feather",
    "omit_american",
)
MIXES = ("mixed", "mixed_fast", "share", "fade", "fixed_fade")
VARIANTS = (*CHANGES, *MIXES, "direct", "solver", "mix_direct", "mix_solver")


def fields(d, root, out, prior):
    pulse = load(PULSE / "pulses.json")[d]
    meta = pulse["meta"]
    source = load(out / "supply.json")["starts"][d]
    assert meta["issue"] == source["issue"] and meta["water"] == source["water"]
    assert meta["cycle"] == source["cycle"] and meta["driver_sha256"] == source["weather"]
    old = root / "heatevents" / "combined" / (d + ".npz")
    with np.load(old) as f:
        existing = {k: f[k] for k in (*CONTROL, "sites", "times")}
    t = existing["times"]
    base = existing["base"]
    n = int(meta["supported_h"] * 4)
    assert t[0] == meta["issue"] + 900 and t[n - 1] == meta["issue"] + n * 900
    control = root / "heatrenewal" / (d + "-C.npz")
    assert pulse["hashes"]["base"] == digest(control)
    np.testing.assert_array_equal(base, check(control, t))
    actual = out / control.name
    with np.load(control) as a, np.load(actual) as b:
        np.testing.assert_array_equal(a["warm"], b["warm"])
    solver = check(actual, t)
    budget = load(actual.with_suffix(".json"))
    assert digest(actual) == budget["array"] and budget["water"] == meta["water"]
    rec = {k: meta[k] for k in ("issue", "water", "supported_h", "full_h")}
    rec.update(solver=budget["array"], budget=budget["budget"], discrepancy={})
    shots = {}
    for k in ("warm", "cold"):
        path = prior / k / control.name
        assert digest(path) == pulse["hashes"][k]
        shots[k] = check(path, t)
    signal = (shots["warm"] - shots["cold"]) * 0.5
    effects = {k: kernel(signal, source["delta"][k]) for k in CHANGES}
    revised = load(out / "mix.json")[d]
    effects.update({k: kernel(signal, revised["delta"][k]) for k in MIXES})
    mixed = out / "second" / control.name
    second = load(mixed.with_suffix(".json"))
    assert digest(mixed) == second["array"] and second["water"] == meta["water"]
    with np.load(control) as a, np.load(mixed) as b:
        np.testing.assert_array_equal(a["warm"], b["warm"])
    solver_mix = check(mixed, t)
    rec.update(mix_solver=second["array"], mix_budget=second["budget"], mix_discrepancy={})
    effects["direct"] = solver - base
    effects["mix_direct"] = solver_mix - base
    for j, site in enumerate(SITES):
        error = effects["direct"][:n, j] - effects["branch"][:n, j]
        rms = float(np.mean(error**2) ** 0.5)
        rec["discrepancy"][site] = {
            "rms": rms,
            "eligible": pulse["response"][site]["eligible"] and rms < 0.05,
        }
        diff = effects["mix_direct"][:n, j] - effects["mixed"][:n, j]
        rms = float(np.mean(diff**2) ** 0.5)
        rec["mix_discrepancy"][site] = {
            "rms": rms,
            "eligible": pulse["response"][site]["eligible"] and rms < 0.05,
        }
    ramp = np.minimum((t - meta["issue"]) / 90000, 1.0)
    for k, x in effects.items():
        existing[k] = existing["pair"] + ramp[:, None] * x
    existing["solver"] = solver
    existing["mix_solver"] = solver_mix
    folder = out / "point"
    np.savez(folder / old.name, **existing)
    (folder / (d + ".json")).write_text(json.dumps(rec, allow_nan=False) + "\n")


def route(root, db, out):
    (out / "point").mkdir(exist_ok=True)
    for day in KEYS:
        fields(day, root, out, root / "heatpulses")
    previous = load(PULSE / "forecast.json")
    evaluate(
        out / "point",
        db,
        out,
        "levels",
        previous,
        CONTROL,
        VARIANTS,
        ("average", "coherence", "residual", "pair"),
    )
    events.run(
        root,
        db,
        out,
        study="levels",
        name="changes",
        folder="point",
        modes=("fallback", "base", "hold", "residual", "pair", *VARIANTS),
    )


if __name__ == "__main__":
    route(*map(Path, sys.argv[1:]))
