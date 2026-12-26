"""Windows for timing and ebb tests. Acquire reserved observations only after selection."""

import json
import sys
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import period17

PRIOR = period17.PRIOR
WINTER = period17.WINTER
OLD = {"nl": period17.OLD["nl"] + period17.NEW["nl"], "bay": period17.OLD["bay"]}
PLAN = json.loads(Path(__file__).with_name("plan.json").read_bytes())
PLAN.update(json.loads(Path(__file__).with_name("supplement.json").read_bytes()))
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
            patch.object(fresh, "ARCHIVE", DATA / "eighteenth"),
            patch.object(fresh, "NL", NL),
            patch.object(fresh, "BAY", BAY),
            patch.object(fresh, "DATES", dates),
            fresh.using(group),
        ):
            yield
    else:
        with period17.source(group, period):
            yield


if __name__ == "__main__":
    import fresh

    group = sys.argv[1]
    with source(group, NEW[group][0]):
        fresh.acquire(group)
