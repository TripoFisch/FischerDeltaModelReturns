"""Windows for timing and ebb tests. Acquire reserved observations only after selection."""

import sys
from contextlib import contextmanager
from datetime import date, timedelta
from unittest.mock import patch

import period13

PRIOR = period13.OLD["nl"] + period13.NEW["nl"]
WINTER = {
    "winter23": "2023-01-15",
    "nov22": "2022-11-20",
    "feb24": "2024-02-14",
    "winter25": "2025-01-15",
}
OLD = {"bay": period13.OLD["bay"], "nl": PRIOR + list(WINTER)}
import json
from pathlib import Path

PLAN = {
    "jan11": "2024-01-11",
    "jul21": "2021-07-17",
    "feb21": "2021-02-06",
    "jan26": "2024-01-26",
    "dec23": "2023-12-05",
    "jan22": "2022-01-14",
}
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
            patch.object(fresh, "ARCHIVE", DATA / "fourteenth"),
            patch.object(fresh, "NL", NL),
            patch.object(fresh, "BAY", BAY),
            patch.object(fresh, "DATES", dates),
            fresh.using(group),
        ):
            yield
    elif group == "nl" and period in WINTER:
        with patch.object(period13, "NL", WINTER), period13.source(group, period):
            yield
    else:
        with period13.source(group, period):
            yield


if __name__ == "__main__":
    import fresh

    group = sys.argv[1]
    with source(group, NEW[group][0]):
        fresh.acquire(group)
