"""Reconstruct fixed availability before scoring. No parameter fit or forecast comparison."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import sys

from air_archive import H, LEADS, MONTHS, bounds, cycles, date, location, source_url

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "columbia_thermal_20261227"
sys.path.insert(0, str(PREVIOUS))
from intake_columbia import TARGET, checked, coops, read, save, utc
from longview_sources import extract_profile, hour_key
from longview import agency_hours, supported


def check_grib(tags, issue, lead):
    assert tags["GRIB_ELEMENT"] == "TMP" and tags["GRIB_SHORT_NAME"] == "2-HTGL"
    assert tags["GRIB_UNIT"] == "[C]" and int(tags["GRIB_PDS_PDTN"]) == 1
    assert int(tags["GRIB_REF_TIME"]) == issue and int(tags["GRIB_FORECAST_SECONDS"]) == lead * H
    assert int(tags["GRIB_VALID_TIME"]) == issue + lead * H
    p = list(map(int, tags["GRIB_PDS_TEMPLATE_ASSEMBLED_VALUES"].split()))
    assert p[:2] == [0, 0] and p[7:12] == [1, lead, 103, 0, 2] and p[-3:] == [1, 0, 30]
    assert "CENTER=7(" in tags["GRIB_IDS"] and "TYPE=3(" in tags["GRIB_IDS"]


def sample_grid(grid, lat, lon):
    """Two rows from north to south, two columns from west to east."""
    u, v = (lon + 123) * 2, (46.5 - lat) * 2
    assert 0 <= u <= 1 and 0 <= v <= 1 and all(-80 <= x <= 60 for row in grid for x in row)
    a, b = grid
    return (1 - v) * ((1 - u) * a[0] + u * a[1]) + v * ((1 - u) * b[0] + u * b[1])


def air(folder, origin, station):
    from rasterio.io import MemoryFile
    from rasterio.windows import Window

    issue = origin - 15 * H
    receipt = []
    values = []
    for lead in LEADS:
        root = location(folder, origin, lead)
        if not (root / "receipt.json").exists():
            continue
        row = read(root / "receipt.json")
        assert row["lead"] == lead and row["url"] == source_url(issue, "c00", lead)
        data = (root / "temperature.grib2").read_bytes()
        index = (root / "index.idx").read_bytes()
        start, stop = bounds(index, issue, lead)
        assert [start, stop] == row["range"] and len(data) == stop - start
        assert (
            data[:4] == b"GRIB"
            and data[7] == 2
            and data[-4:] == b"7777"
            and int.from_bytes(data[8:16], "big") == len(data)
        )
        for kind, blob in [("index", index), ("field", data)]:
            assert row[kind]["sha256"] == sha256(blob).hexdigest()
            assert issue <= row[kind]["modified"] <= row[kind]["retrieved"]
        receipt.append(
            [
                lead,
                start,
                stop,
                *[row[k][key] for k in ("index", "field") for key in ("modified", "retrieved", "sha256")],
            ]
        )
        if max(row["index"]["modified"], row["field"]["modified"]) > origin:
            continue
        with MemoryFile(data) as mem, mem.open() as ds:
            assert ds.shape == (361, 720) and ds.count == 1 and ds.crs.is_geographic
            assert tuple(ds.transform)[:6] == (0.5, 0.0, -180.25, 0.0, -0.5, 90.25)
            check_grib(ds.tags(1), issue, lead)
            assert tuple(ds.xy(87, 114)) == (-123.0, 46.5)
            assert tuple(ds.xy(88, 115)) == (-122.5, 46.0)
            cells = ds.read(1, window=Window(114, 87, 2, 2), masked=True)
            assert cells.count() == 4
            values.append(
                [issue + lead * H, round(sample_grid(cells.tolist(), station["lat"], station["lon"]), 5)]
            )
    ready = max(max(row[3], row[6]) for row in receipt) if receipt else None
    complete = len(values) == len(LEADS)
    return dict(
        issue=issue,
        ready=ready,
        complete=complete,
        receipts=receipt,
        template=source_url(issue, "c00", 6).removesuffix("006") + "{lead:03d}",
        series=values if complete else [],
    )


def months(month):
    for year in range(2016, 2027):
        if month in (3, 5):
            yield year, "", f"water-{year}{month:02d}.json"
        elif month == 7:
            yield year, "changes", f"{year}-early.json"
            yield year, "extra", f"{TARGET}-{year}-summer.json"
        elif month == 10:
            yield year, "changes", f"{year}-late.json"
        else:
            raise ValueError(month)


def thermometer(folder, previous, archives, mo):
    obs = {}
    calendar = defaultdict(list)
    receipts = {}
    for year, subset, name in months(mo):
        root = previous / subset if subset else folder
        ref = archives[subset][name]
        receipts[name] = ref
        data, _ = coops(read(root / name), TARGET, ref["url"])
        start = datetime(year, mo, 1, tzinfo=timezone.utc).timestamp()
        for t, x in data.items():
            if not start - 96 * H <= t < start + 27 * 24 * H:
                continue
            assert utc(t).startswith(str(year))
            if year == 2026:
                assert t not in obs
                obs[t] = x
            else:
                calendar[hour_key(t)].append(x)
    assert all(0 < len(v) <= 10 for v in calendar.values())
    return dict(
        receipts=receipts,
        hourly=sorted([t, x] for t, x in obs.items()),
        calendar={k: [len(v), fmean(v)] for k, v in calendar.items()},
    )


def coverage(origin, profile, temps, weather):
    forecast, hours = agency_hours(profile)
    targets = [origin + j * H for j in range(1, 337)]
    daily = [sum(t in temps for t in targets[i : i + 24]) for i in range(0, 336, 24)]
    matched, eligible = [], []
    for d in range(3):
        day = [t for t in hours if origin + d * 24 * H < t <= origin + (d + 1) * 24 * H]
        matched.append(sum(t in forecast and t in temps for t in day))
        eligible.append(len(day))
    full = weather["complete"] and supported(daily, [24] * 14)
    return dict(
        observed=daily,
        eligible=eligible,
        matched=matched,
        weather=weather["complete"],
        full=full,
        official=full and supported(matched, eligible),
    )


def collect(folder, previous):
    earlier = read(PREVIOUS / "inventory.json")
    station = earlier["coops"][TARGET]
    assert (station["lat"], station["lon"]) == (46.1061, -122.9542)
    archives = {"": checked(folder, "fetch.jsonl")}
    for sub in ("changes", "extra"):
        archives[sub] = checked(previous / sub, "fetch.jsonl")
    data = {str(m): thermometer(folder, previous, archives, m) for m in MONTHS}
    runs = []
    for origin in cycles():
        name = f"sscofs-{date(origin)}.nc"
        ref = archives[""].get(name)
        agency = (
            extract_profile(folder / name, origin, ref, earlier)
            if ref
            else dict(cycle=origin, unavailable=True)
        )
        weather = air(folder, origin, station)
        month = str(datetime.fromtimestamp(origin, timezone.utc).month)
        counts = coverage(origin, agency, dict(data[month]["hourly"]), weather)
        print(utc(origin), counts, flush=True)
        runs.append(dict(origin=origin, month=month, sscofs=agency, receipt=ref, gefs=weather, counts=counts))
    gates = {
        k: [m for m in data if sum(r["counts"][k] for r in runs if r["month"] == m) >= 2]
        for k in ("full", "official")
    }
    return dict(
        months=data,
        runs=runs,
        gates=gates,
        receipt_columns=[
            "lead",
            "start",
            "stop",
            "idx_modified",
            "idx_retrieved",
            "idx_sha256",
            "grib_modified",
            "grib_retrieved",
            "grib_sha256",
        ],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("previous", type=Path)
    a = p.parse_args()
    inputs = collect(a.folder, a.previous)
    save(HERE / "inputs.json", inputs)
    print(inputs["gates"])
