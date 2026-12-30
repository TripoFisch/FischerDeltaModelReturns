"""Recover step volumes at Holland Cut. Only use the documented local caches."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from replay import DATES, REFERENCE, digest


def get(w, out, date):
    from fdmr_plugins.dsm2 import operated_quality as oq

    if date not in DATES:
        raise ValueError("Closed origin")
    ref = json.loads(REFERENCE.read_bytes())["inputs"][date]
    base = w if date == "11-19" else w / date
    p = base / "network.pickle"
    if digest(p) != ref["water_sha256"]:
        raise ValueError("Unexpected archive")
    with p.open("rb") as f:
        g, water, _, _ = pickle.load(f)
    k = g.channel_ids.index(117)
    t = oq.clock_of(g, water)
    volume = water.volume[t > ref["issue"], k].astype(float)
    if (volume <= 0).any() or len(volume) % 3:
        raise ValueError("Unsupported volume")
    np.save(out / (date + "-volume.npy"), volume)


if __name__ == "__main__":
    get(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
