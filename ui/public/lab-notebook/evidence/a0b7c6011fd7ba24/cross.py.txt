"""Reapply the same early water intervention with verified pre-issue weather."""

import copy
import json
import multiprocessing as mp
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import restart
from forcing import inputs
from memory import oq
from sky import prepare

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parent / "delta_heat_influence_20261230" / "results.json"
ARMS = ("base", "C", "C0", "C1", "C2")


def run(job):
    day, modes, work, root, _db, out = job
    case, packet, prior, _clock = prepare(day, work, root)
    pin = prior["ledger"]["L"]["digest"]
    ref = copy.deepcopy(case[0])
    # Only the expected control digest changes. The source files were checked by prepare.
    if day == "09-18":
        ref["runs"]["control"]["sha256"] = pin
    else:
        ref["heat_sha256"] = pin
    wrapped = (ref, *case[1:])
    original = restart.pass_water
    old = json.loads(CONTROL.read_bytes())["forecast"]["issues"][day]["meta"]["runs"]

    def advance(active, start, end, state=None):
        if start == 1:
            return original(active, start, end)
        # Build outside the patch so original forcing constructs fresh independent inputs.
        next_inputs = inputs(case, packet, "C")
        with patch.object(oq, "forcing", return_value=next_inputs):
            return original(active, start, end, state)

    with patch.object(restart, "load", return_value=wrapped), patch.object(restart, "pass_water", advance):
        restart.compute(job)
    for mode in modes:
        path = out / (day + "-" + mode + ".json")
        record = json.loads(path.read_bytes())
        for k in old[mode]:
            if k not in ("control", "array", "budget"):
                assert record[k] == old[mode][k]
        assert record["budget"]["relative_error"] < 1.0e-7
        source = root / "heatinfluence" / (day + "-" + mode + ".npz")
        assert restart.digest(source) == old[mode]["array"]
        with np.load(source) as earlier, np.load(path.with_suffix(".npz")) as now:
            for k in ("warm", "sites", "times"):
                np.testing.assert_array_equal(now[k], earlier[k])
    return day


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    jobs = [(day, (mode,), *args) for mode in ARMS for day in restart.KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(run, jobs, chunksize=1))
