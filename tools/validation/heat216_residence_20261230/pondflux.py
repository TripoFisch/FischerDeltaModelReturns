"""Apply atmospheric heat exchange to well-mixed pool storage after transport."""

import json
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import heat
from fdmr_plugins.transport.surface_exchange import Atmosphere
from ponds import surface

MODES = ("pondflux", "riverpool", "lakepool")
HERE = Path(__file__).resolve().parent


def exchange(air, i, temp, mode):
    if mode == "riverpool":
        return Atmosphere.flux(air, i, temp)
    both = air.flux(i, temp)
    if mode == "lakepool":
        assert air.future[i]
        return 2 * both - Atmosphere.flux(air, i, temp)
    if mode != "pondflux":
        raise ValueError(mode)
    return both


def advance(temp, vol, area, dt, flux):
    """Apply net atmospheric power over wet surface. Return independent heat ledgers."""
    live = (vol > 0.0) & (area > 0.0)
    rate = np.divide(area, heat.RHO_CP * vol, out=np.zeros_like(temp), where=live)
    substeps = max(1, int(np.ceil(rate.max() * dt * 100.0)))
    if substeps > 1000:
        raise ValueError("Unresolved thin water in thermal pool")
    before = temp.copy()
    gain = np.zeros_like(temp)
    for _ in range(substeps):
        power = flux(temp)
        temp += power * rate * (dt / substeps)
        gain += np.where(live, power * area * (dt / substeps), 0.0)
    return gain, (temp - before) * vol, substeps


def prepare(air, cfg, g, w, sections, clock, at, mode, process=None):
    assert mode in MODES
    wet, table = surface(g, w)
    ref = json.loads((HERE / "ponds.json").read_bytes())
    assert table == ref["digest"]
    j0 = at + 1
    previous = air.step
    positive = np.zeros(len(g.pool_names))
    negative = np.zeros_like(positive)
    inventory = np.zeros_like(positive)
    steps = peak = 0
    bottom = 1.0e9
    top = -1.0e9

    def apply(i, tr, geometry, flow, dt):
        nonlocal steps, peak, bottom, top
        previous(i, tr, geometry, flow, dt)
        if i < j0:
            return
        assert i == j0 + steps and dt == g.dt
        assert np.all(tr.vp == w.pool_volume[i])
        gain, change, n = advance(
            tr.cp,
            tr.vp,
            wet[i],
            dt,
            lambda temp: (
                exchange(air, i, temp, mode) if process is None else process(i, temp)
            ),
        )
        air.transferred += float(change.sum())
        positive[:] += np.maximum(gain, 0.0)
        negative[:] += np.minimum(gain, 0.0)
        inventory[:] += change * heat.RHO_CP
        bottom = min(bottom, float(np.min(tr.cp)))
        top = max(top, float(np.max(tr.cp)))
        if not (np.isfinite(tr.cp).all() and -2.0 <= bottom <= top <= 45.0):
            raise ValueError("Thermal pool outside development range")
        steps += 1
        peak = max(peak, n)

    air.step = apply

    def summary():
        assert steps == len(clock) - j0
        absolute = positive - negative
        difference = inventory - (positive + negative)
        closure = np.max(abs(difference) / np.maximum(1.0, absolute))
        assert closure < 1.0e-7
        return {
            "table": table,
            "steps": steps,
            "closure": closure,
            "peak_substeps": peak,
            "low_C": bottom,
            "high_C": top,
            "skipped": int((wet[j0:] == 0.0).sum()),
            "mean_area_m2": float(wet[j0:].sum() / steps),
            "net_J": float(inventory.sum()),
            "gross_J": float(absolute.sum()),
            "energy_J": dict(
                zip(
                    g.pool_names,
                    np.column_stack((positive, negative, inventory)).tolist(),
                    strict=True,
                )
            ),
        }

    return air, summary
