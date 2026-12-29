"""Freeze the alternate tide and pressure periods before comparing new solver outputs."""

import gc
import json
import sys
from pathlib import Path

import numpy as np

from pressure_audit import compare
from wave_fields import domain, lock, read, reference, save

STRIDES = {"original": 1, "sleeve": 4, "full": 16}


def transfer(name):
    rules = lock("reserve")
    key = "reserve-" + name
    identity = lock(key)
    selection = read("development")["transfer"]
    assert name in STRIDES and selection in ("degree0", "degree1", "degree2")
    inputs = "forcing-" + name
    rows = np.arange(97, 603, STRIDES[name])
    if not Path(inputs + ".json").is_file():
        meta = reference(name, rows, True)
        save(inputs, {"identity": identity, "reference": meta})
    else:
        record = json.loads(Path(inputs + ".json").read_bytes())
        assert record["identity"] == identity
        meta = record["reference"]
    gc.collect()
    z, _ = domain(name)
    # Bound the work space before any high-order basis allocation.
    # Up to six independent field columns, then 21 second derivatives.
    count = (1, 7, 28)[int(selection[-1])] * len(z.join) + 1
    upper = 8 * (12 * count * len(z.x) + 20 * count * count)
    methods = ["direct", "stale", "boundary", "iterate"]
    feasible = upper < 2_400_000_000
    if feasible:
        methods.append(selection)
    del z
    result = compare(meta, name, methods, False)
    report = {
        "identity": identity,
        "freeze": rules,
        "selected": selection,
        "estimate_bytes": upper,
        "forecast_modes_allowed": feasible,
        "reference": meta,
        "result": result,
    }
    save(key, report)


if __name__ == "__main__":
    transfer(sys.argv[1])
