"""Freeze forecasts and station controls before opening the verification archive."""

import hashlib
import json
import sqlite3
import sys
import tomllib
from pathlib import Path

import numpy as np
from fetch import DAYS, ROOT, load, locations, stamp
from forcing import weather
from local_cycles import revise
from sources import STEPS, extract, wind
from surface import AIR, climate

CODES = tuple(locations())[1:]
FEATURES = {"air_temperature": "temperature_2m", "dew_point": "dew_point_2m", "cloud_cover": "cloud_cover"}
FIELDS = tuple(FEATURES)
TRIALS = ("M", "B", "G", "U")
MODES = ("center", "site", "L", "I", *TRIALS)
BOUNDS = {
    "air_temperature": ("degC", -60, 60),
    "dew_point": ("degC", -75, 50),
    "cloud_cover": ("1", 0, 1),
    "wind_speed": ("m/s", 0, 80),
    "wind_direction": ("deg", 0, 360),
}
CONFIG = Path("regions/sf-bay-delta/dsm2.toml")


def stations():
    data = tomllib.loads(CONFIG.read_text())["temperature"]["stations"]
    choices = {s.get("nws", s.get("ndbc")): s for s in data}
    assert tuple(choices) == CODES
    return choices


def connect(db):
    return sqlite3.connect(db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)


def select(db, station, field, lo, hi):
    units, left, right = BOUNDS[field]
    seen = {}
    rejected = duplicates = 0
    for source in ("ghcnh", "nws", "ndbc"):
        if source not in station:
            continue
        for unit, t, value, flag, fetched in db.execute(
            """
            SELECT s.unit,o.t,o.value,o.qualifier,o.fetched_at
            FROM series s JOIN obs o ON o.series_id=s.id
            WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>? AND o.t<=?
            ORDER BY o.t
        """,
            (source, station[source], field, int(lo), int(hi)),
        ):
            if unit != units:
                raise ValueError("Unexpected units")
            if flag or value is None or not left <= value <= right:
                rejected += 1
                continue
            duplicates += int(t in seen)
            seen[t] = (float(value), source, fetched)
    return seen, {"rejected": rejected, "duplicates": duplicates}


def packet(day, work, prior, sky, times):
    if day == "09-18":
        file = prior / "season/09-18/operated-quality.json"
        pin = load(ROOT / "delta_bed_heat_20261230/september.json")["input_sha256"]
    else:
        file = (work if day == "11-19" else work / day) / "wired/operated-quality.json"
        pin = load(ROOT / "delta_quality_paths_20261230/wired.json")[day]["checks"]["operated_quality"][
            "inputs_sha256"
        ]
    assert stamp(file) == pin
    data = load(file)
    issue = sky["origin"]
    assert data["issue"] == issue and data["step"] == 900
    cut = (issue - data["start"]) // 900
    assert all(len(set(series[cut + 1 :])) == 1 for series in data["weather"].values())
    base, horizon = weather(data, sky)
    prior_weather, _ = revise(base, data, sky, "L")
    idx = (times - data["start"]) // 900
    assert np.all(data["start"] + 900 * idx == times)
    assert times[0] > issue and times[-1] == issue + horizon
    values = {f: np.array(prior_weather["weather"][f])[idx] for f in FIELDS}
    return values, pin


def contrast(curves, clock):
    # One weather station per evaluation point. Inverse-square weight tends to 1 there.
    out = np.zeros((len(clock), len(curves)))
    for i, hour in enumerate(clock):
        valid = [v[hour] for v in curves if hour in v]
        if len(valid) >= 2:
            mean = float(np.mean(valid))
            out[i] = [v[hour] - mean if hour in v else 0.0 for v in curves]
    return out


def maps(raw, base, old, local, alpha, groups):
    gradient = raw - raw.mean(axis=1, keepdims=True)
    unique = raw - raw[:, groups].mean(axis=1, keepdims=True)
    a = alpha[:, None]
    center = base[:, None]
    return {
        "center": np.broadcast_to(local[:, None], raw.shape),
        "site": raw,
        "L": np.broadcast_to(center, raw.shape),
        "I": center + old,
        "G": center + gradient,
        "B": center + 0.5 * (old + gradient),
        "M": center + (1 - a) * old + a * gradient,
        "U": center + (1 - a) * old + a * unique,
    }


def run(day, db, work, prior, scratch):
    sky, arrays, alpha, meta = extract(day, prior, scratch)
    proof = load(scratch / "sources.json")[day]
    assert json.loads(json.dumps(meta)) == proof
    times = np.array([p["t"] for p in sky["points"]])
    issue = sky["origin"]
    base, tag = packet(day, work, prior, sky, times)
    earlier = load(ROOT / "delta_west_air_20261230/results.json")["receipts"][day]
    assert issue == earlier["issue"]
    values = {"times": times, "alpha": alpha}
    holds = {}
    for field, api in FEATURES.items():
        names = CODES[:3] if field == "cloud_cover" else CODES
        held = np.full(len(names), np.nan)
        holds[field] = {}
        curves = []
        for i, s in enumerate(names):
            site = stations()[s]
            curve, source = climate(db, site, field, issue)
            assert source == earlier["stations"][field][s]
            assert source["last"] is None or source["last"] <= issue
            curves.append(curve)
            rows, _ = select(db, site, field, issue - 5401, issue)
            if rows:
                t = max(rows)
                value, src, fetched = rows[t]
                assert 0 <= issue - t <= 5400
                held[i] = value
                holds[field][s] = {
                    "lag_s": issue - t,
                    "source": src,
                    "proven": bool(fetched and 0 < fetched <= issue),
                }
            else:
                holds[field][s] = None
        old = contrast(curves, (times // 3600) % 24)
        scale = 100 if field == "cloud_cover" else 1
        raw = np.column_stack([arrays[s][api][STEPS] for s in names]) / scale
        local = arrays["center"][api][STEPS] / scale
        unique = {}
        for i, s in enumerate(names):
            unique.setdefault(meta["served"][s], i)
        points = maps(raw, base[field], old, local, alpha, list(unique.values()))
        for mode, data in points.items():
            assert np.isfinite(data).all()
            if field == "cloud_cover":
                data = np.clip(data, 0, 1)
            if field == "dew_point" and mode not in ("center", "site"):
                data = np.minimum(data, values["air_temperature_" + mode])
            values[field + "_" + mode] = data
        values[field + "_hold"] = held
    for mode in ("center", "site"):
        u = np.column_stack(
            [
                wind(arrays[k]["wind_speed_10m"][STEPS], arrays[k]["wind_direction_10m"][STEPS])[0]
                for k in (["center"] * 4 if mode == "center" else CODES)
            ]
        )
        values["east_" + mode] = u
    np.savez(scratch / (day + ".npz"), **values)
    return {
        "issue": issue,
        "packet": tag,
        "held": holds,
        "fields_sha256": hashlib.sha256(
            b"".join(np.ascontiguousarray(values[k], dtype="<f8").tobytes() for k in sorted(values))
        ).hexdigest(),
    }


def main(work, prior, archive, scratch):
    assert stamp(archive) == AIR
    db = connect(archive)
    try:
        days = {day: run(day, db, work, prior, scratch) for day in DAYS}
    finally:
        db.close()
    proof = {
        "issue_archive": AIR,
        "config_sha256": stamp(CONFIG),
        "source_receipt": stamp(scratch / "sources.json"),
        "runs": days,
    }
    (scratch / "forecasts.json").write_text(json.dumps(proof, indent=2, allow_nan=False) + "\n")
    print("Frozen", len(days), "meteorology cases", stamp(scratch / "forecasts.json"))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
