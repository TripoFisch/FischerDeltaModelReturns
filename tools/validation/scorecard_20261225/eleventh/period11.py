"""Windows for timing and ebb tests. Acquire reserved observations only after selection."""

import sys
from contextlib import contextmanager
from datetime import date, timedelta
from unittest.mock import patch

import period10

OLD = {k: period10.OLD[k] + period10.NEW[k] for k in ("nl", "bay")}
NL = {"apr24nl": "2024-04-01", "dec25nl": "2025-12-01"}
BAY = {"dec22bay": "2022-12-01", "aug25bay": "2025-08-01"}
NEW = {"nl": list(NL), "bay": list(BAY)}


@contextmanager
def source(group, period):
    import fresh
    from support import DATA

    if period in (BAY if group == "bay" else NL):
        dates = {
            k: (v, str(date.fromisoformat(v) + timedelta(days=18)))
            for k, v in BAY.items()
        }
        with (
            patch.object(fresh, "ARCHIVE", DATA / "eleventh"),
            patch.object(fresh, "NL", NL),
            patch.object(fresh, "BAY", BAY),
            patch.object(fresh, "DATES", dates),
            fresh.using(group),
        ):
            yield
    else:
        with period10.source(group, period):
            yield


if __name__ == "__main__":
    import fresh

    group = sys.argv[1]
    with source(group, NEW[group][0]):
        fresh.acquire(group)
