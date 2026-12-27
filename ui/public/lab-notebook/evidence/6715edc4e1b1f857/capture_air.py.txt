"""Obtain only registered GEFS fields, retaining the original 00 UTC availability test."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

from morgan_water import H, HERE, read

sys.path.insert(0, str(HERE.parent / "longview_weather_20261227"))
import air_archive as raw

STEPS = tuple(range(6, 349, 6))


def starts():
    cases = [r["issue"] for r in read(HERE / "support.json")["starts"] if r["ok"]]
    assert len(cases) == 25
    return cases


def source(folder, previous, start, lead):
    location = raw.location(previous, start, lead)
    return location if (location / "receipt.json").exists() else raw.location(folder, start, lead)


def obtain(folder, previous, start, lead):
    root = source(folder, previous, start, lead)
    path = root / "receipt.json"
    reused = path.exists()
    if not reused:
        # The shared reader indexes the preceding 12 UTC run using 03 UTC
        # of the following date. Availability must still pass at 00 UTC.
        result = raw.record(folder, start + 3*H, lead)
        if not path.exists():
            return result
    info = read(path)
    assert info["url"] == raw.source_url(start - 12*H, "c00", lead)
    ready = max(info["index"]["modified"], info["field"]["modified"])
    if ready > start:
        return "late"
    return "reused" if reused else "on time"


def run(folder, previous):
    with ThreadPoolExecutor(max_workers=4) as pool:
        for start in starts():
            results = list(pool.map(lambda lead: obtain(folder, previous, start, lead), STEPS))
            print(raw.date(start), dict(Counter(results).most_common(3)), flush=True)
            if not any(x in {"on time", "reused", "late"} for x in results):
                break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("previous", type=Path)
    args = parser.parse_args()
    run(args.folder, args.previous)
