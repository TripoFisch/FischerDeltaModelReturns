"""Propagate a field perturbation through both the control and point layer."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
from change_skill import inputs, CASES, HERE, read, save, get
from coupled_report import apply, weights, LAWS
import stress_check as check


def prep():
    origin = read(HERE / "robust-high-low-index.json")
    directory = Path(os.environ["RESEARCH"]) / "hypothesis"
    counts = {"cached": 0, "run": 0}
    for c in CASES:
        t, *_ = inputs(c)
        for tag, row in origin[c].items():
            ref = row["prior"]
            if "reused" in ref:
                assert ref["reused"] == "prior"
                counts["cached"] += 1
            else:
                p = directory / c / "sensitivity" / (ref["sha"] + ".npz")
                assert hashlib.sha256(p.read_bytes()).hexdigest() == ref["digest"]
                with np.load(p) as z:
                    np.testing.assert_array_equal(t, z["t"])
                    assert z["y"].shape == (len(t), 43)
                counts["run"] += 1
            trial = directory / c / "sensitivity" / ("common-" + tag + ".json")
            trial.write_text(json.dumps(dict(row, trial=ref, candidate="prior")))
    print(counts)
    scope = read(HERE / "stress-scope.json")
    save("common-stress-scope.json", dict(scope, name="prior"))
    check.PREFIX = "common-"


if __name__ == "__main__":
    prep()
    table = weights()
    for law in LAWS:
        modify = apply(table, law)
        for c in CASES:
            with get(c, "prior") as old, get(c, law + "outside") as original:
                updated = modify(
                    c, dict(channel=None, direction=None), old["t"], old["y"]
                )
                np.testing.assert_array_equal(updated, original["y"])
        check.assess(["high", "low"], transform=modify, label=law + "-")
