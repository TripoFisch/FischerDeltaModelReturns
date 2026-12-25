"""Second preregistered comparison, other seasons never used for development."""

import sys
from concurrent.futures import ThreadPoolExecutor

from fetch import SITES, download, iso, noaa

# Four days of history, first 14 targets days 05 through 18 UTC inclusive.
NEW = ("202402", "202405", "202408", "202411", "202602", "202605", "202608", "202611")


def jobs():
    for m in NEW:
        for s in SITES:
            for p in ("water_level", "predictions"):
                yield (
                    m + "01" + s + p,
                    *noaa(
                        s,
                        m + "01",
                        m + "19",
                        p,
                        "MSL" if s in ("9444900", "9445958") else "NAVD",
                    ),
                )


if __name__ == "__main__":
    if "fetch" in sys.argv:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(download, jobs()))
    else:
        from local_tide import run

        run("confirm", [(m + "01", iso(m + "05")) for m in NEW])
