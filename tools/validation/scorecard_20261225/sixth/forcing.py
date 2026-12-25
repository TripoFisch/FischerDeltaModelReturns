"""Run the previous 1-D and 2-D controls once to drive every nearshore case."""

import os
import sys
from pathlib import Path

import numpy as np
from shelf import shelf
from surge import KB, SA, continuation, inputs, level, run

CACHE = Path(os.environ["FDMR_RESULTS"]) / "cache"


def prepare(event, scale=8):
    base, frozen = inputs()
    sea = continuation(frozen, "wave") if event == "sandy" else level(event, "8531680")
    t, plain, clock = run(base, event, sea)
    z, check = shelf(event, sea, t, scale, "wind", 2)
    assert all(e[0] < 1.0e-6 for e in clock)
    assert not any(check["shallow"][:2]) and np.all(np.diff(t) == 360)
    CACHE.mkdir(parents=True, exist_ok=True)
    name = event if scale == 8 else event + "_" + str(scale)
    np.savez(
        CACHE / (name + ".npz"),
        t=t,
        z=z,
        probes=check["probes"],
        plain=np.array([plain[KB], plain[SA]]),
    )
    print(event, check["closure"], check["peakCourant"], flush=True)


if __name__ == "__main__":
    prepare(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
