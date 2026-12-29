"""Independent station coverage and weather-clock eligibility, no error scoring."""

from __future__ import annotations

import json

import numpy as np
from rasterio.io import MemoryFile
from support_strait import dump, number, timestamp

from archive_shelf import (
    BAR,
    COAST,
    DAYS,
    LEADS,
    LEVELS,
    RAW,
    SITES,
    ST,
    WX,
    H,
    bounds,
    sha,
)

DURATION = 59 * 24
TRAIN_END = timestamp("20201228")


def read(key):
    path = RAW / key
    receipt = json.loads((RAW / (key + ".stamp")).read_bytes())
    data = path.read_bytes()
    assert sha(data) == receipt["sha256"]
    return json.loads(data)


def station_inputs():
    t = np.arange(timestamp("20200101"), timestamp("20211020"), H)
    cut = np.searchsorted(t, TRAIN_END)
    assert cut == 362 * 24
    rows = np.full((len(t), len(SITES)), np.nan)
    external = np.full_like(rows, np.nan)
    scatter = np.full_like(rows, np.nan)
    flagged = np.full_like(rows, -1, dtype=np.int16)
    report = {}
    for j, s in enumerate(SITES):
        data = {}
        meta = None
        for label in ("training", "later", "tide"):
            lower, upper = (0, cut) if label == "training" else (cut, len(t))
            key = s + "-" + label
            if not (RAW / key).is_file():
                data[label] = {"absent": True}
                continue
            doc = read(key)
            if label != "tide":
                m = doc["metadata"]
                assert m["id"] == s
                info = {
                    "name": m["name"],
                    "lat": float(m["lat"]),
                    "lon": float(m["lon"]),
                }
                if meta:
                    assert max(abs(meta[k] - info[k]) for k in ("lat", "lon")) < 0.01
                meta = info
            raw = doc["predictions" if label == "tide" else "data"]
            stamps = np.array([timestamp(r["t"]) for r in raw], dtype=np.int64)
            assert np.all(np.diff(stamps) > 0)
            i = np.searchsorted(t, stamps)
            assert np.all((i >= lower) & (i < upper)) and np.array_equal(t[i], stamps)
            v = np.array([number(r["v"]) for r in raw])
            details = {
                "rows": len(raw),
                "finite": int(np.isfinite(v).sum()),
                "expected": upper - lower,
            }
            if label == "tide":
                external[i, j] = v
            else:
                rows[i, j] = v
                scatter[i, j] = [number(r["s"]) for r in raw]
                flagged[i, j] = [int(r["f"] != "0,0") for r in raw]
                ok = (flagged[i, j] == 0) & np.isfinite(v)
                details["usable"] = int(ok.sum())
                details["flags"] = sorted({r["f"] for r in raw})
                spread = scatter[i[ok], j]
                details["median_scatter_m"] = (
                    float(np.nanmedian(spread)) if np.isfinite(spread).any() else None
                )
            data[label] = details
        report[s] = {"station": meta, "support": data}
    return {
        "t": t,
        "raw": rows,
        "obs": np.where(flagged == 0, rows, np.nan),
        "flags": flagged,
        "scatter": scatter,
        "published": external,
    }, report


