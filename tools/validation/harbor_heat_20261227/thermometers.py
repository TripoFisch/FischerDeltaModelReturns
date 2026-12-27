"""Screen three New York thermometers and compare daily habitat inputs on shared hours."""
import argparse
from collections import Counter
from datetime import date, timedelta
from itertools import combinations
from math import ceil, sqrt
from pathlib import Path
from statistics import fmean
import json
import sys

import numpy as np

from fdmr_plugins.biology import fishing

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "columbia_thermal_20261227"))
from intake_columbia import H, checked, coops, instant, read, save

SITES = {"8518750": "The Battery", "8519483": "Bergen Point West Reach", "8531680": "Sandy Hook"}
SEASONS = {"spring": (4, 5), "fall": (10, 11), "summer": (6, 7, 8, 9), "winter": (12, 1, 2, 3)}
PERIODS = {"earlier": (range(2010, 2020), 6), "later": (range(2021, 2026), 3)}
YEARS = range(2010, 2026)


def dates(year):
    d = date(year, 1, 1)
    while d.year == year:
        yield d.isoformat()
        d += timedelta(days=1)


def extract(site, year, obj, ref):
    series, removed = coops(obj, site, ref["url"])
    meta = obj.get("metadata")
    if meta:
        assert meta["id"] == site and meta["name"].lower() == SITES[site].lower()
    first = instant(f"{year}-01-01T00:00Z")
    end = instant(f"{year+1}-01-01T00:00Z")
    off = 0
    for item in obj.get("data", []):
        t = instant(item["t"] + "+00:00")
        assert first <= t < end
        off += int(t % H != 0)
    assert all(first <= t < end for t in series)
    hourly = {}
    for i, d in enumerate(dates(year)):
        hourly[d] = [series.get(first + (24 * i + j) * H) for j in range(24)]
    return hourly, dict(site=meta, valid=len(series), missing=(end - first) // H - len(series),
                        off_hour=off, filtered=removed)


def capture(folder):
    receipts = checked(folder, "fetch.jsonl")
    hourly, audit = {}, {}
    for site in SITES:
        hourly[site], audit[site] = {}, {}
        for year in YEARS:
            name = f"{site}-{year}.json"
            data, flags = extract(site, year, read(folder / name), receipts[name])
            hourly[site].update(data)
            audit[site][str(year)] = flags
    assert len(receipts) == len(SITES) * len(YEARS)
    return dict(receipts=receipts, counts=audit, hourly=hourly)


def paired(*days):
    assert all(len(d) == 24 for d in days)
    valid = [pair for pair in zip(*days) if all(x is not None for x in pair)]
    if len(valid) < 20:
        return None
    return [len(valid)] + [fmean(column) for column in zip(*valid)]


def agreement(rows, rule):
    if not rows:
        return dict(dates=0, ok=False)
    values = np.array(rows)
    deltas = sorted(float(x) for x in values[:, 1] - values[:, 2])
    factors = fishing.band_score(values[:, 1:], rule["temperature_bands"], True, "temperature_bands")
    diff = int(np.sum(factors[:, 0] != factors[:, 1]))
    n = len(rows)
    rmse = sqrt(fmean(x*x for x in deltas))
    return dict(dates=n, hours=int(values[:, 0].sum()), mean=round(fmean(deltas), 6),
                rmse=round(rmse, 6), p10=round(deltas[ceil(0.1 * n)-1], 6),
                p90=round(deltas[ceil(0.9 * n)-1], 6), different=diff,
                fraction=round(diff / n, 6), ok=rmse <= 0.5 and diff / n <= 0.05)


def summarize(series, selected, rule):
    support, groups = {}, {}
    pair = len(selected) == 2
    for season, months in SEASONS.items():
        years, values = {}, {}
        for year in YEARS:
            available, total = [], 0
            for d in dates(year):
                if int(d[5:7]) not in months:
                    continue
                total += 1
                match = paired(*(series[code][d] for code in selected))
                if match is not None:
                    available.append(match)
            years[str(year)] = dict(total=total, dates=len(available), ok=len(available) >= 0.8 * total)
            values[year] = available
        support[season] = years
        for name, (window, minimum) in PERIODS.items():
            qualified = [y for y in window if years[str(y)]["ok"]]
            g = dict(supported=len(qualified) >= minimum, years=qualified)
            if pair:
                g["overlap"] = agreement([row for y in window for row in values[y]], rule)
            groups[name + "-" + season] = g
    ok = all(g["supported"] for g in groups.values())
    output = dict(supported=ok, seasons=groups, coverage=support)
    if pair:
        output["interchangeable"] = ok and all(g["overlap"]["ok"] for g in groups.values())
    return output


def calculate(archive):
    rule = fishing.load(HERE.parents[2] / "regions/ny-harbor")["hudson_striped_bass"]
    data = archive["hourly"]
    return dict(sites={s: summarize(data, (s,), rule) for s in SITES},
                pairs={a + "-" + b: summarize(data, (a, b), rule) for a, b in combinations(SITES, 2)})


def save_archive(obj):
    """One record per day keeps hourly input evidence compact and reviewable."""
    file = HERE / "stations.json"
    if file.exists():
        assert read(file) == obj
        return
    lines = [json.dumps({k: obj[k] for k in ("receipts", "counts")}, indent=2)[:-2], ',\n  "hourly": {\n']
    for i, (site, data) in enumerate(obj["hourly"].items()):
        if i:
            lines.append(",\n")
        lines.append('    "' + site + '": {\n')
        lines.append(",\n".join('      "' + d + '": ' + json.dumps(v, allow_nan=False) for d, v in data.items()))
        lines.append("\n    }")
    lines.append("\n  }\n}\n")
    payload = "".join(lines).encode()
    assert json.loads(payload) == obj
    with file.open("xb") as f:
        f.write(payload)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    args = p.parse_args()
    if args.folder:
        save_archive(capture(args.folder))
    report = calculate(read(HERE / "stations.json"))
    save(HERE / "support.json", report)
    for name, site in report["sites"].items():
        print(name, site["supported"], [len(g["years"]) for g in site["seasons"].values()])
    for name, pair in report["pairs"].items():
        print(name, pair["supported"], pair["interchangeable"])
        for group, g in pair["seasons"].items():
            row = g["overlap"]
            print(group, len(g["years"]), [row.get(k) for k in ("dates", "rmse", "mean", "fraction")])
