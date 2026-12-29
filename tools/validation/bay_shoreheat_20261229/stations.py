"""Inventory and inputs for independent pier temperatures with an explicit seal."""

import json
import os
from collections import Counter
from contextlib import chdir
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import numpy as np

from pier_sources import TARGET, lock, raw, read, save, sha, start

SEASON = Path(os.environ["SEASONS"])
SEASONWORK = Path(os.environ["TEMPWORK"])
assert SEASON.name == "bay_seasons_20261229" and SEASONWORK.name == "seasons"
with chdir(SEASON), patch.dict(os.environ, {"ST": str(SEASONWORK)}):
    import day_archive
    import seasonal_clock
    import seasonal_inputs as donor
    import seasonal_models
    import seasonal_weather
assert donor.HERE == SEASONWORK
for obj in (seasonal_clock, donor, seasonal_weather, seasonal_models, day_archive):
    assert Path(obj.__file__).resolve().parent == SEASON
manifest = json.loads((SEASON / "sources.json").read_bytes())
for name, digest in manifest["evidence"].items():
    assert sha(SEASON / name) == digest, name

PIERS = tuple(TARGET)
CREEK = donor.SITES
YEARS = (2016, 2017)
DATES = donor.DATES
DATES_BY_YEAR = {y: [donor.origin(y, j) for j in (1, 2)] for y in YEARS}


def forecasters():
    with chdir(SEASON):
        first = donor.read("forcing")["cases"]
        other = donor.read("wednesday")["cases"]
    return first | other


def inventory(requests):
    stations = {}
    for r in requests:
        assert r["complete"] and r["site"] in TARGET
        payload = raw(r)
        assert "metadata" in payload and "data" in payload
        info = payload["metadata"]
        site = info["id"]
        assert site == r["site"]
        coords = tuple(float(info[k]) for k in ("lon", "lat"))
        assert np.linalg.norm(np.subtract(TARGET[site], coords)) <= 0.01, (site, coords)
        if site in stations:
            assert stations[site] == info
        stations[site] = info
    assert set(stations) == set(PIERS)
    return {
        s: [float(v["lon"]), float(v["lat"])] for s, v in stations.items()
    }, stations


def timed(records, site, year, opened):
    t0 = start(year)
    shape = 42 * 240
    flags = Counter()
    hits = np.zeros(shape, int)
    data = np.full((shape, 2), np.nan)
    data[:, 1] = 0.0
    blank = 0
    for req in records:
        if req["site"] != site or req["year"] != year:
            continue
        lo, hi = map(datetime.fromisoformat, (req["a"], req["b"]))
        body = raw(req)
        assert body["metadata"]["id"] == site
        for item in body["data"]:
            t = datetime.strptime(item["t"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
            secs = (t - t0).total_seconds()
            assert lo <= t < hi and secs % 360 == 0
            idx = int(secs // 360)
            hits[idx] += 1
            flag = str(item.get("f", "unknown")).replace(" ", "")
            flags[flag] += 1
            if item.get("v") is None or not str(item["v"]).strip():
                blank += 1
                continue
            code = flag == "0,0,0"
            val = float(item["v"]) if opened else 0.0
            if not np.isfinite(val):
                blank += 1
                continue
            data[idx] = val, float(code)
    data[hits > 1, 0] = np.nan
    stats = {
        "site": site,
        "year": year,
        "records": int(hits.sum()),
        "duplicates": int((hits > 1).sum()),
        "blanks": blank,
        "flags": dict(flags),
        "valid": int((np.isfinite(data[:, 0]) & (data[:, 1] == 1.0)).sum()),
        "gaps": int((hits == 0).sum()),
    }
    return data, stats


def temperatures(year, group):
    if group == "creek":
        with chdir(SEASON):
            raw_data = seasonal_clock.cases(year, True)
        return {s: r[0][:, [2, 3]] for s, r in raw_data.items()}
    assert group == "piers"
    read("development")
    rec = read("water")["records"]
    clock = read("clock")["series"][str(year)]
    out = {}
    for site in PIERS:
        out[site], info = timed(rec, site, year, True)
        assert info == clock[site]
    return out


def stations():
    records = read("water")["records"]
    assert len(records) == 8
    coords, info = inventory(records)
    for s in CREEK:
        coords[s] = donor.previous(s)
    series = {}
    for year in YEARS:
        series[year] = {}
        for s in PIERS:
            meta = timed(records, s, year, False)[1]
            series[year][s] = meta
            print(s, year, meta["records"], meta["valid"], meta["flags"])
    save(
        "clock.json",
        {
            "identity": lock("clock"),
            "positions": coords,
            "stations": info,
            "series": series,
        },
    )


def forecast():
    clock = read("clock")
    coords = clock["positions"]
    older = forecasters()
    records = {}
    for date in DATES:
        inputs = {s: {} for s in coords}
        parts = []
        for period in ("1-10", "10-16" if date[:4] == "2016" else "10-35"):
            old = date[:4] == "2016" or (date == DATES[2] and period == "1-10")
            locator = seasonal_weather.url if old else day_archive.source
            with chdir(SEASON):
                origin = donor.read("weather" if old else "additional")
                with patch.object(donor.air_points, "path", locator):
                    source, data = donor.air_points.field(date, period, coords, origin)
            assert source["modified_after"]
            parts.append(source)
            for j, h in enumerate(source["clock"]):
                if h > 336:
                    continue
                for s, bucket in inputs.items():
                    assert h not in bucket
                    bucket[h] = data[s][j].tolist()
        lead = sorted(inputs[PIERS[0]])
        assert (
            len(lead) == 96
            and min(lead) > 0
            and max(np.diff([0, *lead])) <= 6
            and lead[-1] == 336
        )
        series = {s: [inputs[s][h] for h in lead] for s in coords}
        for s in CREEK:
            assert older[date]["series"][s] == series[s]
        records[date] = {
            "lead_hours": lead,
            "supported": True,
            "series": series,
            "fields": parts,
        }
        print(date, len(lead), "source matches previous Slough temperatures")
    save(
        "forcing.json",
        {
            "identity": lock("forcing"),
            "cases": records,
            "stations": coords,
            "columns": ["bilinear", "nearest"],
        },
    )


if __name__ == "__main__":
    import sys

    {"clock": stations, "forcing": forecast}[sys.argv[1]]()
