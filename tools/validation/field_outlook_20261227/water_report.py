"""Build the companion water scorecard without changing the frozen Delta study."""
from pathlib import Path
from statistics import median
import argparse
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "forecast_horizons"))
import report  # noqa: E402

REGION = "sf-bay-delta"
MEASURES = [
    ("rivers", "water_temperature", "Water temperature · Sacramento and Feather rivers", "°C"),
    ("rivers", "discharge", "River flow · upstream of the Delta", "m³/s"),
    ("bay", "water_temperature", "Water temperature · San Francisco Bay", "°C"),
    ("bay", "salinity", "Salinity · San Francisco Bay", "PSU"),
    ("coast", "water_temperature", "Water temperature · offshore", "°C"),
]


def area(row):
    assert row[2] != "delta"
    return row[2] if row[2] in ("bay", "coast") else "rivers"


def comparator(rows):
    assert len({(r[3], r[4]) for r in rows}) == len(rows)
    return dict(ours=median(x[11] for x in rows), theirs=median(x[12] for x in rows),
                wins=sum(x[11] < x[12] for x in rows), ties=sum(x[11] == x[12] for x in rows),
                stations=len(rows), pairs=sum(x[8] for x in rows))


def render(data):
    assert data["end"] == json.loads((HERE.parent / "forecast_horizons/stations.json").read_bytes())["end"]
    raw, full = (data[k][REGION] for k in ("regions", "complete"))
    for rows in (raw, full):
        for row in rows:
            assert (area(row), row[5]) in {(s, q) for s, q, *_ in MEASURES}
            assert row[7] == {"water_temperature": "degC", "salinity": "psu", "discharge": "m3/s"}[row[5]]
            assert row[1] in ("model", "hold", "NOAA", "uncorrected")
            assert row[1] != "NOAA" or (area(row) == "bay" and row[0] <= 2)
            assert row[1] != "uncorrected" or (area(row) == "rivers" and row[5] == "water_temperature")
            if row[1] in ("NOAA", "uncorrected"):
                assert row[8] >= row[9] > 0 and all(math.isfinite(x) and x >= 0 for x in row[11:13])
        # The original report validates the shared 14-day comparison format.
        report.verify([r for r in rows if r[1] in ("model", "hold")], rows is full)
        if rows is full:
            report.verify([[r[0], "hold", *r[2:]] for r in rows if r[1] == "uncorrected"], True)
    series = []
    report.LABELS["water_temperature"] = ("Water temperature", "°C")
    for location, parameter, title, unit in MEASURES:
        def select(rows):
            return [x for x in rows if area(x) == location and x[5] == parameter]
        complete = bool(select(full))
        rows = select(full if complete else raw)
        group = report.measure(REGION, parameter, rows, complete)
        group.update(label=title, unit=unit, area=location)
        # NOAA is a short source comparison on all comparable forecasts, never
        # the two-week sample or an extrapolation past the native horizon.
        for day, d in enumerate(group["days"], 1):
            paired = [r for r in select(raw) if r[0] == day and r[1] == "NOAA"]
            if paired:
                d["NOAA"] = comparator(paired)
        series.append(group)
    return dict(cutoff=data["end"], regions={REGION: series})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--website", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = render(json.loads((HERE / "shared.json").read_bytes()))
    encoded = (json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode()
    paths = [HERE.parents[2] / "ui/src/ui/review/shared-days.json"]
    if args.website:
        paths.append(args.website / "site/sturgeon-shared-days.json")
    for path in paths:
        if args.check:
            assert path.read_bytes() == encoded, path
        else:
            path.write_bytes(encoded)
        print(path, len(encoded))
