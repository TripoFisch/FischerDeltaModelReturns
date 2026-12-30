"""Replay only the registered branch case in the full solver."""

import multiprocessing as mp
import sys
from pathlib import Path

from freeport import advance
from mixture import KEYS, load


def one(job):
    d, work, root, db, out = job
    record = load(out / "supply.json")["starts"][d]
    advance(d, work, root, db, out, {"delta": {"river": record["delta"]["branch"]}})
    print(d, flush=True)


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(one, [(d, *args) for d in KEYS]))
