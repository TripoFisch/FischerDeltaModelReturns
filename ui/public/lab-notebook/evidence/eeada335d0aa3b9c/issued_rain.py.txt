"""Archive availability and exact same-day daily comparisons."""

import csv
import io
from datetime import UTC, datetime, timedelta
from zipfile import ZipFile

import numpy as np
from fdmr_adapters.gefs import apcp_range
from rasterio.io import MemoryFile
from rasterio.windows import Window

from archive_rain import IDS, iso, published
from gauges_rain import CFS, loc, read


def native(day, group, kind):
    item = read("cnrfc-" + group)[day + "-" + kind]
    issue = iso(day)
    if item["status"] != 200 or item.get("missing_ids"):
        return None, {"status": "unavailable"}
    source = datetime.fromtimestamp(published(item), UTC)
    offset = (source - issue).total_seconds() / 3600
    if not 0 < offset < 20:
        return None, {"status": "not published in time", "offset": offset}
    with ZipFile(loc(item)) as z:
        key = z.namelist()[0]
        assert day + "12" in key and "UpperSacramento" in key
        with (
            z.open(key) as raw,
            io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as f,
        ):
            stream = csv.reader(f)
            names, products = next(stream), next(stream)
            assert names[0] == "GMT" and len(names) == len(products)
            cols = np.array(
                [
                    [
                        i
                        for i, (p, t) in enumerate(zip(names, products))
                        if p == pt and t == "QINE"
                    ]
                    for pt in IDS.values()
                ]
            )
            n = cols.shape[1]
            assert n >= 2 if kind == "hefs" else n == 1
            values = np.full((356, 4, n), np.nan)
            times = set()
            for row in stream:
                t = datetime.fromisoformat(row[0]).replace(tzinfo=UTC)
                h = (t - issue).total_seconds() / 3600
                assert h == int(h) and t not in times and len(row) == len(names)
                times.add(t)
                if 0 <= h < 356:
                    data = [row[i].strip() for i in cols.ravel()]
                    values[int(h)] = np.array(
                        [
                            np.nan
                            if v in ("", "NA", "N/A", "M")
                            else float(v) * 1000 * CFS
                            for v in data
                        ]
                    ).reshape(4, n)
    assert not np.any(values < 0)
    daily = values[20:].reshape(14, 24, 4, n).mean(1)
    valid = np.isfinite(daily).all(2)
    meta = {
        "native_members": n,
        "published_hours": offset,
        "native_valid_end": max(times).isoformat(),
        "origin": (issue + timedelta(hours=20)).isoformat(),
        "supported_days_by_point": valid.sum(0).tolist(),
        "status": "ok",
    }
    return values, meta


def weather(day, group):
    item = read("weather-" + group)[day]
    issue = int(iso(day).timestamp())
    if len(item) != 60:
        return None, {"status": "short GEFS issue"}
    grid = read("basins")["gauges"]
    cells = [grid[s] for s in list(IDS)[:3]]
    assert all(c["eligible"] for c in cells)
    allcells = {tuple(pair[:2]) for c in cells for pair in c["weights"]}
    center = [tuple(round(2 * v) / 2 for v in c["centroid"]) for c in cells]
    latest = 0
    arrays = []

    for lead in range(6, 361, 6):
        q = item[str(lead)]
        if q.get("field", {}).get("status") != 206:
            return None, {"status": "missing GEFS field"}
        begin, end, entry = apcp_range(loc(q["index"]).read_bytes())
        assert [begin, end] == q["span"] and entry == q["entry"]
        assert (
            f":d={day}12:APCP:surface:{lead - 6}-{lead} hour acc fcst:ENS=low-res ctl"
            in entry
        )
        for k in ["index", "field"]:
            elapsed = (published(q[k]) - issue) / 3600
            if not 0 < elapsed < 20:
                return None, {"status": "late source", "hours": elapsed}
            latest = max(latest, elapsed)
        raw = loc(q["field"]).read_bytes()
        assert raw[:4] == b"GRIB" and raw[-4:] == b"7777" and len(raw) == end - begin
        with MemoryFile(raw) as m, m.open() as g:
            tags = g.tags(1)
            assert g.count == 1 and tags["GRIB_SHORT_NAME"] == "0-SFC"
            assert (
                tags["GRIB_ELEMENT"] == "APCP06" and tags["GRIB_UNIT"] == "[kg/(m^2)]"
            )
            assert (
                int(tags["GRIB_REF_TIME"]) == issue
                and int(tags["GRIB_VALID_TIME"]) == issue + lead * 3600
            )
            assert tags["GRIB_FORECAST_SECONDS"] == str((lead - 6) * 3600)
            assert g.shape == (361, 720) and g.res == (0.5, 0.5)
            start = g.index(-125, 43)
            native = g.read(1, window=Window(start[1], start[0], 14, 12))
            samples = {}
            for x, y in allcells.union(center):
                i, j = g.index(x, y)
                assert g.xy(i, j) == (x, y)
                r = float(native[i - start[0], j - start[1]])
                assert 0 <= r < 1500
                samples[(x, y)] = r
            arrays.append(
                [
                    [
                        sum(samples[(x, y)] * w for x, y, w in c["weights"])
                        for c in cells
                    ],
                    [samples[p] for p in center],
                ]
            )
    hourly = np.repeat(np.array(arrays) / 6, 6, axis=0)
    # Input for the first, incomplete water day covers +0 to +20 h only.
    days = np.vstack(
        (hourly[:20].sum(0)[None], hourly[20:356].reshape(14, 24, 2, 3).sum(1))
    )
    assert np.allclose(days.sum(0), hourly[:356].sum(0))
    meta = {
        "status": "ok",
        "latest_source_offset_h": latest,
        "rain_mm_through_356": days.sum(0).tolist(),
        "centroid_grid": center,
    }
    return (days, hourly[:356, 0]), meta
