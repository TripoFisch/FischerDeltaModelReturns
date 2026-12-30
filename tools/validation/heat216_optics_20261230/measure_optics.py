"""Check restored controls, align predictions to the previously accepted sensor clocks."""

import importlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import paired
from origin import KEYS, load

PAPER = Path(__file__).resolve().parent
BRANCH = PAPER.parent / "delta_heat_branches_20261230"


def assess(study):
    root = Path(os.environ["X"])
    scratch = Path(os.environ["U"])
    db = Path(os.environ["REF"])
    group = scratch / study
    target = group / "point"
    target.mkdir(exist_ok=True)
    labels = importlib.import_module(study).MODES
    trials = (*labels, *(z + "_solver" for z in labels))
    for day in KEYS:
        _path, a, n, arms, rec = paired.study(day, root, group, labels)
        rec["restored"] = load(
            scratch / "control" / "unchanged" / (day + "-forcing.json")
        )
        assert rec["restored"]["peak_response_C"] == 0.0
        assert n * 900 == rec["supported_h"] * 3600
        handoff = np.minimum((a["times"] - rec["issue"]) / 90000.0, 1.0)
        for name, delta in arms.items():
            assert np.isfinite(delta).all()
            a[name + "_solver"] = a["base"] + delta
            a[name] = a["pair"] + delta * handoff[:, None]
        np.savez(target / (day + ".npz"), **a)
        (target / (day + ".json")).write_text(json.dumps(rec, allow_nan=False) + "\n")
    paired.evaluate(
        target,
        db,
        group,
        "levels",
        load(BRANCH / "levels.json"),
        paired.CONTROL,
        trials,
        ("average", "coherence", "residual", "pair"),
    )
    paired.events.run(
        root,
        db,
        group,
        study="levels",
        name="changes",
        folder="point",
        modes=("fallback", "base", "hold", "residual", "pair", *trials),
    )
    for f in ("levels", "changes"):
        raw = load(group / (f + ".json"))
        (scratch / (study + "-" + f + ".json")).write_text(
            json.dumps(raw, allow_nan=False, separators=(",", ":")) + "\n"
        )


if __name__ == "__main__":
    assess(sys.argv[1])
