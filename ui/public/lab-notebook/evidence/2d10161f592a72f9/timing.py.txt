"""Score seasonal encounter timing conditional on the actual Oregon effort."""

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "python")]
import intake  # noqa: E402
from fdmr_plugins.biology import fishing  # noqa: E402


def halfway(series, weight):
    target = sum(map(weight, series))
    if target <= 0:
        return None
    total = 0
    for r in series:
        total += weight(r)
        if total * 2 >= target:
            return r["day"]


def month(series, key):
    total = sum(r["anglers"] for r in series)
    return 100 * sum(r[key] for r in series) / total if total else None


def timing(data, year, rule):
    rows = sorted((r for r in data if r["day"].year == year), key=lambda r: r["day"])
    groups = [[r for r in rows if r["day"].month == m] for m in (8, 9)]
    factors = [fishing.season_of(rule, m) for m in (8, 9)]
    stats = {}
    for label, group in zip(("August", "September"), groups):
        stats[label] = dict(
            days=len(group),
            effort=sum(r["anglers"] for r in group),
            per_100={k: month(group, k) for k in ("chinook", "kept", "coho")},
        )
    supported = all(len(g) >= 10 and sum(r["anglers"] for r in g) > 0 for g in groups)
    observed = halfway(rows, lambda r: r["chinook"])
    if not supported or not observed or not month(groups[0], "chinook"):
        return dict(months=stats, supported=False, passes=False)
    held = halfway(rows, lambda r: r["anglers"])
    season = halfway(rows, lambda r: r["anglers"] * fishing.season_of(rule, r["day"].month))
    ratio = month(groups[1], "chinook") / month(groups[0], "chinook")
    expected = factors[1] / factors[0]
    improve = abs((held - observed).days) - abs((season - observed).days)
    same_direction = (ratio - 1) * (expected - 1) > 0
    return dict(
        months=stats,
        supported=True,
        september_over_august=ratio,
        season_ratio=expected,
        halfway=dict(actual=observed.isoformat(), constant=held.isoformat(), calendar=season.isoformat()),
        error_days=dict(constant=(held - observed).days, calendar=(season - observed).days),
        passes=same_direction and improve >= 1,
    )


def run(raw):
    rule = fishing.load(ROOT / "regions/columbia")["fall_chinook_buoy10"]
    data, check = intake.oregon(raw)
    assert check == json.loads((HERE / "inventory.json").read_bytes())["oregon"]
    results = {str(y): timing(data, y, rule) for y in range(2023, 2026)}
    return dict(years=results, support=all(r["passes"] for r in results.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    results = run(parser.parse_args().raw)
    intake.write_or_check(HERE / "timing.json", results)
    for year, r in results["years"].items():
        print(
            year,
            [list(round(x, 2) for x in m["per_100"].values()) for m in r["months"].values()],
            r.get("halfway"),
            r.get("error_days"),
        )
    print("Calendar supported", results["support"])
