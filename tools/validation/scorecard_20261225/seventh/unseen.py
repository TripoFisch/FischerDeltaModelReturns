"""Only request the new periods for a region after committing its selection."""

import sys
from contextlib import contextmanager
from unittest.mock import patch

import external
import fresh
import rebound
import rotterdam
from support import DATA, save

import flush
import front

DATES = {"apr23": ("2023-04-10", "2023-04-28"), "feb26": ("2026-02-05", "2026-02-23")}
NL = {**fresh.NL, "oct23nl": "2023-10-15"}


@contextmanager
def source(group):
    with (
        patch.object(fresh, "ARCHIVE", DATA / "seventh"),
        patch.object(fresh, "DATES", DATES),
        patch.object(fresh, "BAY", {p: d[0] for p, d in DATES.items()}),
        patch.object(fresh, "NL", NL),
        fresh.using(group),
    ):
        yield


def acquire(group):
    with source(group):
        fresh.acquire(group)


def replay(group, p, method):
    with source(group):
        if group == "bay":
            if method in ("base", "energy"):
                return rebound.run(p, method)
            return flush.run(p, method)
        if p == "oct24nl":
            with external.inputs():
                gap = rotterdam.run(p, "control")
                assert gap.get("unavailable") == "boundary gap" and list(
                    gap["missing"]
                )[-2:] == [1441, 1441]
            if method == "base":
                return gap
            return {**gap, "method": method, "scored": False}
        if method == "base":
            with external.inputs():
                return rotterdam.run(p, "control")
        return front.run(p, method)


if __name__ == "__main__":
    group, method = sys.argv[1:]
    assert group in ("bay", "nl")
    if method == "collect":
        acquire(group)
    else:
        for p in DATES if group == "bay" else NL:
            res = replay(group, p, method)
            print(
                p,
                method,
                [
                    (k, v["n"], round(v["rmse"]))
                    for k, v in res.get("all", res.get("scores", {})).items()
                ],
                flush=True,
            )
            save(f"{group}_{method}_{p}", res)
