"""Offline checks of native GFS clocks and geography. No weather observations here."""

import json
import math
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from fetch import DAYS, SEPT, SIX, UNITS, load, locations, request, stamp

STEPS = np.arange(9, 343, 3)
LABELS = {
    "temperature_2m": "air_temperature",
    "dew_point_2m": "dew_point",
    "wind_speed_10m": "wind_speed",
    "cloud_cover": "cloud_cover",
}


def wind(speed, direction):
    angle = np.deg2rad(direction)
    return -speed * np.sin(angle), -speed * np.cos(angle)


def distance_gate(u, hours, span):
    # Three 3-hourly forecasts, with half weights for the two endpoints.
    assert hours.min() >= 6 and span > 0
    displacement = (u[hours - 6] + 2 * u[hours - 3] + u[hours]) * 5400.0
    return np.clip(displacement / span, 0, 1)


def availability(folder, proof, init, issue):
    listing = folder / (init.strftime("%Y%m%d%H") + "-surface.xml")
    (evidence,) = [r for r in load(proof / "native.json") if r["issue"] == issue.isoformat()]
    assert stamp(listing) == evidence["native_receipt"]
    prefix = f"gfs.{init:%Y%m%d/%H}/atmos/gfs.t{init:%H}z.sfluxgrbf"
    entries = {
        x.findtext("{*}Key"): datetime.fromisoformat(x.findtext("{*}LastModified"))
        for x in ET.fromstring(listing.read_bytes()).findall("{*}Contents")
    }
    times = [
        entries[prefix + f"{h:03}" + tail] for h in range(3, 343, 3) for tail in (".grib2", ".grib2.idx")
    ]
    assert max(times) < issue and min(times) >= init
    return {
        "surface_digest": stamp(listing),
        "surface_objects": len(times),
        "latest_surface": max(times).isoformat(),
    }


def check_time(row, init):
    assert row["utc_offset_seconds"] == 0 and row["timezone"] in ("UTC", "GMT")
    assert row["hourly_units"] == dict(time="iso8601", **UNITS)
    assert row["hourly"]["time"] == [
        (init + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M") for h in range(343)
    ]
    fields = {k: np.array(row["hourly"][k], dtype=float) for k in UNITS}
    bounds = {
        "temperature_2m": (-60, 60),
        "dew_point_2m": (-75, 50),
        "cloud_cover": (0, 100),
        "wind_speed_10m": (0, 80),
        "wind_direction_10m": (0, 360),
    }
    for k, (lo, hi) in bounds.items():
        f = fields[k]
        assert len(f) == 343 and np.isfinite(f[3::3]).all() and lo <= min(f[3::3]) <= max(f[3::3]) <= hi
    return fields


def extract(day, prior, scratch):
    init, issue, record, url = request(day)
    sitefile = scratch / (day + "-gfs.json")
    proof = SEPT if day == "09-18" else SIX
    folder = prior / ("sky_extra" if day == "09-18" else "sky")
    meta = availability(folder, proof, init, issue)
    driver = folder / "driver.json"
    assert stamp(driver) == load(proof / "driver.json")["driver_sha256"]
    sky = load(driver)[day]
    assert sky["origin"] == int(issue.timestamp()) and sky["cycle"] == int(init.timestamp())
    assert len(sky["points"]) == 112
    assert [v["t"] for v in sky["points"]] == list(int(init.timestamp()) + STEPS * 3600)
    assert (
        issue.timestamp() < sky["points"][0]["t"] < sky["points"][-1]["t"] <= issue.timestamp() + 14 * 86400
    )
    arrays = {}
    xy = {}
    distances = {}
    loc = locations()
    for (s, (lon, lat)), answer in zip(loc.items(), load(sitefile), strict=True):
        arrays[s] = check_time(answer, init)
        x, y = answer["longitude"], answer["latitude"]
        assert abs(x - lon) < 0.07 and abs(y - lat) < 0.07
        xy[s] = (x, y)
        distances[s] = math.hypot((x - lon) * 87700, (y - lat) * 111000)
    assert xy["KSUU"] == xy["SFXC1"]
    for k in UNITS:
        np.testing.assert_array_equal(arrays["KSUU"][k][3::3], arrays["SFXC1"][k][3::3])
    for k, label in LABELS.items():
        scale = 100 if label == "cloud_cover" else 1
        np.testing.assert_array_equal(arrays["center"][k][STEPS] / scale, [p[label] for p in sky["points"]])
    if day != "09-18":
        (prev,) = [p for p in load(SIX / "sites.json")["sources"] if p["issue"] == issue.isoformat()]
        old = folder / (init.strftime("%Y%m%d%H") + "-sites.json")
        assert stamp(old) == prev["sha256"]
        for key, r in zip(("KSAC", "KSCK", "KSUU"), load(old), strict=True):
            for k in LABELS:
                np.testing.assert_array_equal(arrays[key][k][STEPS], np.asarray(r["hourly"][k])[STEPS])
        meta["prior_site_digest"] = stamp(old)
    u, v = wind(arrays["center"]["wind_speed_10m"], arrays["center"]["wind_direction_10m"])
    sample = []
    for row in load(proof / "components.json"):
        if row["issue"] != issue.isoformat():
            continue
        assert row["cycle"] == init.isoformat()
        h = row["h"]
        for code, series in (("UGRD", u), ("VGRD", v)):
            known = row["measurements"][code]
            f = folder / f"{init:%Y%m%d%H}-{h:03}-{code}.surface.grib"
            assert stamp(f) == known["sha256"] and known["unit"] == "[m/s]"
            error = float(series[h] - known["value"])
            assert abs(error) < 0.20, (day, code, error)
            sample.append({"h": h, "component": code, "error_ms": error})
    x, y = np.asarray(list(loc.values())[1:]).T
    span = 6371000 * math.cos(math.radians(float(y.mean()))) * math.radians(float(np.ptp(x)))
    a = distance_gate(u, STEPS, span)
    meta.update(
        issue=issue.isoformat(),
        cycle=init.isoformat(),
        url=url,
        requested=loc,
        served=xy,
        offset_m=distances,
        raw_digest=stamp(sitefile),
        driver_digest=stamp(driver),
        latest_noaa=record["last_noaa_receipt"],
        hours=112,
        first_h=record["first_lead_h"],
        last_h=record["last_lead_h"],
        wind_audit=sample,
        span_m=span,
        average_mix=float(a.mean()),
        zero=int(np.sum(a == 0)),
        full=int(np.sum(a == 1)),
    )
    return sky, arrays, a, meta


def proof(prior, scratch):
    records = {day: extract(day, prior, scratch)[-1] for day in DAYS}
    assert sum(len(row["wind_audit"]) for row in records.values()) == 8
    return records


if __name__ == "__main__":
    prior, scratch = map(Path, sys.argv[1:])
    checked = proof(prior, scratch)
    (scratch / "sources.json").write_text(json.dumps(checked, indent=2, allow_nan=False) + "\n")
    for day, r in checked.items():
        print(day, r["average_mix"], r["zero"], r["full"], r["wind_audit"])