def pressure_history(day, station):
    # Each value is the mean of accepted six-minute reports in the trailing
    # hour. Support is evaluated separately for the one- and five-hour cutoff.
    key = day + "-" + station
    result = np.full(76, np.nan)
    if not (RAW / key).exists():
        return result
    d = read(key)
    assert d["metadata"]["id"] == station
    t = timestamp(day) + 9 * H
    groups = [[] for _ in result]
    seen = set()
    for row in d["data"]:
        clock = timestamp(row["t"])
        assert clock not in seen and t - 77 * H < clock <= t - H
        seen.add(clock)
        if row["f"] == "0,0,0" and np.isfinite(v := number(row["v"])):
            assert 850 < v < 1100
            groups[76 - (t - clock) // H].append(v * 100)
    for j, values in enumerate(groups):
        if len(values) >= 8:
            result[j] = np.mean(values)
    return result


def decode(day, lead, pts):
    raw, last = bounds(day, lead)
    cycle = timestamp(day)
    with MemoryFile(raw) as mem, mem.open() as g:
        meta = g.tags(1)
        assert g.count == 1 and meta["GRIB_ELEMENT"] == "PRMSL"
        assert meta["GRIB_UNIT"] == "[Pa]"
        assert int(meta["GRIB_REF_TIME"].split()[0]) == cycle
        assert int(meta["GRIB_VALID_TIME"].split()[0]) == cycle + lead * H
        grid = []
        for x, y in pts:
            lon = x + 360 if g.bounds.left >= -1 else x
            assert np.allclose(g.xy(*g.index(lon, y)), (lon, y))
            grid.append((lon, y))
        data = np.array(list(g.sample(grid)))[:, 0]
        assert np.isfinite(data).all() and all(85000 < v < 110000 for v in data)
    return data, last


def eligible(series):
    finite = np.isfinite(series)
    return (
        (finite.sum(axis=0) >= 0.85 * DURATION)
        & (finite[-72:].sum(axis=0) >= 58)
        & (finite[-25:].sum(axis=0) >= 20)
    )


def weather(stations):
    # Nearest forecast longitude at or west of the coastal station.
    coords = [(-123.0, 38.0)]
    for site in COAST:
        info = stations[site]["station"]
        coords.append((np.floor(info["lon"] * 2) / 2, np.round(info["lat"] * 2) / 2))
    pressure = np.full((len(DAYS), len(LEADS), len(BAR)), np.nan)
    prior = np.full((len(DAYS), 76, len(BAR)), np.nan)
    issues = {}
    for i, d in enumerate(DAYS):
        issue = timestamp(d) + 9 * H
        for j, site in enumerate(BAR):
            prior[i, :, j] = pressure_history(d, site)
        last = []
        valid = []
        for j, h in enumerate(LEADS):
            if not (WX / f"{d}-{h}-p").exists():
                continue
            field, clock = decode(d, h, coords)
            last.append(clock)
            if clock <= issue:
                pressure[i, j] = field
                valid.append(h)
        issues[d] = {
            "supported": valid,
            "present": len(last),
            "latest_offset_minutes": (max(last) - issue) / 60 if last else None,
            "usable_earlier": np.isfinite(prior[i, -72:]).sum(0).tolist(),
            "usable_earlier_delay5": np.isfinite(prior[i, :72]).sum(0).tolist(),
        }
    return {"press": pressure, "prior": prior}, {
        "order": BAR,
        "cells": coords,
        "reports": issues,
    }


def inventory():
    result = {}
    for folder in (RAW, WX):
        for f in sorted(folder.iterdir()):
            if f.suffix in (".missing", ".stamp"):
                obj = json.loads(f.read_bytes())
                if f.suffix == ".stamp":
                    assert sha((folder / obj["name"]).read_bytes()) == obj["sha256"]
                result[f.name] = obj
    return result


def main():
    base, sites = station_inputs()
    met, clocks = weather(sites)
    start = np.array([timestamp(day) + 9 * H for day in DAYS])
    j = np.searchsorted(base["t"], start)
    assert np.array_equal(base["t"][j], start)
    assert start[-1] + 336 * H < timestamp("20211020")
    for key, k in zip(SITES, range(len(SITES))):
        sites[key]["ready"] = [
            bool(eligible(base["obs"][i - DURATION : i])[k]) for i in j
        ]
        sites[key]["target_coverage"] = [
            int(np.isfinite(base["obs"][i + 1 : i + 337, k]).sum()) for i in j
        ]
    dump(
        "support",
        {
            "stations": sites,
            "weather": clocks,
            "positions": SITES,
            "bay": LEVELS,
            "days": DAYS,
        },
    )
    dump("sources", inventory())
    np.savez_compressed(ST / "inputs.npz", origin=start, **base, **met)
    print(
        len(SITES),
        "stations",
        len(DAYS),
        "launches",
        np.isfinite(met["press"]).all((1, 2)).sum(),
        "weather-ready",
    )
    print(
        {
            k: [sites[k]["support"]["training"].get("usable"), sum(sites[k]["ready"])]
            for k in SITES
        }
    )


if __name__ == "__main__":
    main()
