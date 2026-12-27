"""Audit public station receipts and render one compact visitor table per measure."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
VIEW = HERE.parents[2] / "ui/src/ui/review/forecast-days.json"
LABELS = {
    "discharge": ("River flow", "m³/s"),
    "flow": ("Downstream flow", "m³/s"),
    "change": ("One-hour level change at coastal proxies", "cm"),
    "level": ("Water level at the boundary", "cm"),
    "salinity": ("Salinity", "PSU"),
    "specific_conductance": ("Conductivity", "µS/cm"),
}
RIVERS = {
    "columbia": "Willamette at Newberg", "ny-harbor": "Passaic",
    "puget-sound": "Green River", "sf-bay-delta": "Delta",
    "rhine-meuse": "Rhine and Meuse branches",
}


def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).date().isoformat()


def verify(series, full):
    identifiers = set()
    by_site = defaultdict(dict)
    for row in series:
        day, test, reach, source, site, param, field, unit, n, unique, dates, error, other, *extra = row
        assert 1 <= day <= 14 and 0 < unique <= n and 0 < dates <= n
        assert (source, param) != ("ispra", "discharge")
        assert test != "DSM2" or reach == "delta"
        assert test in {"model", "DSM2", "hold"}
        assert (test == "model") == (other is None)
        assert all(x >= 0 and math.isfinite(x) for x in (error, other or 0))
        identifier = (day, test, source, site, param)
        assert identifier not in identifiers
        identifiers.add(identifier)
        if full:
            lo, hi, details = extra
            assert (dates < 5 and lo is hi is None) or (dates >= 5 and lo <= hi)
            assert dates == len(details) == len({iso(x[0]) for x in details})
            assert n == sum(x[1] for x in details)
            for i, value in ((2, error), (3, other)):
                if value is not None:
                    assert math.isclose(value, math.sqrt(sum(x[1] * x[i] ** 2 for x in details) / n))
            by_site[identifier[1:]][day] = tuple(x[0] for x in details)
    for support in by_site.values():
        assert set(support) == set(range(1, 15)) and len(set(support.values())) == 1


def measure(slug, parameter, series, full):
    label, unit = LABELS[parameter]
    if parameter == "discharge":
        label += " · " + RIVERS[slug]
    chosen = [x for x in series if x[5] == parameter]
    assert len({x[7] for x in chosen}) == 1
    days = []
    for day in range(1, 15):
        group = [x for x in chosen if x[0] == day]
        current = [x for x in group if x[1] == "model"]
        if not current:
            assert not group
            days.append(None)
            continue
        info = dict(error=median(x[11] for x in current), stations=len(current),
                    pairs=sum(x[8] for x in current), targets=sum(x[9] for x in current),
                    minDates=min(x[10] for x in current), maxDates=max(x[10] for x in current))
        for key in ("DSM2", "hold"):
            matched = [x for x in group if x[1] == key]
            if matched:
                info[key] = dict(ours=median(x[11] for x in matched), theirs=median(x[12] for x in matched),
                                 wins=sum(x[11] < x[12] for x in matched),
                                 ties=sum(x[11] == x[12] for x in matched), stations=len(matched))
        days.append(info)
    # Preserve individual errors and signed historical ranges for inspection.
    sites = defaultdict(list)
    dates = set()
    if full:
        for x in sorted(chosen, key=lambda row: row[0]):
            if x[1] == "model":
                assert x[0] == len(sites[x[4]]) + 1
                sites[x[4]].append([x[8], x[11], x[13], x[14]])
                dates.update(iso(detail[0]) for detail in x[15])
    return dict(parameter=parameter, label=label, unit=unit, complete=full,
                days=days, sites=dict(sites), dates=sorted(dates))


def render(source):
    assert len(source["regions"]) == 9
    out = {}
    for slug, rows in source["regions"].items():
        complete = source["complete"][slug]
        verify(rows, False)
        verify(complete, True)
        assembled = []
        for parameter in sorted({r[5] for r in rows}):
            full = any(row[5] == parameter and row[1] == "model" for row in complete)
            assembled.append(measure(slug, parameter, complete if full else rows, full))
        out[slug] = assembled
    return dict(cutoff=source["end"], regions=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--website", type=Path, help="Optional tripofischwebpage checkout")
    args = parser.parse_args()
    result = render(json.loads((HERE / "stations.json").read_bytes()))
    text = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n"
    targets = [VIEW]
    if args.website:
        targets.append(args.website / "site/sturgeon-forecast-days.json")
    for path in targets:
        if args.check:
            assert text == path.read_text(encoding="utf8"), path
        else:
            path.write_bytes(text.encode())
        print(path, len(text))
