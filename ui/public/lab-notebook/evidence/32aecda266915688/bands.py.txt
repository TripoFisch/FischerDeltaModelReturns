"""Combine counts and squared errors without mixing gauges, units or starts."""
from collections import defaultdict
from pathlib import Path
import argparse
import json
import math

HERE = Path(__file__).resolve().parent
BANDS = [(1, 1), (2, 5), (6, 10), (11, 14)]


def errors(samples):
    count = sum(n for n, _, _ in samples)
    return [math.sqrt(math.fsum(x[0] * x[k]**2 for x in samples) / count) for k in (1, 2)]


def station(rows):
    days = {r[0]: {t: (n, a, b) for t, n, a, b in r[-1]} for r in rows}
    dates = set(days[1])
    assert len(rows) == len(days) == 14 and dates
    assert all(set(days[d]) == dates for d in range(1, 15))
    summary = []
    for lo, hi in BANDS:
        samples = {t: [days[d][t] for d in range(lo, hi + 1)] for t in sorted(dates)}
        total = [x for group in samples.values() for x in group]
        a, b = errors(total)
        squares = [math.fsum(n * e**2 for n, e, _ in group) for group in samples.values()]
        summary.append(dict(days=[lo, hi], pairs=sum(n for n, _, _ in total), dates=len(dates),
                            published=a, held=b,
                            lower=sum(x < y for x, y in map(errors, samples.values())),
                            tied=sum(x == y for x, y in map(errors, samples.values())),
                            worse_than_day_one=sum(errors(group)[0] > days[1][t][1] for t, group in samples.items()),
                            largest_share=max(squares) / sum(squares) if sum(squares) else None))
    return summary


def run(source):
    result = {}
    for region, group in source["complete"].items():
        sites = defaultdict(list)
        for row in group:
            if row[1] == "hold" and row[5] == "discharge":
                assert row[7] == "m3/s"
                sites["/".join(row[2:5])].append(row)
        if sites:
            result[region] = {key: station(rows) for key, rows in sorted(sites.items())}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = run(json.loads((HERE.parent / "forecast_horizons/stations.json").read_bytes()))
    for stations in rows.values():
        for site, bands in stations.items():
            last = bands[-1]
            print(site, *(f"{d['published']:.3f}/{d['held']:.3f}" for d in bands),
                  f"{last['worse_than_day_one']}/{last['dates']}", f"{last['largest_share']:.1%}")
    text = json.dumps(rows, indent=2, sort_keys=True, allow_nan=False) + "\n"
    path = HERE / "river-bands.json"
    if args.check:
        assert path.read_bytes() == text.encode()
    else:
        path.write_bytes(text.encode())
