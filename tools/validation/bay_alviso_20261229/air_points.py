"""Check NOAA retrospective control-member clocks and extract compact forcing only."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window

from fetch_gates import A8, SL, lock, put, sha
from get_weather import DATES, NAMES, path


def samples(band_file, lon, lat):
    # GDAL transform locates the corner of a cell. Interpolate from grid centers.
    x, y = (~band_file.transform) * (lon, lat)
    ix, iy = int(np.floor(x - 0.5)), int(np.floor(y - 0.5))
    dx, dy = x - (ix + 0.5), y - (iy + 0.5)
    weights = np.outer([1.0 - dy, dy], [1.0 - dx, dx])
    assert 0 <= dx < 1 and 0 <= dy < 1 and abs(np.sum(weights) - 1.0) < 1.0e-12
    near = tuple(np.subtract(band_file.index(lon, lat), (iy, ix)))
    cross = []
    for j in range(1, band_file.count + 1):
        field = band_file.read(j, window=Window(ix, iy, 2, 2), masked=True)
        assert not np.ma.getmaskarray(field).any() and field.shape == (2, 2)
        assert -10 < float(field.min()) <= float(field.max()) < 55.0
        cross.append([float((field * weights).sum()), float(field[near])])
    return np.array(cross), {
        "lonlat": [lon, lat],
        "row_col": [iy, ix],
        "nearest": list(map(int, near)),
        "weights": weights.tolist(),
    }


def field(date, period, coordinates, source):
    url, name, note = path(date, period)
    receipt = json.loads(note.read_bytes())
    assert receipt in source["files"] and receipt["identity"] == source["identity"]
    assert receipt["url"] == url and sha(name.read_bytes()) == receipt["sha256"]
    issue = int(datetime.strptime(date, "%Y%m%d%H").replace(tzinfo=UTC).timestamp())
    stamp = datetime.strptime(
        receipt["archive_modified"], "%a, %d %b %Y %H:%M:%S GMT"
    ).replace(tzinfo=UTC)
    metadata = {
        "file": name.name,
        "origin_epoch": issue,
        "modified_after": stamp.timestamp() > issue,
        "clock": [],
        "stations": {},
    }
    results = {}
    with rasterio.open(name) as g:
        assert g.crs.is_geographic and g.res[0] == g.res[1]
        assert g.res[0] in (0.25, 0.5)
        assert g.bounds.left < -122.1 and g.bounds.right > -121.8
        metadata.update(
            resolution=g.res[0],
            units="air temperature at 2 m, degrees Celsius",
            bands=g.count,
        )
        for b in range(1, g.count + 1):
            t = g.tags(b)
            assert t["GRIB_UNIT"] == "[C]" and t["GRIB_ELEMENT"] == "TMP"
            assert t["GRIB_SHORT_NAME"] == "2-HTGL" and int(t["GRIB_REF_TIME"]) == issue
            assert "Control_forecast" in t["GRIB_IDS"]
            dt = int(t["GRIB_FORECAST_SECONDS"])
            assert dt % 3600 == 0 and int(t["GRIB_VALID_TIME"]) == issue + dt
            metadata["clock"].append(dt // 3600)
        assert len(set(metadata["clock"])) == g.count
        for site, coords in coordinates.items():
            results[site], metadata["stations"][site] = samples(g, *coords)
    return metadata, results


def main():
    key = lock("forcing.sha256")
    source = json.loads(Path("weather.json").read_bytes())
    assert (
        source["identity"] == lock("weather.sha256")
        and source["bytes"] <= source["cap"]
    )
    clock = json.loads(Path("clock.json").read_bytes())
    assert clock["identity"] == lock("clock.sha256")
    receipt = {r["private"]: r for r in source["files"]}
    report = {
        "identity": key,
        "source": sha(Path("weather.json").read_bytes()),
        "class": "GEFSv12 retrospective control member. Not an archived operational forecast.",
        "columns": ["bilinear", "nearest"],
        "cases": {},
    }
    for date in DATES:
        job = report["cases"][date] = {"fields": [], "supported": False}
        coords = {
            s: clock["records"][s + "-00010"][date[:4]]["clock"]["locations"][0]
            for s in (SL, A8)
        }
        parts = {s: {} for s in coords}
        for period in NAMES:
            name = path(date, period)[1]
            if not receipt.get(name.name, {}).get("complete"):
                continue
            item, points = field(date, period, coords, source)
            job["fields"].append(item)
            for site, arr in points.items():
                for lead, pair in zip(item["clock"], arr, strict=True):
                    if lead <= 336 and lead not in parts[site]:
                        parts[site][lead] = pair.tolist()
        lead = sorted(parts[SL])
        assert lead == sorted(parts[A8])
        job["lead_hours"] = lead
        job["supported"] = bool(
            lead and max(np.diff([0, *lead])) <= 6 and max(lead) == 336
        )
        if not job["supported"]:
            continue
        job["series"] = {site: [z[h] for h in lead] for site, z in parts.items()}
        job["day10_step"] = (
            {site: (np.array(z[246]) - z[240]).tolist() for site, z in parts.items()}
            if 246 in lead and 240 in lead
            else {}
        )
        print(
            date,
            len(lead),
            [
                (item["resolution"], item["bands"], item["modified_after"])
                for item in job["fields"]
            ],
        )
    put(Path("forcing.json"), report)


if __name__ == "__main__":
    main()
