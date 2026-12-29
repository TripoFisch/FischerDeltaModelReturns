"""Meter coverage only. Keep both April and December field values sealed through freeze."""

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

from seasonal_inputs import (
    CODE,
    PERIODS,
    SITES,
    TIME,
    N,
    begin,
    lock,
    meter_support,
    previous,
    put,
    read,
    sha,
    trial,
)
from seasonal_water import CACHE, address


def unpack(r, reveal):
    url, file = address(r["site"], r["year"], r["parameter"])
    assert r["file"] == file and r["url"] == url and r["parameter"] == CODE
    data = (CACHE / file).read_bytes()
    assert sha(data) == r["sha256"]
    z = json.loads(data)
    assert len(z["features"]) == r["rows"]
    start = begin(r["year"]).timestamp()
    expected = previous(r["site"])
    records = {}
    flags = Counter()
    coordinates, ids = set(), set()
    duplicates = []
    for feature in z["features"]:
        p = feature["properties"]
        assert (
            p["parameter_code"] == CODE
            and p["monitoring_location_id"] == "USGS-" + r["site"]
        )
        assert p["unit_of_measure"] == "degC"
        ts = datetime.fromisoformat(p["time"])
        assert ts.tzinfo is not None
        t = ts.timestamp() - start
        assert 0 <= t <= 3 * N * TIME
        j = int(np.floor(t / TIME + 0.5))
        if j >= 3 * N:
            continue
        off = t - j * TIME
        ids.add(p["time_series_id"])
        position = tuple(feature["geometry"]["coordinates"])
        assert np.linalg.norm(np.subtract(expected, position[:2])) <= 0.005
        coordinates.add(position)
        flag = p["approval_status"]
        qualifier = p.get("qualifier")
        flags[flag + " " + str(qualifier)] += 1
        if p.get("value") is None:
            continue
        if j in records:
            duplicates.append(j)
        number = float(p["value"]) if reveal else 0.0
        assert np.isfinite(number)
        records[j] = (
            t,
            off,
            number,
            flag == "Approved" and not qualifier,
            flag in ("Approved", "Provisional"),
        )
    excluded = set(duplicates)
    readings = np.full((3 * N, 5), np.nan)
    for j, v in records.items():
        if j not in excluded:
            readings[j] = v
    timing = [v[1] for v in records.values()]
    info = {
        "raw_n": r["rows"],
        "flags": dict(flags),
        "locations": [list(v) for v in sorted(coordinates)],
        "expected": expected,
        "series": sorted(ids),
        "units": r["codes"],
        "eligible": len(ids) == len(coordinates) == 1,
        "unique_bins": len(records) - len(excluded),
        "multiple_bins": len(excluded),
        "offset_range": [min(timing), max(timing)] if timing else [],
        "offset_histogram": dict(Counter(str(int(t)) for t in timing)),
    }
    return readings, info


def available(data, variant):
    history = meter_support.counts(meter_support.selected(data, variant))
    cases = {}
    for launch in (1, 2):
        x = trial.window(data, launch, variant)
        cases[str(launch)] = {k: v for k, v in x.support.items() if k != "scale"}
    return {"parts": history, "cases": cases}


def cases(year, reveal):
    assert year in PERIODS
    obs = {}
    water = read("water")
    for r in water["requests"]:
        if year == r["year"]:
            assert r["site"] in SITES and r["site"] not in obs
            y, check = unpack(r, reveal)
            support = {v: available(y, v) for v in ("primary", "inclusive", "raw")}
            if reveal:
                assert read("clock")["records"][str(year)][r["site"]] == {
                    "clock": check,
                    "support": support,
                }
            obs[r["site"]] = (y, {"clock": check, "support": support})
    assert set(obs) == set(SITES)
    return obs


def main():
    result = {"identity": lock("clock.sha256"), "records": {}}
    for year in PERIODS:
        result["records"][str(year)] = {}
        for site, (_, metadata) in cases(year, False).items():
            print(
                year,
                site,
                metadata["clock"]["eligible"],
                [v["n"] for v in metadata["support"]["primary"]["parts"]],
            )
            result["records"][str(year)][site] = metadata
    put(Path("clock.json"), result)


if __name__ == "__main__":
    main()
