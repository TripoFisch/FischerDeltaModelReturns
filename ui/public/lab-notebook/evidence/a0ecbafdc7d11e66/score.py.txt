"""Pair every target only to its own withheld run. Compare unchanged clocks."""

import json
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pairing
from judge import checks
from measure import connect, metrics, observations, readings
from memory import SITES, digest
from network import FOLDS
from restart import ARMS, KEYS
from validate import OLD, decisions, load, verify


def assemble(folder, day, control, db, withheld):
    record = control["issues"][day]["meta"]
    meta = {"issue": record["issue"], "full_h": record["full_h"], "water": record["water"], "runs": {}}
    warm = {}
    output = {}
    for mode in ARMS if withheld else ARMS[:4]:
        key = day + "-" + mode
        row = load(folder / (key + ".json"))
        meta["runs"][mode] = row
        p = folder / (key + ".npz")
        assert digest(p) == row["array"]
        with np.load(p, allow_pickle=False) as f:
            assert tuple(f["sites"]) == tuple(SITES)
            if mode == "base":
                times = f["times"]
            np.testing.assert_array_equal(times, f["times"])
            if not mode[-1].isdigit():
                output[mode] = f["future"]
                warm[mode] = f["warm"]
            else:
                j = int(mode[-1])
                skip = FOLDS[j]
                if j == 0:
                    warm["W"] = np.full_like(warm["base"], np.nan)
                    output["W"] = np.full_like(output["base"], np.nan)
                assert list(skip) == row["omit"]
                for s in skip:
                    i = SITES.index(s)
                    assert s not in row["donors"]
                    output["W"][:, i] = f["future"][:, i]
                    warm["W"][:, i] = f["warm"][:, i]
    assert all(np.isfinite(a).all() for a in [*output.values(), *warm.values()])
    np.savez(folder / (day + ".npz"), times=times, sites=SITES, **output)
    (folder / (day + ".json")).write_text(json.dumps(meta, allow_nan=False) + "\n")
    early = {}
    t = meta["issue"] + np.arange(-99, 1) * 900
    saved = load(OLD / "initialization.json")["records"][day]
    for j, site in enumerate(SITES):
        if site not in saved["scores"]:
            continue
        where, y = observations(t, readings(db, site, t[0], t[-1]))
        result = metrics(warm, j, slice(None), where, y)
        early[site] = {
            m: {"n": result["n"], "rmse": v, "bias": result["bias"][m]} for m, v in result["rmse"].items()
        }
    return early


def main(folder, archive, withheld):
    control = load(OLD / "river.json")
    with closing(connect(archive)) as db:
        early = {k: assemble(folder, k, control, db, withheld) for k in KEYS}
    modes = ("base", "U", "Q", "C", "W") if withheld else ("base", "U", "Q", "C")
    with patch.object(pairing, "WINDOWS", KEYS), patch.object(pairing, "MODES", modes):
        report = pairing.summary(folder, archive)
    report["checks"] = {k: checks(report, k, "base") for k in modes[1:]}
    result = {"warm": early, "forecast": report}
    result["summary"] = decisions(result)
    verify(result)
    name = "results.json" if withheld else "available.json"
    (folder / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), "--available" not in sys.argv)
