"""Use archived wind direction on mapped reaches. No measured wind after issue."""

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from chainage import UTM, points
from slip import AIR, Speed, orientations, relative, unit_wind
from windfield import forecast

MODES = ("localwind", "nearest", "uniform")


def mixture(midpoints, xy, mode):
    d2 = np.sum((midpoints[:, None, :] - xy[None, :, :]) ** 2, axis=2)
    nearest = np.argmin(d2, axis=1)
    weight = np.zeros_like(d2, dtype=float)
    weight[np.arange(len(d2)), nearest] = 1.0
    if mode == "uniform":
        weight[:] = 1.0 / len(xy)
    elif mode == "localwind":
        regular = d2.min(axis=1) > 0.0
        row = 1.0 / d2[regular]
        weight[regular] = row / row.sum(axis=1)[:, None]
    else:
        assert mode == "nearest"
    np.testing.assert_allclose(weight.sum(axis=1), 1.0, rtol=0.0, atol=1e-12)
    return weight


def spatial(file, ids, mode, issue, t):
    key = datetime.fromtimestamp(issue, UTC).strftime("%m-%d")
    info = json.loads(AIR.read_bytes())[key]
    issued, ticks, v = forecast(key, info)
    assert issued == issue
    distinct = {}
    for site, wind in v.items():
        pos = tuple(info["served"][site])
        if pos in distinct:
            np.testing.assert_array_equal(wind, distinct[pos])
        else:
            distinct[pos] = wind
    assert len(distinct) == 4
    lines, _ = points(file)
    centre = UTM(*info["served"]["center"])
    xy = np.array([UTM(*p) for p in distinct])
    places = np.array(
        [
            lines[k].interpolate(0.5, normalized=True).coords[0]
            if k in lines
            else centre
            for k in ids
        ]
    )
    kernel = mixture(places, xy, mode)
    east, north = [
        np.stack([np.interp(t, ticks, row[:, j]) for row in distinct.values()], axis=1)
        @ kernel.T
        for j in (0, 1)
    ]
    norm = np.hypot(east, north)
    valid = (t >= ticks[0]) & (t <= ticks[-1])
    ready = valid[:, None] & (norm > 1e-10)
    east = np.divide(east, norm, out=np.zeros_like(east), where=ready)
    north = np.divide(north, norm, out=np.zeros_like(north), where=ready)
    original, ok = unit_wind(t, ticks, *v["center"].T)
    agreement = east * original[:, 0, None] + north * original[:, 1, None]
    geometry = {
        "raw_sha256": info["raw_digest"],
        "first": int(ticks[0]),
        "last": int(ticks[-1]),
        "kernel_sha256": hashlib.sha256(kernel.astype("<f8").tobytes()).hexdigest(),
        "unique_nodes": len(xy),
    }
    return east, north, ready, valid, agreement, ok, geometry


def prepare(air, cfg, g, w, sections, clock, at, mode):
    path = Path(os.environ["OPTICS_MAP"])
    axis, mapped = orientations(g.channel_ids, path)
    t = clock[at + 1 :]
    east, north, ready, valid, agreement, ok, summary = spatial(
        path, g.channel_ids, mode, int(clock[at]), t
    )
    area = w.volume[at + 1 :].astype(float) / g.net.length
    q = w.flow[at + 1 :].mean(axis=2, dtype=float)
    current = np.divide(q, area, out=np.zeros_like(q), where=area >= 1.0)
    usable = ready & mapped[None, :] & (area >= 1.0) & (abs(current) <= 5.0)
    wetted = sections.surface[at + 1 :].astype(float)
    support = wetted[usable].sum()
    share = support / wetted[valid].sum()
    assert 0.95 <= share <= 1.0 + 1e-10
    np.testing.assert_array_equal(air.wind, air.other.wind)
    old = air.wind[at + 1 :, None]
    projected = east * axis[:, 0] + north * axis[:, 1]
    velocity = relative(old, current, projected, usable, "slip")
    diff = velocity - old
    assert (
        np.isfinite(velocity).all()
        and np.max(abs(diff)) <= 5.0 + 1.0e-8
        and not np.any(diff[~usable])
    )
    air.wind = air.other.wind = Speed(air.wind, velocity, g.net.channel_of, at)
    common = usable & ok[:, None]
    delta = np.rad2deg(np.arccos(np.clip(agreement[common], -1.0, 1.0)))
    note = {
        **summary,
        "archive_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "native_steps": int(valid.sum()),
        "outside": int((~valid).sum()),
        "steps": len(t),
        "mean_change_ms": float((wetted * diff).sum() / support),
        "rms_change_ms": float(np.sqrt((wetted * diff**2).sum() / support)),
        "coverage": share,
        "angle_deg": float(wetted[common] @ delta / wetted[common].sum()),
    }
    return air, lambda: note
