"""Freeze all models and their development comparisons before supplemental data."""

import json
import sys
from datetime import UTC, datetime

from route_inputs import CACHE, DATES, HERE, digest, read

LOCK = HERE / "before-route.json"
PRIMARY = ["motion-winter-capped", "mean-winter-capped", "agree", "range-union"]


def verify():
    prior = read("before-route")
    assert prior["primary"] == PRIMARY and prior["issues"] == DATES
    for k, h in prior["files"].items():
        assert digest(HERE / k) == h, k
    assert (
        digest(HERE.parent / "bay_tributary_rain_20261229" / "receipts.json")
        == prior["prior_study"]
    )


def seal():
    assert not LOCK.exists() and not list(CACHE.glob("test-*.json"))
    assert not list(CACHE.glob("202312*"))
    record = {
        "utc": datetime.now(UTC).isoformat(),
        "primary": PRIMARY,
        "issues": DATES,
        "prior_study": digest(
            HERE.parent / "bay_tributary_rain_20261229" / "receipts.json"
        ),
        "files": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()},
    }
    with LOCK.open("x") as w:
        json.dump(record, w, indent=1)
        w.write("\n")
    verify()
    print(record["utc"], digest(LOCK))


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        seal()
    else:
        verify()
