"""Thermal attribution in the warmup only. No verification measurements here."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from memory import SITES, STEP, digest, oq, pass_water
from trace_heat import KEYS, classify, load

HERE = Path(__file__).resolve().parent
ORDER = "RSDA"
BASE = "neutral"
FULL = "all"
PROBES = ("initial", "river", "surface")
ARMS = (FULL, BASE, "R", "RS", "RSD", "A", "AD", "ADS", *PROBES)


def sources(cfg, g):
    labels = {"marine": "S", "drainage": "D", "other": "R"}
    return {s: labels[classify(cfg, s)] for s in g.qext_names}


def variant(arm, original, labels):
    """Prepare a fresh set of unshared atmospheric and boundary values."""
    assert arm in ARMS
    enabled = ORDER if arm in (FULL, *PROBES) else ("" if arm == BASE else arm)

    def change(*args):
        source, initial, sky = original(*args)

        def value(x, tag):
            if tag not in enabled:
                return np.full_like(x, initial)
            if tag == "R" and arm == "river":
                return x + 1.0
            return x

        source.conc = {k: value(v, labels[k]) for k, v in source.conc.items()}
        source.boundary = {k: value(v, "S") for k, v in source.boundary.items()}
        if "A" not in enabled:
            sky.flux = lambda i, t: np.zeros_like(t)
        elif arm == "surface":
            f = sky.flux
            sky.flux = lambda *a: f(*a) + 10.0
        return source, initial + float(arm == "initial"), sky

    return change


def run(day, work, root, out):
    assert day in KEYS
    case = load(day, work, root / "season" / "09-18")
    _, sha, cfg, data, g, _, _, clock = case
    end = int(np.searchsorted(clock, data["issue"]))
    assert clock[end] == data["issue"] and end % 3 == 0
    times = clock[: end + 1 : 3]
    assert np.all(np.diff(times) == STEP)
    labels = sources(cfg, g)
    cols = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    use = [cols[s] for s in SITES]
    ref = json.loads((HERE.parent / "delta_travel_heat_20261230/audit.json").read_bytes())["eligible"][day]
    assert sha == ref["water"] and ref["issue"] == data["issue"]
    meta = {
        "issue": data["issue"],
        "water": sha,
        "start": int(times[0]),
        "ports": {k: list(labels.values()).count(k) for k in "RSD"},
        "marine_nodes": len(g.net.boundary_nodes),
        "budgets": {},
    }
    outputs = {}
    for arm in ARMS:
        with patch.object(oq, "forcing", variant(arm, oq.forcing, labels)):
            temp, _, budget = pass_water(case, 1, end)
        assert budget["relative_error"] < 1e-7 and np.isfinite(temp).all()
        assert len(temp) == len(times)
        meta["budgets"][arm] = budget
        result = temp[:, use]
        if arm == FULL:
            assert budget == ref["budgets"]["warm"]
            with np.load(root / "temptransfer" / "warm" / (day + ".npz"), allow_pickle=False) as earlier:
                assert tuple(earlier["sites"]) == tuple(SITES)
                np.testing.assert_array_equal(times, earlier["times"])
                np.testing.assert_array_equal(result, earlier["past"])
            initial = float(result[0, 0])
            meta["initial"] = initial
        if arm == BASE:
            meta["neutral_drift"] = float(abs(temp - initial).max())
        np.testing.assert_allclose(temp[0], initial + float(arm == "initial"), rtol=0, atol=3e-6)
        outputs[arm] = result
        print(day, arm, flush=True)
    path = out / (day + ".npz")
    np.savez(path, times=times, sites=SITES, **outputs)
    meta["arrays"] = digest(path)
    (out / (day + ".json")).write_text(json.dumps(meta, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
