"""Continue interrupted private batches without rerunning a complete measurement case."""

import json
import sys
from multiprocessing import get_context
from pathlib import Path

from restart import ARMS, KEYS, compute, digest


def missing(args):
    jobs = []
    out = args[-1]
    for day in KEYS:
        for method in ARMS:
            p = out / (day + "-" + method + ".json")
            if p.exists():
                meta = json.loads(p.read_bytes())
                assert meta["array"] == digest(p.with_suffix(".npz"))
            else:
                jobs.append((day, (method,), *args))
    return jobs


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    jobs = missing(args)
    print("Remaining replays", len(jobs), flush=True)
    if jobs:
        with get_context("spawn").Pool(3) as pool:
            list(pool.imap_unordered(compute, jobs, chunksize=1))
    assert not missing(args)
