"""Check individual native-grid forecasts and package only verified intervals."""

from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean
from hashlib import sha256
import math
import sys
import json

import numpy as np
import rasterio
from scipy.special import roots_legendre

from collect import DATES, HERE, SAMPLES, case, parents, extract, original

ROW, COL = 442, 2034
LAT = float(np.rad2deg(np.arcsin(roots_legendre(1536)[0][::-1][ROW])))


def read(path, cycle, h, expected):
    with rasterio.open(path) as grid:
        assert (
            grid.shape == (1536, 3072)
            and grid.count == 1
            and abs(grid.bounds.left) < 0.1
        )
        raw = grid.tags(1)
        assert int(raw["GRIB_REF_TIME"]) == cycle.timestamp()
        assert int(raw["GRIB_VALID_TIME"]) == cycle.timestamp() + 3600 * h
        assert raw["GRIB_ELEMENT"] == expected, raw["GRIB_ELEMENT"]
        unit = raw["GRIB_UNIT"]
        assert unit in ("[W/(m^2)]", "[W/m^2]", "[W/m²]", "[W/(m²)]"), unit
        sample = float(grid.read(1)[ROW, COL])
    assert math.isfinite(sample) and sample >= 0
    return sample, unit


def verify(tag, folder):
    _, issue, cycle = case(tag)
    listings, sources = parents(folder, tag)
    series, record = extract(folder, cycle)
    assert abs(record["latitude"] - LAT) < 1e-4
    assert record["longitude"] == 360 * COL / 3072 - 360
    run = int(cycle.timestamp())
    t0 = int(issue.timestamp())
    delta = (t0 - run) // 3600
    points = []
    for h in range(delta + 1, delta + 337):
        value = series[h]
        assert value is not None and math.isfinite(value) and 0 <= value <= 1500, (
            tag,
            h,
            value,
        )
        points.append(
            dict(from_s=run + (h - 1) * 3600, t=run + h * 3600, shortwave_wm2=value)
        )
    assert (
        len(points) == 336
        and points[0]["from_s"] == t0
        and points[-1]["t"] == t0 + 14 * 86400
    )
    checks = []
    for h in SAMPLES.get(tag, [18, 342]):
        source, raw = original(folder, cycle, sources, h)
        point, unit = read(source, cycle, h, "DSWRF")
        mean = fmean(series[h - 5 : h + 1])
        limit = max(5.0, 0.03 * point)
        ok = abs(mean - point) <= limit
        checks.append(
            dict(
                raw,
                unit=unit,
                start_h=h - 6,
                end_h=h,
                native_mean_wm2=point,
                extracted_mean_wm2=mean,
                difference_wm2=mean - point,
                limit_wm2=limit,
                passes=ok,
            )
        )
        print(tag, h, point, mean, mean - point, ok, flush=True)
    result = dict(origin=t0, cycle=run, points=points)
    summary = dict(
        origin=issue.isoformat(),
        cycle=cycle.isoformat(),
        metadata=listings,
        source=record,
        first_utc=issue.isoformat(),
        last_utc=datetime.fromtimestamp(points[-1]["t"], timezone.utc).isoformat(),
        intervals=len(points),
        native_hourly=120 - delta,
        native_three_hour=336 - (120 - delta),
        minimum_wm2=min(p["shortwave_wm2"] for p in points),
        maximum_wm2=max(p["shortwave_wm2"] for p in points),
        mj_m2_total=sum(p["shortwave_wm2"] for p in points) * 0.0036,
        checks=checks,
        passes=all(c["passes"] for c in checks),
    )
    return result, summary


def emit(target, data):
    if target.is_file():
        assert target.read_bytes() == data, target
    else:
        with target.open("xb") as output:
            output.write(data)


def package(folder):
    assert not folder.is_relative_to(HERE.parents[2])
    rows = {}
    coverage = {}
    for label in DATES:
        rows[label], coverage[label] = verify(label, folder)
    raw = (json.dumps(rows, indent=2, allow_nan=False) + "\n").encode()
    ok = all(item["passes"] for item in coverage.values())
    details = dict(
        driver_sha256=sha256(raw).hexdigest() if ok else None,
        grid="MTR/116,114",
        unit="W/m²",
        interval_seconds=3600,
        coverage=coverage,
    )
    report = (
        json.dumps(details, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    ).encode()
    if not ok:
        emit(HERE / "unsupported.json", report)
        raise ValueError("At least one NOAA check failed. No driver emitted.")
    emit(folder / "driver.json", raw)
    emit(HERE / "driver.json", report)
    print(details["driver_sha256"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions")
    package(Path(sys.argv[1]).resolve())
