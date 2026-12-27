"""Where do the two surveys sample? Report coverage without identifying fishing spots."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
import gzip
import io
import math
from pathlib import Path
from typing import NamedTuple
from bass_samples import HERE, PERIODS, REACHES, SURVEYS, read, save, signature


class Tow(NamedTuple):
    day: date
    station: str
    gear: str
    reach: str
    area: str
    margin: bool
    hit: bool
    fractional: bool


def near_edge(lon, lat):
    return 37.95 <= lat <= 38.10 and abs(lon + 121.905) * 111320 * math.cos(math.radians(lat)) <= 2000


def samples(folder, name):
    report = read(HERE / "inventory.json")["surveys"][name]
    raw = gzip.decompress((folder / (name + ".csv.gz")).read_bytes())
    assert signature(raw) == report["samples_sha256"]
    out = []
    for row in csv.DictReader(io.StringIO(raw.decode())):
        if row["status"] not in {"empty", "other", "detected"}:
            continue
        assert row["station"] and row["method"] and row["reach"] in REACHES
        day = date.fromisoformat(row["date"])
        assert 1980 <= day.year <= 2025
        margin = near_edge(float(row["lon"]), float(row["lat"]))
        assert row["fractional"] in ("True", "False")
        out.append(
            Tow(
                day,
                row["station"],
                row["method"],
                row["reach"],
                row["area"],
                margin,
                row["status"] == "detected",
                row["fractional"] == "True",
            )
        )
    assert len(out) == sum(report["counts"][s] for s in ("empty", "other", "detected"))
    assert sum(x.hit for x in out) == report["counts"]["detected"]
    return out


def counts(items):
    return dict(samples=len(items), positive=sum(x.hit for x in items))


def divided(items, attribute):
    groups = defaultdict(list)
    for tow in items:
        groups[getattr(tow, attribute)].append(tow)
    return {key: counts(group) for key, group in sorted(groups.items())}


def robust(x):
    return x["samples"] >= 200 and x["positive"] >= 20


def footprint(items):
    at = Counter(x.station for x in items)
    positive = Counter(x.station for x in items if x.hit)
    # Break ties in counts with the station identifier, without reporting individual sites.
    lead = min(positive, key=lambda s: (-positive[s], s), default=None)
    broad = divided(items, "area")
    reduced = counts([x for x in items if x.station != lead])
    inland = counts([x for x in items if not x.margin])
    areas = sum(x["positive"] >= 5 for x in broad.values())
    total = counts(items)
    largest = max(at.values(), default=0)
    p = positive[lead]
    return dict(
        **total,
        stations=len(at),
        positive_stations=len(positive),
        largest_sample_count=largest,
        largest_sample_share=largest / len(items) if items else None,
        largest_positive_count=p,
        largest_positive_share=p / total["positive"] if total["positive"] else None,
        sufficient_areas=areas,
        areas=broad,
        without_leading_station=reduced,
        without_boundary=inland,
        broad=robust(inland) and robust(reduced) and areas >= 2 and 2 * p <= total["positive"],
    )


def audit(items):
    result = {}
    for reach in REACHES:
        groups = []
        for a, b in PERIODS:
            rows = [x for x in items if x.reach == reach and a <= x.day.year <= b]
            by_gear = {
                gear: divided([x for x in rows if x.gear == gear], "area")
                for gear in sorted({x.gear for x in rows})
            }
            groups.append(dict(years=[a, b], by_gear=by_gear, **footprint(rows)))
        result[reach] = groups
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    folder = p.parse_args().folder
    summary = {s: audit(samples(folder, s)) for s in SURVEYS}
    save(HERE / "footprint.json", summary)
    for s, area in summary.items():
        for row in area["bay"]:
            print(
                s,
                row["years"],
                row["broad"],
                row["stations"],
                row["largest_sample_count"],
                row["largest_positive_count"],
                row["without_leading_station"],
                row["without_boundary"],
                row["areas"],
            )
