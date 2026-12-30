"""Mapped channel-bearing beam occlusion. No inferred change to water width."""

import hashlib
import json
import os
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from fdmr_plugins.river_routing import heat
from reflection import install, solar

MODES = ("shadow", "rotate", "random")
HEIGHT = 2.0
BINS = 36
RECEIPT = Path(__file__).resolve().parent.parent / "delta_turner_maps_20261230/map.json"


def distribution(points):
    """Bin projected segment lengths by geographic direction modulo a half turn."""
    if len(points) < 2:
        return np.zeros(BINS)
    xy = np.deg2rad(np.asarray(points, dtype=float))
    assert xy.shape[1] == 2 and np.max(np.abs(xy[:, 1])) < np.pi / 2
    x, y = np.diff(xy, axis=0).T
    x = x * np.cos(0.5 * (xy[1:, 1] + xy[:-1, 1]))
    distance = np.hypot(x, y)
    a = np.rint(np.arctan2(y, x) * BINS / np.pi).astype(int) % BINS
    hist = np.bincount(a, weights=distance, minlength=BINS)
    if hist.sum() > 0:
        hist = hist / hist.sum()
    return hist


def geometry(ids, path):
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    assert sha == json.loads(RECEIPT.read_bytes())["archive_sha256"]
    with ZipFile(path) as bundle:
        mapping = json.loads(bundle.read("geometry.json"))
    rows = {
        r["id"]: distribution(points)
        for r, points in zip(mapping["elements"], mapping["lines"], strict=True)
    }
    assert len(rows) == len(mapping["elements"]) and len(ids) == len(set(ids))
    weights = np.array([rows.get(i, np.zeros(BINS)) for i in ids])
    unsupported = [
        list(i) if isinstance(i, tuple) else int(i)
        for i, t in zip(ids, weights.sum(axis=1), strict=True)
        if t == 0
    ]
    return weights, {
        "archive_sha256": sha,
        "channels": len(ids),
        "unsupported": unsupported,
        "angle_sha256": hashlib.sha256(weights.astype("<f8").tobytes()).hexdigest(),
    }


def cross(east, north, up, width, weights, mode):
    """Cross-strip projection of the sun. Length-average after clipping at the far bank."""
    if mode == "rotate":
        weights = np.roll(weights, BINS // 2, axis=1)
    elif mode == "random":
        weights = np.repeat(weights.sum(axis=1)[:, None] / BINS, BINS, axis=1)
    else:
        assert mode == "shadow"
    ratio = np.zeros_like(width, dtype=float)
    block = np.zeros_like(width, dtype=float)
    np.divide(HEIGHT, width, out=ratio, where=width > 0)
    for j, theta in enumerate(np.arange(BINS) * (np.pi / BINS)):
        normal = abs(np.cos(theta) * north - np.sin(theta) * east)
        offset = np.divide(normal, up, out=np.zeros_like(up), where=up > 0)
        frac = np.minimum(1.0, offset[:, None] * ratio)
        block += frac * weights[None, :, j]
    assert np.all((block >= 0) & (block < 1.0 + 1.0e-12))
    return np.minimum(block, 1.0)


def prepare(air, cfg, g, w, sections, clock, at, mode):
    t, sun, cloud, east, north, up = solar(clock, air, at, cfg)
    area = sections.surface[at + 1 :].astype(float)
    length = 0.3048 * np.asarray(g.lengths_ft)
    assert min(length) > 0 and np.min(area) >= 0 and len(length) == area.shape[1]
    weights, note = geometry(g.channel_ids, Path(os.environ["OPTICS_MAP"]))
    coverage = area[:, weights.sum(axis=1) > 0].sum() / area.sum()
    assert coverage >= 0.95
    block = cross(east, north, up, area / length, weights, mode)
    blocked = sun[:, None] * (1.0 - cloud[:, None]) * block
    delta = -(1.0 - heat.ALBEDO) * blocked
    assert np.all(delta <= 0.0) and np.all(delta >= -(1.0 - heat.ALBEDO) * sun[:, None])
    result = install(air, at, g.dt, g.net.channel_of, delta)

    def summary():
        incident = g.dt * (sun @ area.sum(axis=1))
        shaded = g.dt * np.sum(blocked * area)
        change = g.dt * np.sum(delta * area)
        received = incident - shaded
        reflected = heat.ALBEDO * received
        absorbed = (1.0 - heat.ALBEDO) * incident + change
        residue = abs(incident - shaded - reflected - absorbed) / incident
        assert residue < 1.0e-10
        return {
            **note,
            "coverage": coverage,
            "incoming_J": incident,
            "intercepted_J": shaded,
            "absorbed_J": absorbed,
            "reflected_J": reflected,
            "difference_J": change,
            "change_W_m2": change / (area.sum() * g.dt),
            "closure": residue,
            "steps": len(t),
            "shade_fraction": shaded / incident,
        }

    return result, summary
