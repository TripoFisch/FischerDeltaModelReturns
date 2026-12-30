"""Partition daily sunlight in time and space, retaining the same reference energy."""

import os
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import heat
from reflection import fresnel, install, sky_reflection, solar
from shadow import cross, geometry

MODES = ("redistribution", "timing", "total")


def normalize(t, raw, prior, area, mode):
    """Conserve wet-surface integrals per forecast UTC day, including partial days."""
    if mode not in MODES:
        raise ValueError(mode)
    changed = raw.copy()
    daily = []
    peak = 0.0
    labels = t // 86400
    for d in np.unique(labels):
        mask = labels == d
        wet = area[mask]
        target = (wet * prior[mask, None]).sum(axis=0)
        calculated = (wet * raw[mask, :]).sum(axis=0)
        if mode == "redistribution":
            weight = np.array(
                [target.sum() / calculated.sum() if calculated.sum() > 0 else 1.0]
            )
        elif mode == "timing":
            weight = np.divide(
                target, calculated, out=np.ones_like(target), where=calculated > 0
            )
        else:
            weight = np.ones(1)
        assert np.all(np.isfinite(weight)) and np.min(weight) > 0
        changed[mask] *= weight[None, :]
        corrected = (wet * changed[mask, :]).sum(axis=0)
        err = abs(corrected.sum() - target.sum())
        if mode == "timing":
            err = np.max(abs(corrected - target))
        if mode != "total":
            peak = max(peak, err / max(1, target.sum()))
            assert peak < 1e-9
        daily.append(
            [
                int(d),
                target.sum(),
                calculated.sum(),
                corrected.sum(),
                np.min(weight),
                np.max(weight),
            ]
        )
    assert np.min(changed) >= 0 and not np.any(changed[prior == 0])
    return changed, peak, daily


def prepare(air, cfg, g, w, sections, clock, at, mode):
    t, sun, cloud, east, north, up = solar(clock, air, at, cfg)
    area = sections.surface[at + 1 :].astype(float)
    length = 0.3048 * np.asarray(g.lengths_ft)
    assert min(length) > 0 and np.min(area) >= 0 and len(length) == area.shape[1]
    hist, note = geometry(g.channel_ids, Path(os.environ["OPTICS_MAP"]))
    coverage = area[:, hist.sum(axis=1) > 0].sum() / area.sum()
    assert coverage >= 0.95
    block = cross(east, north, up, area / length, hist, "shadow")
    beam = (1 - cloud) * sun * (1 - fresnel(np.clip(up, 0.0, 1.0)))
    diffuse = cloud * sun * (1 - sky_reflection())
    raw = beam[:, None] * (1 - block) + diffuse[:, None]
    prior = sun * (1 - heat.ALBEDO)
    assert np.all(raw >= 0) and np.all(raw <= sun[:, None] + 1e-10)
    changed, peak, daily = normalize(t, raw, prior, area, mode)
    delta = changed - prior[:, None]
    modified = install(air, at, g.dt, g.net.channel_of, delta)
    original = g.dt * (prior @ area.sum(axis=1))
    net = g.dt * np.sum(delta * area)
    final = g.dt * np.sum(changed * area)
    closure = abs(original + net - final) / original
    assert closure < 1e-9

    def summary():
        return {
            **note,
            "steps": len(t),
            "coverage": coverage,
            "daily_W": [[d, x, y, z, l, h] for d, x, y, z, l, h in daily],
            "control_J": original,
            "absorbed_J": final,
            "difference_J": net,
            "closure": max(closure, peak),
            "dt": int(g.dt),
            "change_W_m2": net / (g.dt * area.sum()),
            "rms_W_m2": np.sqrt(np.sum(area * delta**2) / area.sum()),
            "spatial_J": g.dt * np.sum(abs(np.sum(area * delta, axis=0))),
            "time_J": g.dt * np.sum(abs(np.sum(area * delta, axis=1))),
        }

    return modified, summary
