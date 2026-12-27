"""Compare time- and depth-matched ARPAV measurements in Venice Lagoon."""

from collections import Counter, defaultdict
from datetime import time
from itertools import combinations
from math import ceil, dist, isfinite, sqrt
from pathlib import Path
from statistics import fmean, median
import sys

from fdmr_plugins.biology import fishing
from veneto_sources import HERE, capture, read, save, station, table

YEARS = range(2018, 2026)
PERIODS = {"2018-21": range(2018, 2022), "2022-25": range(2022, 2026)}


def parse(row, year):
    if len(row) != 14:
        raise ValueError("unexpected columns")
    site, day, point = station(row, {year})
    clock = time.fromisoformat(row[5].strip())
    if clock.tzinfo or clock.microsecond:
        raise ValueError("ambiguous clock")
    seconds = 3600*clock.hour + 60*clock.minute + clock.second
    depth, temp, salt = (float(row[i]) for i in (6, 7, 9))
    if not isfinite(depth) or not -2 <= temp <= 40 or not 0 <= salt <= 50:
        raise ValueError("invalid measurement")
    return (site, day, seconds, depth), (point, temp, salt)


def select(rows):
    candidates, locations = defaultdict(set), defaultdict(set)
    audit = Counter()
    for y, row in rows:
        audit["total"] += 1
        try:
            key, data = parse(row, y)
        except ValueError:
            audit["invalid"] += 1
            continue
        site, day, second, depth = key
        locations[site].add(data[0])
        if abs(depth) > .50:
            audit["deep"] += 1
            continue
        audit["negative" if depth < 0 else "positive" if depth > 0 else "zero"] += 1
        if data in candidates[key]:
            audit["duplicate"] += 1
        candidates[key].add(data)
    moved = {site for site, locs in locations.items() if any(dist(a, b) > 100 for a, b in combinations(locs, 2))}
    found = {}
    for (site, day, second, depth), values in candidates.items():
        if len(values) != 1:
            audit["conflict"] += len(values)
            continue
        if site in moved:
            audit["moved"] += 1
            continue
        key = site, day
        # Prefer a reading close to a quarter metre, then the first eligible time.
        candidate = (round(abs(abs(depth)-.25), 8), second, depth, *next(iter(values)))
        if key in found:
            audit["other_samples"] += 1
        if key not in found or candidate < found[key]:
            found[key] = candidate
    audit["selected"] = len(found)
    assert audit["total"] == sum(audit[k] for k in (
        "invalid", "deep", "duplicate", "conflict", "moved", "other_samples", "selected"))
    return found, dict(audit), sorted(moved)


def measured(folder):
    assert capture(folder) == read(HERE / "inventory.json")
    rows = ((year, r) for year in YEARS for r in table(folder / f"probe{year}.csv")[1])
    return select(rows)


def support(found):
    dates = defaultdict(list)
    for site, d in found:
        dates[site, d.year].append(d)
    passing = {y: set() for y in YEARS}
    histogram = {}
    for (site, y), days in sorted(dates.items()):
        seasons = sorted({1 + (d.month - 1)//3 for d in days})
        histogram.setdefault(site, {})[str(y)] = dict(count=len(days), quarters=seasons)
        if len(days) >= 4 and len(seasons) >= 3:
            passing[y].add(site)
    common = {f"{a}-{b}": len(passing[a] & passing[b]) for a, b in combinations(YEARS, 2)}
    return dict(qualified=max(common.values()) >= 5, common=common,
                annual={str(y): len(s) for y, s in passing.items()}, stations=histogram)


def pairs(found, years):
    by_day = defaultdict(list)
    rules = fishing.load(HERE.parents[2] / "regions/venice-lagoon")["adriatic_branzino_orata"]
    for (site, d), (_, second, depth, point, temp, salt) in sorted(found.items()):
        if d.year in years:
            migration = d.month in rules["migration_months"]
            t = float(fishing.band_score([temp], rules["temperature_bands"], migration, "temperature_bands")[0])
            s = float(fishing.band_score([salt], rules["salinity_bands"], migration)[0])
            by_day[d].append((site, second, depth, temp, salt, t, s))
    for day, group in by_day.items():
        for a, b in combinations(group, 2):
            assert a[0] != b[0]
            if abs(a[1]-b[1]) > 3600 or abs(a[2]-b[2]) > .10000001:
                continue
            yield day, (a[0], b[0]), (abs(a[3]-b[3]), abs(a[4]-b[4]), a[5] != b[5], a[6] != b[6],
                                      abs(a[5]*a[6] - b[5]*b[6]) > 1e-9)


def summary(rows):
    grouped = defaultdict(list)
    sites = set()
    for day, names, values in rows:
        grouped[day].append(values)
        sites.update(names)
    n = len(rows)
    adequate = n >= 100 and len(grouped) >= 20 and len(sites) >= 5
    result = dict(pairs=n, dates=len(grouped), stations=len(sites), coverage=adequate)
    if not rows:
        return result
    for i, label in enumerate(("temperature", "salinity", "thermal_factor", "salt_factor", "product")):
        values = sorted(v[i] for _, _, v in rows)
        if i < 2:
            result[label] = dict(rms=sqrt(fmean(v*v for v in values)), median=median(values),
                                 p90=values[ceil(.9*n)-1],
                                 date_rms=sqrt(fmean(fmean(r[i]**2 for r in g) for g in grouped.values())))
        else:
            result[label] = dict(unequal=sum(values), rate=fmean(values),
                                 date_rate=fmean(fmean(r[i] for r in g) for g in grouped.values()))
    result["shared"] = adequate and all(result["temperature"][p+"rms"] <= .5
                                        and result["salinity"][p+"rms"] <= 1
                                        and result["product"][p+"rate"] <= .05 for p in ("", "date_"))
    return result


def evaluate(found, audit, moved):
    coverage = support(found)
    out = dict(audit=audit, moved=moved, coverage=coverage)
    if coverage["qualified"]:
        out["periods"] = {p: summary(list(pairs(found, ys))) for p, ys in PERIODS.items()}
    return out


if __name__ == "__main__":
    path = HERE / "pairs.json"
    data = evaluate(*measured(Path(sys.argv[1]))) if len(sys.argv) == 2 else read(path)
    save(path, data)
    print(data["audit"], data["moved"], data["coverage"]["annual"])
    for label, item in data.get("periods", {}).items():
        print(label, item)
