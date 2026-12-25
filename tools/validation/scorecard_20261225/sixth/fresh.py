"""Collectors and fixed comparisons for the two pairs of new dates."""

import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from unittest.mock import patch

import collect
import external
import rhine
import rotterdam
from support import DATA, save

import rebound
import wedge

DATES = {"mar23": ("2023-03-10", "2023-03-28"), "oct25": ("2025-10-05", "2025-10-23")}
NL = {"oct24nl": "2024-10-15", "sep25": "2025-09-01"}
BAY = {k: v[0] for k, v in DATES.items()}
ARCHIVE = DATA / "sixth"


@contextmanager
def using(region):
    with (
        patch.object(external, "ARCHIVE", ARCHIVE),
        patch.object(external, "NL", NL if region == "nl" else {}),
        patch.object(external, "BAY", BAY if region == "bay" else {}),
        patch.object(external, "DATES", DATES if region == "bay" else {}),
    ):
        yield


def acquire(region):
    ARCHIVE.mkdir(exist_ok=True)
    with (
        using(region),
        patch.object(collect, "DATA", ARCHIVE),
        ThreadPoolExecutor(3) as pool,
    ):
        jobs = list(external.jobs())
        list(pool.map(collect.download, jobs))
        missing = [k for k, _, _ in jobs if not (ARCHIVE / (k + ".json")).exists()]
        print(len(jobs), missing)
        if missing:
            raise ValueError("Incomplete snapshot")


def replay(region, p, method):
    with using(region):
        if region == "bay":
            row = rebound.run(p, method)
        elif method in ("base", "local"):
            with external.inputs():
                row = (
                    rotterdam.run(p, "control")
                    if method == "base"
                    else rhine.simulate(p, "local")
                )
        else:
            row = wedge.run(p, method)
    print(
        p,
        method,
        [round(x["rmse"]) for x in row.get("all", row.get("scores", {})).values()],
        flush=True,
    )
    save(f"{region}_{method}_{p}", row)


if __name__ == "__main__":
    region, method = sys.argv[1:3]
    if region not in ("nl", "bay"):
        raise ValueError(region)
    if method == "collect":
        acquire(region)
    else:
        for p in sys.argv[3:] or (NL if region == "nl" else BAY):
            replay(region, p, method)
