"""Historical air proxies from the same vintages as the forecast change."""

from noaa_air import archive, STARTS, EVENT, H, HERE, capture, audit, ThreadPoolExecutor
from datetime import UTC, datetime
from collections import Counter
import sys
import json

DAY = 24 * H
CYCS = (6, 12, 18)


def early(y):
    t = datetime(y, 1, 2, 8, tzinfo=UTC)
    last = datetime(y, 12, 4, 8, tzinfo=UTC)
    return list(range(int(t.timestamp()), int(last.timestamp()) + 1, DAY))


def support():
    training = early(2021) + early(2022)
    recent = [t - i * DAY for t in [*STARTS, EVENT] for i in range(1, 7)]
    return sorted(set(training + recent))


def collect():
    targets = [(t, h) for t in support() for h in CYCS]
    with ThreadPoolExecutor(max_workers=5) as pool:
        result = Counter()
        for n, s in enumerate(pool.map(lambda p: capture(*p), targets)):
            result[s.split(":")[0] if ":" in s else s] += 1
            if (n + 1) % 150 == 0:
                print(n + 1, result.most_common(3), flush=True)
    print(result.most_common(5))


def readback():
    vals = {}
    for t in support():
        checks = {str(h): audit(t, h) for h in CYCS}
        available = all(r["status"] == "supported" for r in checks.values())
        vals[archive.date(t)] = dict(
            start=t, source_issue=t - 20 * H, checks=checks, complete=available
        )
    (HERE / "air-history.json").write_text(
        json.dumps(vals, indent=1, allow_nan=False) + "\n"
    )
    for year in (2021, 2022):
        t = early(year)
        n = sum(vals[archive.date(s)]["complete"] for s in t)
        print(year, n, len(t))
        assert n >= 0.8 * len(t)


if __name__ == "__main__":
    if sys.argv[1] == "collect":
        collect()
    else:
        readback()
