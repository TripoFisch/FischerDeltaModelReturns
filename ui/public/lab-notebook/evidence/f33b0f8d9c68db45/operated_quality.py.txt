"""Optional temperature and fine sediment on the expanded, operated solver.

Only the issue's prepared forcing crosses from the input builder. This module
does not read the reference temperature or sediment solutions.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from fdmr_plugins.transport import surface_exchange

from . import qual_driver as qd

INPUT = "operated-quality.json"
STEP = 900
LAYERS = {"temperature": ("temperature", "degC"), "ssc": ("sediment", "mg/L")}


@dataclass
class Layer:
    channels: np.ndarray
    pools: np.ndarray
    unit: str


def write_inputs(folder, t0, issue, weather, temperatures, sediment):
    """Archive already extended input vectors with this run, never read a newer store."""
    data = dict(start=int(t0), issue=int(issue), step=STEP, weather=weather,
                temperature=temperatures, ssc=sediment)
    dest = folder / INPUT
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, allow_nan=False, separators=(",", ":"), default=float), encoding="utf-8")
    tmp.replace(dest)


def clock_of(g, w):
    if g.t0 != w.t0 or g.dt != w.dt or g.dt <= 0 or w.records < 2:
        raise ValueError("water and tracer clocks differ")
    return g.t0 + np.arange(w.records) * g.dt


def forcing(data, cfg, field, g, clock):
    """Keep sea inflow separate from freshwater ports. Match named ports before wildcards."""
    section = cfg[LAYERS[field][0]]
    step, start = data["step"], data["start"]
    if step != STEP or clock[0] < start or not clock[0] < data["issue"] <= clock[-1]:
        raise ValueError("input clock does not cover the spin-up")

    def resample(values):
        y = np.asarray(values, dtype=float)
        if (y.ndim != 1 or not len(y) or not np.isfinite(y).all()
                or start + (len(y) - 1) * step < clock[-1]):
            raise ValueError("incomplete boundary series")
        return np.interp(clock, start + step * np.arange(len(y)), y)

    if not isinstance(data[field], dict):
        raise ValueError("invalid input series")
    values = {k: resample(v) for k, v in data[field].items()}
    if not values:
        raise ValueError("no measured boundary series")
    initial = float(np.mean([v[0] for v in values.values()]))
    if field == "temperature":
        if not data.get("weather"):
            raise ValueError("missing weather")
        weather = {k: resample(data["weather"][k]) for k in
                   ("air_temperature", "dew_point", "wind_speed", "cloud_cover")}
        # A trailing day, rather than tomorrow's measured air, on agricultural drains.
        air = np.asarray(data["weather"]["air_temperature"], dtype=float)
        sums = np.r_[0., np.cumsum(air)]
        right = np.arange(1, len(air) + 1)
        left = np.maximum(0, right - 96)
        values["drainage"] = resample(np.maximum(0.5, (sums[right] - sums[left]) / (right - left)))
        surface = surface_exchange.Atmosphere(weather, clock, section["scalars"])
    else:
        for k, v in section.get("constants", {}).items():
            values[k] = np.full(clock.shape, float(v))
        values["none"] = np.zeros_like(clock)
        if any(np.any(v < 0) or not np.isfinite(v).all() for v in values.values()):
            raise ValueError("invalid sediment source")
        surface = surface_exchange.FineBed(section["scalars"], g.net)

    rules = [(key, re.compile(pattern)) for key, patterns in section["inflows"].items()
             for pattern in patterns if pattern != "*"]
    fallback = [k for k, pats in section["inflows"].items() if "*" in pats]
    if len(fallback) > 1 or len(g.net.boundary_nodes) > 1:
        raise ValueError("ambiguous water quality boundary")
    ports = {}
    for name in g.qext_names:
        group = next((key for key, pattern in rules if pattern.fullmatch(name)), fallback[0] if fallback else None)
        if group not in values:
            raise ValueError("unmapped boundary " + name)
        ports[name] = values[group]
    boundary = {int(n): values["sea"] for n in g.net.boundary_nodes}
    return qd.Sources(ports, boundary, list(ports)), initial, surface


def carry(field, g, water, times, sections, inputs, *, first=0):
    """Return volume means and a budget for water plus bed, or water minus atmospheric heat."""
    clock = clock_of(g, water)
    records = np.searchsorted(clock, times)
    if (not len(records) or records[0] != 0 or np.any(np.diff(records) <= 0)
            or records[-1] >= len(clock) or np.any(clock[records] != times)):
        raise ValueError("misaligned quality times")
    rows = dict(zip(records, range(len(times))))
    source, initial, surface = inputs
    units = LAYERS[field][1]
    channels = np.full((len(rows), len(g.channel_ids)), initial, dtype=np.float32)
    pools = np.full((len(rows), g.net.pools + sum(b.cells for b in g.net.basins)), initial, dtype=np.float32)
    channel = g.net.channel_of

    def tally(record, tr, flow, *_):
        surface.step(record, tr, sections, flow, g.dt)
        if not np.isfinite(tr.c).all() or (field == "ssc" and tr.c.min() < 0):
            raise ValueError("invalid channel concentration")
        if record in rows:
            i = rows[record]
            mass = np.bincount(channel, tr.v * tr.c)
            held = np.bincount(channel, tr.v)
            if np.any(held <= 0):
                raise ValueError("empty model channel")
            channels[i] = mass / held
            pools[i] = np.concatenate([tr.cp, *tr.cb])

    _, _, _, check = qd.run(water, source, g, first, water.records - 1, [], initial, every=water.records,
                            concentration_unit=units, tally=tally)
    residual = check["unaccounted"] - surface.transferred
    scale = max(abs(check["mass_start"]) + abs(check["in"]) + abs(surface.transferred), 1.)
    relative = abs(residual) / scale
    if not np.isfinite(relative) or relative > 1e-7:
        raise ValueError(f"{field} budget failed at {relative:.6g}")
    for a in (channels, pools):
        if not np.isfinite(a).all() or (field == "ssc" and np.any(a < 0)):
            raise ValueError("invalid published concentration")
    report = {k: float(check[k]) for k in ("mass_start", "mass_end", "in", "out")}
    report.update(initialized_at=int(clock[first]), unit=units + " m3", initial=initial, exchange=surface.transferred,
                  unaccounted=residual, relative_error=relative, **surface.budget())
    return Layer(channels, pools, units), report


def calculate(cfg, path: Path, issue, result, channels, stages):
    """Isolate missing inputs from the EC run and keep each layer's decision visible."""
    if not path.is_file():
        result.checks["operated_quality"] = {"unavailable": "missing issue inputs"}
        return {}
    raw = path.read_bytes()
    data = json.loads(raw)
    if data["issue"] != issue:
        raise ValueError("quality inputs belong to a different issue")
    report = {"inputs_sha256": hashlib.sha256(raw).hexdigest(), "issue": issue}
    result.checks["operated_quality"] = report
    grid, water = result.grid, result.water
    clock = clock_of(grid, water)
    # The first interval blends in the unbalanced input junction flows
    # (transport/state.py). Start both budgets on the first solved volumes.
    if len(clock) < 3 or clock[2] > issue:
        raise ValueError("insufficient tracer spin-up")
    geometry = surface_exchange.sections(channels, stages, water)
    layers = {}
    for field in LAYERS:
        if not data.get(field):
            report[field] = {"unavailable": "missing inflow data"}
            continue
        try:
            inputs = forcing(data, cfg, field, grid, clock)
            layers[field], report[field] = carry(field, grid, water, result.times, geometry, inputs, first=1)
        except (KeyError, TypeError, ValueError, FloatingPointError) as error:
            report[field] = {"unavailable": str(error)[:180]}
    return layers
