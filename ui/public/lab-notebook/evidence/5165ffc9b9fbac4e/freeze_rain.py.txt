"""Commitments before retrieval of the Jan-Feb issue archives."""

import json
import sys
from datetime import UTC, datetime

from archive_rain import DATES
from gauges_rain import read
from supply import CACHE, HERE, digest

LOCK = HERE / "before-winter.json"
PRIMARY = [
    "rain-linear-elevation",
    "hybrid-geometric",
    "route-fitted",
    "bounds-bracket",
]


def lock():
    assert not LOCK.exists()
    assert not any(CACHE.glob("20230*"))
    payload = {
        "utc": datetime.now(UTC).isoformat(),
        "primary": PRIMARY,
        "issues": DATES,
        "files": {
            p.name: digest(p)
            for p in sorted(HERE.iterdir())
            if p.suffix in (".json", ".py", ".md")
        },
    }
    with LOCK.open("x") as out:
        json.dump(payload, out, indent=1)
        out.write("\n")
    verify()
    print(payload["utc"], digest(LOCK))


def verify():
    seal = read("before-winter")
    assert seal["primary"] == PRIMARY and seal["issues"] == DATES
    for k, h in seal["files"].items():
        assert digest(HERE / k) == h, k


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        lock()
    else:
        verify()
