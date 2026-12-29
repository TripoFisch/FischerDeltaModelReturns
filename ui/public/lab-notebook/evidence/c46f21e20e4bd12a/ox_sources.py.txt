"""Decode paired thermometry and dissolved oxygen, retaining clock and flag tests."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import numpy as np
from prepare_spawn import times, weather
from source_hours import H, clock, measure, stamp

from ox_map import PREVIOUS, SITES, digest, read

STORE = Path(os.environ["OFRAW"])
SCENARIOS = (
    "main",
    "civil",
    "embargo",
    "cold",
    "hot",
    "plus",
    "minus",
    "pressure97",
    "pressure103",
)


def archived(year):
    assert year in (2024, 2026)
    return {
        k: r
        for k, r in read(f"support-{year}", PREVIOUS)["receipts"].items()
        if k.endswith("-e")
    }


def cache(year):
    paths = {}
    for name, r in archived(year).items():
        p = STORE / (name + ".bin")
        assert p.stat().st_size == r["bytes"] and digest(p) == r["sha256"]
        paths[name] = p
    assert len(paths) == 3
    return paths


def source(y, civil=False):
    t = clock(y)[: 80 * 24]
    result = {}
    for p in cache(y).values():
        for row in json.loads(p.read_bytes()):
            s = row["stationId"]
            if s not in SITES:
                continue
            n = row["SENSOR_NUM"]
            assert n in (25, 61) and row["units"].strip() == (
                "DEG F" if n == 25 else "MG/L"
            )
            assert row["obsDate"] == row["date"] and row["durCode"] == "E"
            h = stamp(
                datetime.strptime(row["date"], "%Y-%m-%d %H:%M").isoformat()
            ) - H * int(civil)
            if h % H or not t[0] <= h <= t[-1]:
                continue
            value = measure(row, 25) if n == 25 else row["value"]
            if value is None or value in (-9997, -9998, -9999):
                continue
            assert np.isfinite(value)
            key = (SITES.index(s), int(n == 61), int((h - t[0]) // H))
            obs = (float(value), bool((row["dataFlag"] or "").strip()))
            assert key not in result or result[key] == obs
            result[key] = obs
    z = np.full((2, 2, len(t)), np.nan)
    flags = np.zeros(z.shape, bool)
    for k, (v, f) in result.items():
        z[k] = v
        flags[k] = f
    suspect = (z[:, 1] < 0) | (z[:, 1] > 30)
    z[:, 1][suspect] = np.nan
    paired = np.isfinite(z).all(1)
    z = np.where(paired[:, None], z, np.nan)
    return t, z, flags, suspect


def audit(z, flags, suspect):
    result = {}
    for i, s in enumerate(SITES):
        a, b = z[i]
        good = np.isfinite(b)
        high = np.nanmax(b)
        low = np.nanmin(b)
        jump = (abs(b[1:-1] - (b[:-2] + b[2:]) / 2) > 1.0) & (
            abs(b[:-2] - b[2:]) < 0.25
        )
        breaks = np.flatnonzero(np.diff(b) != 0) + 1
        run = np.split(b, breaks)
        length = max(len(k) for k in run if np.isfinite(k[0]))
        result[s] = {
            "hours": good.sum(),
            "min": low,
            "max": high,
            "flags": flags[i].any(0).sum(),
            "missing": (~good).sum(),
            "out_of_range": suspect[i].sum(),
            "flat_hours": length,
            "isolated": jump.sum(),
            "isolated_indices": (np.flatnonzero(jump) + 1).tolist(),
            "temp_min": np.nanmin(a),
            "temp_max": np.nanmax(a),
        }
    diff = z[0, 1] - z[1, 1]
    result["paired"] = {
        "hours": np.isfinite(diff).sum(),
        "oxygen_difference": np.nanquantile(diff, [0.1, 0.5, 0.9]).tolist(),
    }
    return result


def history(values, indices, prior):
    h = indices[:, None] - prior + np.arange(-47, 1)
    assert h.min() >= 0 and (h <= indices[:, None]).all()
    return values[:, :, h].transpose(2, 0, 1, 3)


def sample(year, case, data):
    assert case in SCENARIOS
    t, z, flags, _ = data
    launch = times(year)
    idx = np.searchsorted(t, launch)
    assert np.array_equal(t[idx], launch)
    age = int(case in ("civil", "embargo"))
    x = history(z, idx, age)
    valid = np.isfinite(x).all(axis=(1, 2, 3))
    kept = np.flatnonzero(valid)
    if case == "main":
        for i, k in enumerate(idx):
            altered = z.copy()
            altered[:, :, k + 1 :] = np.nan
            np.testing.assert_array_equal(
                history(altered, idx[i : i + 1], age), x[i : i + 1]
            )
    dt = {"hot": 0.3, "cold": -0.3}.get(case, 0.0)
    do = {"plus": 0.3, "minus": -0.3}.get(case, 0.0)
    x = x[kept]
    x[:, :, 0] += dt
    x[:, :, 1] += do
    pressure = {"pressure97": 0.97, "pressure103": 1.03}.get(case, 1.0)
    future = idx[kept, None] + np.arange(1, 337)
    assert np.all(t[future] > launch[kept, None])
    forecast = {
        "history": x,
        "air": weather(year)[kept].mean(-1),
        "age": age,
        "pressure": pressure,
    }
    target = {
        "temp": z[:, 0, future].transpose(1, 0, 2),
        "oxygen": z[:, 1, future].transpose(1, 0, 2),
        "flag": flags[:, :, future].any(1).transpose(1, 0, 2),
        "time": t[future],
    }
    meta = {
        "calendar": launch.tolist(),
        "kept": kept.tolist(),
        "issued": int(valid.sum()),
        "antecedent_hours": 48,
        "missing_initial": int((~valid).sum()),
        "age": age,
        "last_target": int(t[future].max()) if len(kept) else None,
        "flagged_initial": int(
            flags[:, :, idx[kept, None] - age + np.arange(-47, 1)]
            .any(axis=(0, 1, 3))
            .sum()
        ),
    }
    return forecast, target, meta
