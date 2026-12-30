"""Wind relative to signed tidal motion. Keep the original thermodynamic laws."""

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from chainage import points
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
AIR = HERE.parent / "delta_marine_air_20261230/sources.json"
MET = HERE.parent / "delta_water_tags_20261230/paths.json"
MODES = ("slip", "normal", "backwards")


def orientations(ids, path):
    # The signed length-weighted mean unit tangent equals displacement / length.
    axes, _ = points(path)
    inverse = Transformer.from_crs(32610, 4326, always_xy=True)
    vectors = np.zeros((len(ids), 2))
    support = np.zeros(len(ids), dtype=bool)
    for j, k in enumerate(ids):
        if k not in axes:
            continue
        v = axes[k]
        if v.length <= 0.0:
            continue
        # Convert projected grid north back to geographic north for the GFS vectors.
        lon, lat = np.deg2rad(inverse.transform(*np.array(v.coords).T))
        east = np.diff(lon) * np.cos(0.5 * (lat[1:] + lat[:-1]))
        north = np.diff(lat)
        vectors[j] = np.array([east.sum(), north.sum()]) / np.hypot(east, north).sum()
        support[j] = True
    assert np.max(np.linalg.norm(vectors, axis=1)) < 1.0 + 1.0e-10
    return vectors, support


def native(root, t0):
    d = datetime.fromtimestamp(t0, UTC).strftime("%m-%d")
    sources = json.loads(AIR.read_bytes())[d]
    reference = json.loads(MET.read_bytes())["issues"][d]["meta"]
    assert sources["driver_digest"] == reference["driver_sha256"]
    assert (
        datetime.fromisoformat(sources["issue"]).timestamp() == t0 == reference["issue"]
    )
    init = datetime.fromisoformat(sources["cycle"]).timestamp()
    assert init == reference["cycle"]
    for kind in ("latest_surface", "latest_noaa"):
        assert init <= datetime.fromisoformat(sources[kind]).timestamp() < t0
    raw = (root / "marineair" / (d + "-gfs.json")).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == sources["raw_digest"]
    center = json.loads(raw)[0]
    assert [center["longitude"], center["latitude"]] == sources["served"]["center"]
    units = center["hourly_units"]
    assert units["wind_speed_10m"] == "m/s" and units["wind_direction_10m"] == "°"
    assert center["utc_offset_seconds"] == 0
    at = np.arange(9, 343, 3)
    data = center["hourly"]
    assert all(
        data["time"][i]
        == datetime.fromtimestamp(init + 3600 * i, UTC).strftime("%Y-%m-%dT%H:%M")
        for i in at
    )
    speed = np.asarray(data["wind_speed_10m"], float)[at]
    theta = np.asarray(data["wind_direction_10m"], float)[at]
    assert (
        np.isfinite(speed + theta).all()
        and min(speed) >= 0.0
        and 0.0 <= min(theta) <= max(theta) <= 360.0
    )
    ticks = (init + at * 3600).astype(np.int64)
    assert t0 < ticks[0] < ticks[-1] <= t0 + 14 * 86400
    return (
        ticks,
        -speed * np.sin(np.deg2rad(theta)),
        -speed * np.cos(np.deg2rad(theta)),
        digest,
    )


def unit_wind(t, tx, x, y):
    east, north = np.interp(t, tx, x), np.interp(t, tx, y)
    norm = np.hypot(east, north)
    valid = (norm > 1.0e-10) & (t >= tx[0]) & (t <= tx[-1])
    components = np.stack([east, north], axis=1)
    return np.divide(
        components, norm[:, None], out=np.zeros_like(components), where=valid[:, None]
    ), valid


def relative(wind, flow, projection, keep, mode):
    sign = {"slip": 1.0, "backwards": -1.0, "normal": 0.0}[mode]
    square = (
        wind * wind
        + flow * flow
        - 2.0 * wind * flow * sign * np.clip(projection, -1.0, 1.0)
    )
    return np.where(keep, np.sqrt(np.maximum(0.0, square)), wind)


class Speed:
    def __init__(self, old, rows, cell, at):
        self.old, self.rows, self.cell, self.at = old, rows, cell, at

    def __getitem__(self, i):
        if i <= self.at:
            return self.old[i]
        return self.rows[i - self.at - 1, self.cell]


def prepare(air, cfg, g, w, sections, clock, at, mode):
    raw = Path(os.environ["OPTICS_MAP"])
    line, mapped = orientations(g.channel_ids, raw)
    ticks, x, y, sha = native(Path(os.environ["X"]), int(clock[at]))
    t = clock[at + 1 :]
    direction, usable = unit_wind(t, ticks, x, y)
    area = w.volume[at + 1 :].astype(float) / g.net.length
    q = w.flow[at + 1 :].mean(axis=2, dtype=float)
    current = np.divide(q, area, out=np.zeros_like(area), where=area >= 1.0)
    assert np.isfinite(area + current).all()
    eligible = usable[:, None] & mapped[None, :] & (area >= 1.0) & (abs(current) <= 5.0)
    wetted = sections.surface[at + 1 :].astype(float)
    native_time = (t >= ticks[0]) & (t <= ticks[-1])
    surface = wetted[eligible].sum()
    share = surface / wetted[native_time].sum()
    assert 0.95 <= share <= 1.0 + 1.0e-10
    np.testing.assert_array_equal(air.wind, air.other.wind)
    old = air.wind[at + 1 :, None]
    assert np.isfinite(old).all() and np.min(old) >= 0.0
    speed = relative(old, current, direction @ line.T, eligible, mode)
    diff = speed - old
    assert (
        np.isfinite(speed).all()
        and np.max(abs(diff)) <= 5.0 + 1.0e-8
        and not np.any(diff[~eligible])
    )
    assert not np.any(diff[~native_time])
    air.wind = air.other.wind = Speed(air.wind, speed, g.net.channel_of, at)
    effect = {
        "archive_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
        "raw_sha256": sha,
        "first": int(ticks[0]),
        "last": int(ticks[-1]),
        "native_steps": int(native_time.sum()),
        "outside": int((~native_time).sum()),
        "steps": len(t),
        "coverage": float(share),
        "unsupported_channels": int((~mapped).sum()),
        "low_area": int(np.sum(area[native_time] < 1.0)),
        "large_speed": int(np.sum(abs(current[native_time]) > 5.0)),
        "calm_native": int(np.sum(native_time & ~usable)),
        "rms_change_ms": float(np.sqrt((wetted * diff**2).sum() / surface)),
        "mean_change_ms": float((wetted * diff).sum() / surface),
    }
    return air, lambda: effect
