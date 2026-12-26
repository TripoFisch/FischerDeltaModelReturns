"""Download water levels for independent checks of the tidal heads."""

import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import collect
from support import DATA

from evaluate13 import read

SITES = [
    "hoekvanholland.maeslantkering.beneden.noord",
    "europoort.hartelbrug",
    "maassluis",
    "scheurhaven",
]


def acquire(periods):
    collect.DATA = DATA / "thirteenth"
    jobs = []
    for p in periods:
        start = (
            int(datetime.fromisoformat(read("nl_current_" + p)["start"]).timestamp())
            - 289 * 600
        )
        for site in SITES:
            jobs.append(
                (
                    p + site,
                    *collect.rws_query(site, "water_level", start, start + 864000),
                )
            )
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(collect.download, jobs))


if __name__ == "__main__":
    acquire(sys.argv[1:])
