"""Independent positive drainage and finite sky-exposure tests under archived weather."""

import json
import multiprocessing as mp
import re
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from freeport import heat
from origin import KEYS, PULSE, cross, load

MODES = ("store", "banks", "combined")


def sky_fraction(width, height=2.0):
    """Parallel strips of equal width separated vertically by height."""
    assert np.all(width >= 0) and height >= 0.0
    if height == 0:
        return np.ones_like(width)
    return width / (np.hypot(width, height) + height)


def bank_series(air):
    ta = air.air
    outgoing = heat.SIGMA * (ta + 273.15) ** 4
    incoming = (
        heat.radiation(ta, ta, heat.vapour_mmhg(air.dew), air.sun, air.cloud) + heat.EMISSIVITY * outgoing
    )
    bank = (1.0 - heat.LONGWAVE_REFLECTED) * outgoing
    return bank - incoming


def surface_change(air, sections, g, clock, at):
    length = np.asarray(g.lengths_ft, dtype=float) * 0.3048
    assert np.all(length > 0) and len(length) == sections.surface.shape[1]
    contrast = bank_series(air)
    previous = air.flux
    cell = g.net.channel_of
    correction = np.zeros_like(sections.surface, dtype=float)
    area = sections.surface[at + 1 :].astype(float)
    frac = sky_fraction(area / length)
    correction[at + 1 :] = (1 - frac) * contrast[at + 1 :, None]

    def flux(i, temp):
        return previous(i, temp) + correction[i, cell]

    air.flux = flux
    return {
        "sky": float(np.sum(frac * area) / np.sum(area)),
        "change_W_m2": float(np.sum(correction[at + 1 :] * area) / np.sum(area)),
        "positive": int(np.sum(contrast[at + 1 :] > 0)),
        "negative": int(np.sum(contrast[at + 1 :] < 0)),
    }


def reservoir(supply, flux, step=300):
    """Euler budget on a half-metre mixed store, unit area, one-day turnover."""
    out = np.empty_like(supply, dtype=float)
    out[0] = supply[0]
    depth = 0.5
    capacity = heat.RHO_CP * depth
    surface = boundary = gross = 0.0
    for i in range(1, len(out)):
        old = out[i - 1]
        draw = (supply[i] - old) * step / 86400 * capacity
        gain = flux(i, old) * step
        out[i] = old + (gain + draw) / capacity
        surface += gain
        boundary += draw
        gross += abs(gain) + abs(draw)
    change = float((out[-1] - out[0]) * capacity)
    residual = float(abs(change - surface - boundary) / max(1.0, gross))
    assert residual < 1.0e-8 and np.all(np.isfinite(out)) and out.min() >= -2 and out.max() <= 45
    return out, {
        "relative": residual,
        "store_J_m2": change,
        "air_J_m2": float(surface),
        "water_J_m2": float(boundary),
        "gross_J_m2": float(gross),
    }


def returns(src, packet, cfg, air, g, w, clock, at):
    fresh = [k for k in packet["temperature"] if k != "sea"]
    assert set(fresh) == {"sac", "sjr", "calaveras", "east", "yolo"}
    ticks = packet["start"] + 900 * np.arange(len(packet["temperature"]["sac"]))
    water = np.mean([np.interp(clock, ticks, packet["temperature"][k]) for k in fresh], axis=0)
    held, rec = reservoir(water, air.flux)
    choices = cfg["temperature"]["inflows"]["drainage"]
    ports = positive = 0
    volume = thermal = 0.0
    for i, k in enumerate(g.qext_names):
        if not any(re.fullmatch(p, k) for p in choices):
            continue
        ports += 1
        rate = w.qext[:, i].astype(float)
        keep = (clock > clock[at]) & (rate > 0)
        if not np.any(keep):
            continue
        positive += 1
        vol = rate[keep] * 300
        increment = held[keep] - src.conc[k][keep]
        volume += float(vol.sum())
        thermal += float(vol @ increment * heat.RHO_CP)
        src.conc[k] = np.where(keep, held, src.conc[k])
    assert volume > 0.0
    rec.update(ports=ports, active=positive, volume_m3=volume, delta_J=thermal)
    return rec


def modify(case, packet, src, air, mode, meta):
    _, water, cfg, _, g, w, sections, clock = case
    issue = packet["issue"]
    at = int(np.searchsorted(clock, issue))
    assert issue == meta["issue"] and water == meta["water"] and clock[at] == issue and g.dt == 300
    assert meta["cycle"] < issue
    info = {k: meta[k] for k in ("issue", "water", "cycle", "driver_sha256")}
    if mode in ("store", "combined"):
        info["storage"] = returns(src, packet, cfg, air, g, w, clock, at)
    if mode in ("banks", "combined"):
        info["surface"] = surface_change(air, sections, g, clock, at)
    return info


def simulate(job):
    day, mode, work, root, db, out = job
    folder = out / mode
    meta = load(PULSE / "pulses.json")[day]["meta"]
    old = cross.inputs
    info = {}

    def adjust(case, packet, name):
        src, t0, air = old(case, packet, name)
        info.update(modify(case, packet, src, air, mode, meta))
        return src, t0, air

    with patch.object(cross, "inputs", adjust):
        cross.run((day, ("C",), work, root, db, folder))
    assert info
    (folder / (day + "-forcing.json")).write_text(json.dumps(info, allow_nan=False) + "\n")
    print(day, mode, flush=True)


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    for m in MODES:
        (args[-1] / m).mkdir(exist_ok=True)
    jobs = [(d, m, *args) for m in MODES for d in KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(simulate, jobs, chunksize=1))
