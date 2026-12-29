"""Recovery of historical air data at the other start dates."""

from datetime import datetime, UTC
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import sys
import hashlib
from noaa_air import H, HERE, LEADS, EVENT, STARTS, capture, audit, archive
from alternate_cycles import DATES
from air_exchange import read, put
from weather_transfer import lock

YEARS = (2023, 2024, 2026)
WEEK = LEADS[:18]
ORIGINS = {
    y: [
        int(datetime(y, 7, 1, 8, tzinfo=UTC).timestamp()) + i * 24 * H
        for i in range(142)
    ]
    for y in YEARS
}
SEEN = set(STARTS + DATES + [EVENT])
NEW = sorted(set().union(*ORIGINS.values()) - SEEN)
assert len(NEW) == 362 and len(SEEN) == 64 and len(WEEK) == 18


def receipt():
    assert lock() == read("air-choice.json")
    files = "air-choice.json daily_weather.py air_queue.py air-transfer.json air-alternate.json queue-starts.json queue-other.json".split()
    assert all(
        r["checks"]["decay"]["safe"]
        for name in ("queue-starts", "queue-other")
        for k, r in read(name + ".json").items()
        if not k.startswith("event")
    )
    return dict(
        response="decay",
        starts=NEW,
        files={k: hashlib.sha256((HERE / k).read_bytes()).hexdigest() for k in files},
    )


def freeze():
    assert not (HERE / "weather-choice.json").exists()
    put("weather-choice.json", receipt())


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
        put(f"air-daily-{y}.json", data)
        print(y, n, nmax)
        assert n >= 0.9 * nmax


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze()
    else:
        assert receipt() == read("weather-choice.json")
        if sys.argv[1] == "collect":
            collect()
        else:
            verify()
