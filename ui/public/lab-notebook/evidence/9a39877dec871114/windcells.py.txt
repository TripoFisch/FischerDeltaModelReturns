"""Resolve bend direction and interpolated through-flow in each transport cell."""

import hashlib
import os
from pathlib import Path

import numpy as np
from chainage import points
from pyproj import Transformer
from slip import native, orientations, relative, unit_wind

MODES = ("windcells", "ends", "bends")


def tangents(steps, n):
    """Split a polyline walk, including turns inside a single cell."""
    distance = np.r_[0.0, np.cumsum(np.linalg.norm(steps, axis=1))]
    at = np.linspace(0.0, distance[-1], n + 1)
    projected = np.vstack(
        [np.interp(at, distance, np.r_[0.0, np.cumsum(q)]) for q in steps.T]
    )
    assert distance[-1] > 0
    axes = np.diff(projected, axis=1).T * (n / distance[-1])
    assert np.max(np.linalg.norm(axes, axis=1)) <= 1 + 1e-9
    return axes


def local(ids, net, file):
    whole, mapped = orientations(ids, file)
    traces, _ = points(file)
    inverse = Transformer.from_crs(32610, 4326, always_xy=True)
    axis = np.zeros((net.cells, 2), dtype=float)
    for j in np.flatnonzero(mapped):
        line = traces[ids[j]]
        lon, lat = np.deg2rad(inverse.transform(*np.array(line.coords).T))
        east = np.diff(lon) * np.cos(0.5 * (lat[1:] + lat[:-1]))
        north = np.diff(lat)
        cell = tangents(np.stack([east, north], axis=1), net.n[j])
        np.testing.assert_allclose(cell.mean(axis=0), whole[j], atol=1.0e-10)
        axis[net.first[j] : net.first[j] + net.n[j]] = cell
    return axis, whole[net.channel_of], mapped


def discharge(ends, channel, middle):
    return (1.0 - middle) * ends[channel, 0] + middle * ends[channel, 1]


def prepare(air, cfg, g, w, sections, clock, at, mode):
    assert mode in MODES
    t = clock[at + 1 :]
    ticks, x, y, sha = native(Path(os.environ["X"]), int(clock[at]))
    direction, usable = unit_wind(t, ticks, x, y)
    file = Path(os.environ["OPTICS_MAP"])
    net = g.net
    ch = net.channel_of
    ncell = net.n[ch]
    middle = (np.arange(net.cells) - net.first[ch] + 0.5) / ncell
    if mode == "bends":
        middle = np.full_like(middle, 0.5)
    cell, whole, mapped = local(g.channel_ids, net, file)
    axis = whole if mode == "ends" else cell
    native_time = (t >= ticks[0]) & (t <= ticks[-1])
    area = w.volume[at + 1 :].astype(float) / g.net.length
    wet = sections.surface[at + 1 :].astype(float)
    np.testing.assert_array_equal(air.wind, air.other.wind)
    old = air.wind
    lengths = wet[native_time].sum()
    assert np.isfinite(old).all() and np.min(old) >= 0.0
    stats = np.zeros(4, dtype=float)

    class Local:
        # Both laws and any thermal substeps reuse exactly the same speed.
        step = at

        def __getitem__(self, i):
            if i <= at:
                return old[i]
            if self.step == i:
                return self.value
            assert self.step + 1 == i
            self.step = i
            k = i - at - 1
            if not usable[k]:
                self.value = old[i]
                return self.value
            ends = w.flow[i].astype(float)
            cross = area[k, ch]
            flow = discharge(ends, ch, middle)
            velocity = np.divide(
                flow, cross, out=np.zeros_like(flow), where=cross >= 1.0
            )
            keep = mapped[ch] & (cross >= 1.0) & (abs(velocity) <= 5.0)
            self.value = relative(old[i], velocity, axis @ direction[k], keep, "slip")
            delta = self.value - old[i]
            weights = wet[k, ch] / ncell
            assert np.isfinite(delta).all() and np.max(abs(delta)) <= 5.0 + 1e-9
            reverse = ends[:, 0] * ends[:, 1] < 0.0
            stats[0] += weights @ keep
            stats[1] += weights @ delta
            stats[2] += weights @ (delta * delta)
            stats[3] += weights @ (keep & reverse[ch])
            return self.value

    air.wind = air.other.wind = Local()

    def summary():
        assert air.wind.step == len(clock) - 1
        share = stats[0] / lengths
        assert 0.95 <= share <= 1.0 + 1e-9
        return {
            "archive_sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
            "raw_sha256": sha,
            "first": int(ticks[0]),
            "last": int(ticks[-1]),
            "steps": len(t),
            "native_steps": int(native_time.sum()),
            "outside": int((~native_time).sum()),
            "coverage": share,
            "mean_change_ms": stats[1] / stats[0],
            "rms_change_ms": np.sqrt(stats[2] / stats[0]),
            "opposing": stats[3] / stats[0],
            "cells": net.cells,
            "mapped": int(mapped.sum()),
            "axis_sha256": hashlib.sha256(axis.astype("<f8").tobytes()).hexdigest(),
        }

    return air, summary
