"""Count only identified Venice Lagoon samples, with no inserted non-detections."""

from collections import Counter, defaultdict
from math import dist, isfinite
from pathlib import Path
import sys

from lagoon_pairs import measured
from veneto_sources import HERE, SPECIES, read, save, station, table

FILES = {"fish20182019.csv": (2018, 2019), "fish2021.csv": (2021,), "fish2024.csv": (2024,)}
PERIODS = {"earlier": (2018, 2019), "later": (2021, 2024)}


def status(values):
    if not values:
        return "missing"
    if len(values) != 1:
        return "repeated"
    try:
        count = float(values[0])
    except ValueError:
        return "invalid"
    if not count.is_integer() or count < 0:
        return "invalid"
    return "positive" if count else "zero"


def extract(sources, water):
    counts = Counter()
    groups = defaultdict(list)
    for years, row in sources:
        counts["rows"] += 1
        try:
            site, day, point = station(row, years)
            area, replicate = float(row[5]), row[7].strip()
            if not isfinite(area) or area <= 0 or not replicate:
                raise ValueError("effort")
        except (ValueError, IndexError):
            counts["excluded_rows"] += 1
            continue
        name = " ".join(row[8].split()).casefold()
        groups[site, day, replicate].append((point, area, name, row[9]))
    samples = []
    for (site, day, _), records in groups.items():
        meta = {(point, area) for point, area, _, _ in records}
        if len(meta) != 1:
            counts["inconsistent_samples"] += 1
            continue
        point, area = meta.pop()
        taxa = {s: status([value for _, _, name, value in records if name == s.casefold()]) for s in SPECIES}
        probe = water.get((site, day))
        matched = bool(probe and dist(point, probe[3]) <= 100)
        samples.append((site, day, area, taxa, matched))
    return samples, dict(counts)


def stats(group):
    counts = dict(samples=len(group), stations=len({r[0] for r in group}), dates=len({r[1] for r in group}),
                  years=sorted({r[1].year for r in group}), area_m2=sum(r[2] for r in group), species={})
    for name in SPECIES:
        rows = [(s, d, t[name]) for s, d, _, t, _ in group]
        known = [(s, d) for s, d, code in rows if code in ("positive", "zero")]
        distribution = Counter(code for _, _, code in rows)
        days = len({d for _, d, code in rows if code == "positive"})
        years = len({d.year for _, d in known})
        sites = len({s for s, _ in known})
        ok = years >= 2 and sites >= 10 and distribution["positive"] >= 10 and days >= 5 and distribution["zero"] >= 10
        counts["species"][name] = dict(counts=dict(distribution), positive_dates=days,
                                       known_years=years, known_sites=sites, qualified=ok)
    return counts


def evaluate(folder):
    water, _, _ = measured(folder)
    rows = ((years, r) for filename, years in FILES.items() for r in table(folder / filename)[1])
    samples, audit = extract(rows, water)
    periods = {}
    for label, years in PERIODS.items():
        period = [r for r in samples if r[1].year in years]
        periods[label] = dict(all=stats(period), matched=stats([r for r in period if r[-1]]))
    return dict(audit=audit, periods=periods)


def check(out):
    for group in out["periods"].values():
        assert group["matched"]["samples"] <= group["all"]["samples"]
        for item in group.values():
            assert set(item["species"]) == set(SPECIES)
            for data in item["species"].values():
                assert sum(data["counts"].values()) == item["samples"]
    return {s: all(g[k]["species"][s]["qualified"] for g in out["periods"].values() for k in ("all", "matched"))
            for s in SPECIES}


if __name__ == "__main__":
    path = HERE / "occurrence.json"
    results = evaluate(Path(sys.argv[1])) if len(sys.argv) == 2 else read(path)
    print(results["audit"])
    for label, series in results["periods"].items():
        print(label, series["all"], series["matched"]["samples"])
    print(check(results))
    save(path, results)
