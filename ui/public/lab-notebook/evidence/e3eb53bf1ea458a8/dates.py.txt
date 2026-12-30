"""Choose station-bracketed cases before looking at sensor pixels."""

from collections import Counter
import logging, sys
from inputs import HERE, TRAIN, OLD, read, station
from inventory import inventory
from metadata import day


def distinct():
    development = read(OLD / "reach.json")
    return set(
        d
        for label in ("development", "later", "stress")
        for d in development[label]["dates"]
    )


def times():
    records, header = inventory()
    assert read(HERE / "inventory.json") == header
    flags = distinct()
    return records, {
        d: (
            "31 May"
            if d.endswith("-05-31")
            else "earlier Landsat"
            if d in flags and int(d[:4]) not in TRAIN
            else "cloud"
            if item["properties"]["eo:cloud_cover"] >= 55
            else ""
        )
        for d, item in records.items()
    }


def acquire():
    logging.disable(logging.CRITICAL)
    records, reasons = times()
    print(dict(Counter(reasons.values())), flush=True)
    for d, item in records.items():
        if reasons[d]:
            continue
        try:
            t, _ = day(item)
            values, _ = station(t)
            print(d, len(values), flush=True)
        except (ValueError, OSError, RuntimeError, KeyError, AssertionError) as exc:
            print(d, type(exc).__name__, getattr(exc, "code", None), flush=True)
            break


if __name__ == "__main__" and "fetch" in sys.argv:
    acquire()
