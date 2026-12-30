"""Pinned antecedent stage windows within the same open observation periods."""

from datetime import date, datetime, timedelta
from urllib.parse import urlencode
import sys
import numpy as np
from inputs import HERE, PRIVATE, read, GAUGE, obtain, TRAIN, LATER
from california import FOOT, ZERO, ZONES


def records():
    cohort = read(HERE / "retention.json")["dates"]
    return {
        d: row
        for d, row in read(HERE / "dates.json")["observations"].items()
        if d in cohort
    }


def requests():
    days = set()
    for key in records():
        day = date.fromisoformat(key)
        assert (
            day.year in TRAIN + LATER
            and 1 <= day.month <= 5
            and not key.endswith("-05-31")
        )
        for count in range(29):
            t = day - timedelta(days=count)
            if t.year == day.year:
                days.add(t)
    while days:
        start = min(days)
        nxt = start
        while nxt in days and (nxt - start).days < 29:
            days.remove(nxt)
            nxt += timedelta(days=1)
        assert nxt.month <= 5 and nxt.year == start.year
        query = GAUGE + urlencode(
            dict(
                Stations="YBY",
                SensorNums=1,
                dur_code="E",
                Start=str(start),
                End=str(nxt),
            )
        )
        yield start, nxt, query


def collect():
    sources = {}
    entries = {}
    for start, nxt, url in requests():
        values, receipt = obtain(
            PRIVATE / ("level-" + str(start) + ".json"), url, 1600000
        )
        assert isinstance(values, list)
        times, rejected = decode(values, start, nxt)
        for t, v in times.items():
            if t in entries:
                raise ValueError("Duplicate observations across windows")
            entries[t] = v
        sources[str(start)] = dict(
            receipt, n=len(values), usable=len(times), rejected=rejected, end=str(nxt)
        )
        if "fetch" in sys.argv:
            print(start, nxt, len(values), len(times), flush=True)
    return entries, sources


def decode(rows, start, stop):
    times = {}
    bad = 0
    for p in rows:
        assert (
            p["stationId"],
            p["SENSOR_NUM"],
            p["durCode"],
            p["sensorType"],
            p["units"],
        ) == ("YBY", 1, "E", "RIV STG", "FEET")
        t = datetime.strptime(p["obsDate"], "%Y-%m-%d %H:%M").replace(
            tzinfo=ZONES["standard"]
        )
        if not start <= t.date() < stop:
            continue
        v = p.get("value")
        if v is None or not np.isfinite(v) or p["dataFlag"].strip() or v < -100:
            bad += 1
            continue
        if t in times:
            raise ValueError("Duplicate clean observation")
        times[t] = float(v) * FOOT + ZERO
    return times, bad


if __name__ == "__main__" and "fetch" in sys.argv:
    try:
        collect()
    except (ValueError, OSError, RuntimeError, KeyError, AssertionError) as e:
        print(
            "acquisition stopped",
            type(e).__name__,
            getattr(e, "code", None),
            flush=True,
        )
        sys.exit(1)
