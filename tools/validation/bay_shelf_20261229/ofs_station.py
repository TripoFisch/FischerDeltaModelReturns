"""Read a small subset of NOAA's nominal 09 UTC archived Bay forecasts.

The DAP2 decoder accepts exactly the seven requested locations and one
intervening row, with bounds checked before every XDR value is used.
"""

from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point
from shore import PROJ, geodata
from support_strait import dump, timestamp

from archive_shelf import DAYS, LEVELS, ST
from ofs_subset import DAP, inventory, listing, request

SELECT = "%5B0:1:7%5D"
CLOCK = "%5B0:10:480%5D"
QUERY = ",".join(
    [name + SELECT for name in ("name_station", "lon", "lat", "h")]
    + ["time" + CLOCK, "zeta" + CLOCK + SELECT]
)


def catalog(day):
    path = day[4:6] + "/nos.sfbofs.stations.forecast." + day + ".t09z.nc"
    _, rows = listing(day[4:6])
    if "model-sfbofs-files/2021/" + path not in rows:
        return None
    return path


def unpack(data, path):
    header, payload = data.split(b"\nData:\n", 1)
    text = header.decode("ascii")
    assert text.strip().endswith("} model-sfbofs-files/2021/" + path + ";")
    parts = re.findall(r"^\s*(String|Float32) (\w+)(.*?);", text, re.MULTILINE)
    assert parts == [("String", "name_station", "[station = 8]")] + [
        ("Float32", k, "[station = 8]") for k in ("lon", "lat", "h")
    ] + [
        ("Float32", "time", "[time = 49]"),
        ("Float32", "zeta", "[time = 49][station = 8]"),
    ]
    read = 0

    def size():
        nonlocal read
        n = struct.unpack_from(">I", payload, read)[0]
        read += 4
        return n

    def strings():
        nonlocal read
        actual = size()
        assert actual == 8
        out = []
        for _ in range(actual):
            n = size()
            assert 0 < n <= 20
            out.append(
                payload[read : read + n]
                .decode("ascii")
                .strip()
                .replace("-", "")
                .removeprefix("x")
            )
            read += 4 * ((n + 3) // 4)
        return out

    def numbers(n):
        nonlocal read
        n1, n2 = size(), size()
        assert n1 == n2 == n
        v = np.frombuffer(payload, ">f4", n, read).astype(float)
        read += 4 * n
        return v

    names = strings()
    loc = np.column_stack([numbers(8) for _ in range(3)])
    t = numbers(49)
    z = numbers(49 * 8).reshape(49, 8)
    assert read == len(payload) and all(names.count(k) == 1 for k in LEVELS)
    idx = [names.index(k) for k in LEVELS]
    return names, loc[idx], t, z[:, idx]


def acquire(day):
    path = catalog(day)
    if path is None:
        return {"withheld": "missing forecast identifier in month catalog"}, None
    url = DAP + path
    key = "tds-" + day + "-"
    das = request(key + "das", url + ".das", 125000)
    if not das:
        return {"withheld": "unavailable metadata"}, None
    text = das.decode("ascii")
    for field, terms in (
        ("time", ('units "days since 2013-01-01 00:00:00"', 'time_zone "UTC"')),
        (
            "zeta",
            (
                'units "meters"',
                'long_name "Water Surface Elevation"',
                'positive "up"',
                'standard_name "sea_surface_height_above_geoid"',
            ),
        ),
        ("lon", ('units "degrees_east"',)),
        ("lat", ('units "degrees_north"',)),
        ("h", ('positive "down"', 'units "meters"')),
        ("NC_GLOBAL", ('title "SFBOFS"',)),
    ):
        body = text.split("    " + field + " {", 1)[1].split("}", 1)[0]
        if not all(term in body for term in terms):
            return {"withheld": "metadata mismatch at " + field}, None
    raw = request(key + "water", url + ".dods?" + QUERY, 24000)
    if not raw:
        return {"withheld": "unavailable DAP2 subset"}, None
    names, loc, t, z = unpack(raw, path)
    # Read 0..48 nominal hours only, allowing binary32 day quantization.
    delta = (t * 86400 + timestamp("20130101")) - (
        timestamp(day) + 3600 * (9 + np.arange(49))
    )
    ulp = np.spacing(t.astype(np.float32)) * 86400.0
    assert np.all(abs(delta) <= ulp / 2 + 0.01) and np.all(np.diff(t) > 0)
    history = text.split('String history "')[1].split('"', 1)[0]
    return {
        "path": path,
        "station_order": names,
        "source_history": history,
        "maximum_time_error_s": float(abs(delta).max()),
        "half_time_quantum_s": float(ulp.max() / 2),
    }, (loc, z)


def support(loc, stations, wet):
    result = {}
    for key, (x, y, h) in zip(LEVELS, loc):
        lon = (x + 180) % 360 - 180
        origin = stations[key]["station"]
        p = Point(PROJ.transform(origin["lon"], origin["lat"]))
        q = Point(PROJ.transform(lon, y))
        path = LineString([p, q])
        dry = path.difference(wet).length
        result[key] = {
            "lon": lon,
            "lat": y,
            "reported_depth_m": h,
            "offset_m": path.length,
            "dry_m": dry,
            "off_water_m": q.distance(wet),
            "fully_wet": wet.covers(path),
            "candidate": bool(path.length <= 500 and 0 < h < 250),
        }
    return result


def main():
    info = json.loads(Path("support.json").read_bytes())["stations"]
    wet, _ = geodata()
    runs = {}
    allz = np.full((len(DAYS), 49, len(LEVELS)), np.nan)
    for i, d in enumerate(DAYS[:1] if "probe" in sys.argv else DAYS):
        record, data = acquire(d)
        if data is not None:
            loc, z = data
            record["geometry"] = support(loc, info, wet)
            for j, k in enumerate(LEVELS):
                if record["geometry"][k]["candidate"]:
                    allz[i, :, j] = np.where(abs(z[:, j]) < 8, z[:, j], np.nan)
            print(
                d, record["source_history"], record["maximum_time_error_s"], flush=True
            )
            if "probe" in sys.argv:
                print(record["geometry"])
        else:
            print(d, record, flush=True)
        runs[d] = record
    if "probe" not in sys.argv:
        receipt = inventory()
        dump(
            "ncei",
            {
                "cycles": runs,
                "sources": receipt,
                "budget_count": sum(v["bytes"] for v in receipt.values()),
            },
        )
        np.savez_compressed(ST / "ofs.npz", zeta=allz)


if __name__ == "__main__":
    main()
