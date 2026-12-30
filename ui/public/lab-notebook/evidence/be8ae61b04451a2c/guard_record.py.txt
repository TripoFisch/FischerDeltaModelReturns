"""Verify the original stop and compare every completed station series with the repeat."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import plume


def observe(water, inputs, scratch):
    scratch.mkdir()
    try:
        with patch.dict(plume.work.CASES, plume.SETTINGS):
            plume.work.execute(
                water, inputs, scratch, "11-02", ("frictionBed",), plume.Drift
            )
    except ValueError as exc:
        t = exc.__traceback__
        while t.tb_next:
            t = t.tb_next
        if (
            t.tb_frame.f_code is not plume.propagate.__code__
            or str(exc) != "Energy imbalance"
        ):
            raise
        frame = t.tb_frame.f_locals
        energy = frame["energy"]
        lost = frame["total"]
        count = int(np.count_nonzero((energy < 0) | (lost < 0)))
        if not 0 > energy.min() > -np.finfo(energy.dtype).tiny or not count:
            raise ValueError("Different failure type") from exc
        return {
            "mode": "frictionBed",
            "start": "11-02",
            "substeps": frame["n"],
            "step": frame["k"] + 1,
            "relative_error": float(frame["error"]),
            "negative_cells": count,
            "min_energy_J": float(energy.min()),
            "min_loss_J": float(lost.min()),
        }
    raise ValueError("Expected old routine to halt")


def compare(old, new):
    seen = {}
    missing = []
    for d in ("10-18", "11-02", "11-19"):
        for m in plume.MODES:
            stem = f"{d}-{m}"
            prev = old / (stem + ".npz")
            fresh = new / prev.name
            if not fresh.is_file():
                raise ValueError("Repeat incomplete")
            if not prev.is_file():
                missing.append(stem)
                continue
            with np.load(prev) as a, np.load(fresh) as b:
                for k in ("times", "sites"):
                    np.testing.assert_array_equal(a[k], b[k])
                delta = np.abs(a["ssc"].astype(float) - b["ssc"].astype(float))
                seen[stem] = {
                    "maximum_delta_mg_L": float(np.max(delta)),
                    "nonidentical": int(np.count_nonzero(delta)),
                }
    if missing != ["11-02-" + m for m in plume.MODES[6:]]:
        raise ValueError("Unexpected original support")
    return {"changes": seen, "incomplete": missing}


if __name__ == "__main__":
    water, inputs, scratch, original, new, target = map(Path, sys.argv[1:])
    result = compare(original, new)
    result["guard"] = observe(water, inputs, scratch)
    with target.open("x") as f:
        f.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(
        result["guard"],
        len(result["changes"]),
        max(x["maximum_delta_mg_L"] for x in result["changes"].values()),
    )
