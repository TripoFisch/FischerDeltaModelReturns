"""Load only the prior development simulations, after matching the verified input hash."""

import hashlib
import json
import pickle
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATES = ("10-18", "11-02", "11-19")


def read(root, day):
    if day not in DATES:
        raise ValueError("unregistered water")
    r = json.loads((HERE.parent / "delta_mud_clock_20261230/report.json").read_bytes())[
        "inputs"
    ][day]
    directory = root if day == "11-19" else root / day
    path = directory / "network.pickle"
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != r["water_sha256"]:
            raise ValueError("Unrecognized water cache")
        f.seek(0)
        g, w, _, _ = pickle.load(f)
    assert w.t0 == g.t0 and w.dt == g.dt == 300
    t = w.t0 + np.arange(w.records, dtype=np.int64) * 300
    assert r["issue"] in t
    cuts = np.flatnonzero((t >= r["issue"]) & (t % 900 == 0))
    assert len(cuts) > 1 and np.all(np.diff(cuts) == 3)
    return g, w, cuts
