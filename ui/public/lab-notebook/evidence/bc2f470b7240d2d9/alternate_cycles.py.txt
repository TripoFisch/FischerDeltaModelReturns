"""Alternate prior weather cycles. No thermal data enter the collection."""

from datetime import datetime, UTC
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import sys
from noaa_air import capture, audit, LEADS, HERE, archive, STARTS
from air_history import DAY, CYCS

DATES = [
    int(datetime(year, 7, 8, 8, tzinfo=UTC).timestamp()) + 14 * DAY * i
    for year in (2023, 2024, 2026)
    for i in range(10)
]
PAST = sorted({t - j * DAY for t in DATES for j in range(1, 7)})
assert set(DATES).isdisjoint(STARTS)


def collect():
    with ThreadPoolExecutor(max_workers=5) as pool:
        stats = Counter()
        for t in DATES + PAST:
            leads = LEADS if t in DATES else CYCS
            for r in pool.map(lambda h: capture(t, h), leads):
                stats[r] += 1
            if t in DATES:
                print(archive.date(t), stats.most_common(3))
        print(stats.most_common(5))


def verify():
    for label, origins, leads in (("alternate", DATES, LEADS), ("recent", PAST, CYCS)):
        values = {}
        for t in origins:
            records = {str(h): audit(t, h) for h in leads}
            accepted = all(x["status"] == "supported" for x in records.values())
            values[archive.date(t)] = dict(
                start=t, source_issue=t - 20 * 3600, complete=accepted, checks=records
            )
        (HERE / f"air-{label}.json").write_text(
            json.dumps(values, indent=1, allow_nan=False) + "\n"
        )
        print(label, sum(r["complete"] for r in values.values()), len(values))


if __name__ == "__main__":
    if sys.argv[1] == "collect":
        collect()
    else:
        verify()
