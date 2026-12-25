"""Windows for timing and ebb tests. Acquire reserved observations only after selection."""

import sys
from contextlib import contextmanager
from datetime import date, timedelta
from unittest.mock import patch

import windows

OLD = {k: windows.OLD[k] + windows.NEW[k] for k in ("nl", "bay")}
NL = {
    "sep14nl": "2014-09-01",
    "sep18nl": "2018-09-01",
    "sep19nl": "2019-09-01",
    "sep20nl": "2020-09-01",
    "sep21nl": "2021-09-01",
    "sep22nl": "2022-09-01",
    "sep23nl": "2023-09-01",
    "may25nl": "2025-05-01",
}
BAY = {"jan23bay": "2023-01-01", "jun25bay": "2025-06-01"}
NEW = {"nl": ["sep14nl", "may25nl"], "bay": list(BAY)}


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
            patch.object(fresh, "ARCHIVE", DATA / "tenth"),
            patch.object(fresh, "NL", NL),
            patch.object(fresh, "BAY", BAY),
            patch.object(fresh, "DATES", dates),
            fresh.using(group),
        ):
            yield
    else:
        with windows.source(group, period):
            yield


if __name__ == "__main__":
    import fresh

    group = sys.argv[1]
    with source(group, NEW[group][0]):
        fresh.acquire(group)
