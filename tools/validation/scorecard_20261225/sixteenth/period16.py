"""Windows for timing and ebb tests. Acquire reserved observations only after selection."""

import json
import sys
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import period15

PRIOR = period15.PRIOR
WINTER = period15.WINTER
OLD = {"nl": period15.OLD["nl"] + period15.NEW["nl"], "bay": period15.OLD["bay"]}
PLAN = dict(
    zip(
        ["dec23", "jan22", "mar23nl", "feb25nl", "feb22nl", "mar24nl", "dec24nl"],
        [
            "2023-12-05",
            "2022-01-14",
            "2023-03-17",
            "2025-02-20",
            "2022-02-01",
            "2024-03-15",
            "2024-12-20",
        ],
        strict=True,
    )
)
path = Path(__file__).with_name("reserve.json")
NL = json.loads(path.read_bytes()) if path.exists() else {}
BAY = {"jul23bay": "2023-07-01", "nov24bay": "2024-11-01"}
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
            patch.object(fresh, "ARCHIVE", DATA / "sixteenth"),
            patch.object(fresh, "NL", NL),
            patch.object(fresh, "BAY", BAY),
            patch.object(fresh, "DATES", dates),
            fresh.using(group),
        ):
            yield
    else:
        with period15.source(group, period):
            yield


if __name__ == "__main__":
    import fresh

    group = sys.argv[1]
    with source(group, NEW[group][0]):
        fresh.acquire(group)
