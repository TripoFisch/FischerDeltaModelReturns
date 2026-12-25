"""Windows for timing and ebb tests. Acquire reserved data only after selection."""

import sys
from contextlib import contextmanager, nullcontext
from datetime import date, timedelta
from unittest.mock import patch

import gates

OLD = {k: gates.PERIODS[k] + gates.NEW[k] for k in ("nl", "bay")}
NL = {"jun24nl": "2024-06-01", "nov25nl": "2025-11-01"}
BAY = {
    "mar24bay": "2024-03-01",
    "sep25bay": "2025-09-01",
    "mar23bay": "2023-03-01",
    "mar22bay": "2022-03-01",
}
NEW = {"nl": list(NL), "bay": ["mar22bay", "sep25bay"]}


@contextmanager
def source(group, period):
    import fresh
    import unseen
    from support import DATA

    if period in (BAY if group == "bay" else NL):
        dates = {
            k: (v, str(date.fromisoformat(v) + timedelta(days=18)))
            for k, v in BAY.items()
        }
        with (
            patch.object(fresh, "ARCHIVE", DATA / "eighth"),
            patch.object(fresh, "NL", NL),
            patch.object(fresh, "BAY", BAY),
            patch.object(fresh, "DATES", dates),
            fresh.using(group),
        ):
            yield
    elif period in gates.NEW[group]:
        with unseen.source(group):
            yield
    else:
        assert period in gates.PERIODS[group]
        with fresh.using(group) if period in fresh.BAY else nullcontext():
            yield


if __name__ == "__main__":
    import fresh

    group = sys.argv[1]
    with source(group, NEW[group][0]):
        fresh.acquire(group)
