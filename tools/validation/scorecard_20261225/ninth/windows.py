"""Windows for timing and ebb tests. Acquire reserved data only after selection."""

import sys
from contextlib import contextmanager
from datetime import date, timedelta
from unittest.mock import patch

import periods

OLD = {k: periods.OLD[k] + periods.NEW[k] for k in ("nl", "bay")}
NL = {"aug23nl": "2023-08-01", "mar25nl": "2025-03-01"}
BAY = {"may24bay": "2024-05-01", "may23bay": "2023-05-01", "nov25bay": "2025-11-01"}
NEW = {"nl": list(NL), "bay": ["may23bay", "nov25bay"]}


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
            patch.object(fresh, "ARCHIVE", DATA / "ninth"),
            patch.object(fresh, "NL", NL),
            patch.object(fresh, "BAY", BAY),
            patch.object(fresh, "DATES", dates),
            fresh.using(group),
        ):
            yield
    else:
        with periods.source(group, period):
            yield


if __name__ == "__main__":
    import fresh

    group = sys.argv[1]
    with source(group, NEW[group][0]):
        fresh.acquire(group)
