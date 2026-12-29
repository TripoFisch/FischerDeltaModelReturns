"""Extend the archived control through 14 days without mixing vintages."""

from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import sys
from noaa_air import H, LEADS, capture, audit, archive
from daily_weather import NEW, ORIGINS, receipt, read, put

WEEK = LEADS[18:]
assert len(WEEK) == 27 and WEEK[:3] == [150, 156, 162]


def collect():
    statuses = Counter()
    with ThreadPoolExecutor(max_workers=5) as pool:
        for i, t in enumerate(NEW, 1):
            for r in pool.map(lambda h: capture(t, h), WEEK):
                statuses[r] += 1
            if i % 20 == 0 or i == len(NEW):
                print(i, archive.date(t), statuses.most_common(2), flush=True)


def verify():
    for y, times in ORIGINS.items():
        data = {}
        for t in times:
            checks = {str(h): audit(t, h) for h in WEEK}
            valid = all(z["status"] == "supported" for z in checks.values())
            data[archive.date(t)] = dict(
                start=t, source_issue=t - 20 * H, checks=checks, complete=valid
            )
        n = sum(z["complete"] for z in data.values() if z["start"] in NEW)
        nmax = sum(t in NEW for t in times)
        put(f"air-extra-{y}.json", data)
        print(y, n, nmax)
        assert n >= 0.9 * nmax


if __name__ == "__main__":
    if sys.argv[1] == "check":
        assert receipt() == read("weather-choice.json")
    else:
        assert receipt() == read("weather-choice.json")
        if sys.argv[1] == "collect":
            collect()
        else:
            verify()
