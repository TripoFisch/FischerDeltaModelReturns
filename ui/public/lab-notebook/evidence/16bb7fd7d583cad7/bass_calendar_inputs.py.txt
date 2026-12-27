"""Create public, aggregate calendar counts. Keep station data and sample dates local."""

import argparse
from bisect import bisect_right
from collections import defaultdict
from math import ceil, fsum
from pathlib import Path

from bass_samples import HERE, PERIODS, SURVEYS
from bass_locations import samples
from bass_samples import read
import json

LEADS = (1, 3, 7, 14)


def snapshot(path, value):
    if path.exists():
        assert read(path) == value
    else:
        with path.open("xb") as f:
            f.write((json.dumps(value, allow_nan=False, separators=(",", ":")) + "\n").encode())


def eligible(tows):
    return [x for x in tows if x.reach == "bay"]


def sample_days(tows):
    observations = defaultdict(lambda: defaultdict(list))
    for x in tows:
        observations[x.gear, x.station][x.day.toordinal()].append(x.hit)
    return {
        k: (sorted(days), {d: sum(v) / len(v) for d, v in days.items()}) for k, days in observations.items()
    }


def last_at(issue, series):
    days, observations = series
    idx = bisect_right(days, issue - 180) - 1
    if idx < 0 or issue - days[idx] > 730:
        return None
    return observations[days[idx]], issue - days[idx]


def held(tows):
    archive = sample_days(tows)
    out = {}
    for a, b in PERIODS[1:]:
        test = [x for x in tows if a <= x.day.year <= b]
        results = {}
        for lead in LEADS:
            grouped = defaultdict(list)
            ages = []
            for x in test:
                point = last_at(x.day.toordinal() - lead, archive[x.gear, x.station])
                if point is None:
                    continue
                y, age = point
                ages.append(age)
                grouped[x.gear, x.day.month].append((x.hit, y))
            cells = []
            for (gear, month), items in sorted(grouped.items()):
                cells.append(
                    [
                        gear,
                        month,
                        len(items),
                        sum(y for y, _ in items),
                        fsum((y - p) * (y - p) for y, p in items),
                    ]
                )
            ages.sort()
            quantiles = [ages[ceil(f * len(ages)) - 1] for f in (0.1, 0.5, 0.9)] if ages else []
            results[str(lead)] = dict(age_days=quantiles, matched=len(ages), total=len(test), cells=cells)
        out[str(a)] = results
    return out


def strata(tows):
    groups = defaultdict(list)
    days = defaultdict(set)
    for x in tows:
        assert x.reach == "bay" and (not x.fractional or x.hit)
        groups[x.day.year, x.gear, x.day.month].append(x)
        if not x.hit:
            continue
        days[x.day.year, "all"].add(x.day)
        days[x.day.year, x.gear].add(x.day)
    cells = []
    for (year, gear, month), items in sorted(groups.items()):
        cells.append([year, gear, month, len(items), sum(x.hit for x in items)])
    return dict(tows=cells, positive_days=[[y, g, len(v)] for (y, g), v in sorted(days.items())])


def reduce(tows):
    bay = eligible(tows)
    return dict(
        all=strata(bay), without_fractional=strata([x for x in bay if not x.fractional]), holding=held(bay)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    path = p.parse_args().folder
    data = {s: reduce(samples(path, s)) for s in SURVEYS}
    snapshot(HERE / "calendar-inputs.json", data)
    for name, record in data.items():
        print(name, len(record["all"]["tows"]), sum(x[3] for x in record["all"]["tows"]))
