"""Check whether a blank inventory day conceals other readings in the same windows."""

import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from fetch_gates import A8, DEPOT, YEARS, get, lock, put


def complete(live):
    reference = json.loads(Path("archive.json").read_bytes())
    assert (
        reference["identity"] == lock("archive.sha256")
        and len(reference["requests"]) == 8
    )
    d = {"identity": lock("outage.sha256"), "requests": []}
    if live:
        assert len(list(DEPOT.glob("*.reserve"))) == 8
        end = max(
            datetime.fromisoformat(r["requestedUTC"]) for r in reference["requests"]
        )
        assert (datetime.now(UTC) - end).total_seconds() > 15
        time.sleep(8.2)
    for variable in ("00010", "00095"):
        for y in YEARS:
            get(d, A8, y, variable, live=live)
    assert len(list(DEPOT.glob("*.reserve"))) == 12
    p = Path("outage.json")
    if not p.exists():
        put(p, d)
    else:
        assert json.loads(p.read_bytes()) == d


if __name__ == "__main__":
    assert sys.argv[1:] in ([], ["--staged-window"])
    complete(sys.argv[1:] == ["--staged-window"])
