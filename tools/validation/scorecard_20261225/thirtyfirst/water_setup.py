"""Geometry alternatives applied at the return from dsm2.network.read.

Use a fresh network per run. The original channel indices, survey midpoints,
monitor locations, input series, operating rules and timestep stay fixed.
"""

import numpy as np


def strips(section, level):
    """Conveyance from parallel vertical strips relative to one mean depth."""
    z, w, _ = map(np.asarray, section)
    if level <= z[0] or not np.all(np.diff(w) >= -1e-6):
        return 1.0
    widths = np.diff(np.r_[0.0, w])
    depths = np.maximum(level - np.r_[z[0], (z[1:] + z[:-1]) * 0.5], 0)
    area = widths * depths
    total = sum(area)
    if total <= 0:
        return 1.0
    depth = total / np.interp(level, z, w)
    factor = total * depth ** (2 / 3) / (area @ depths ** (2 / 3))
    return min(1.0, max(0.85, factor))


def variant(net, run, kind):
    """For the archived sensitivity runs only. Never modify release inputs."""
    from fdmr_plugins.tidal_network import refine

    if kind == "spacing":
        fine, finer = refine(net, run, max_dx=400.0)
        for i, channel in enumerate(net.channel_ids):
            if 375 <= channel <= 390 or 418 <= channel <= 420:
                net.channels[i] = fine.channels[i]
                run.initial[1][i] = finer.initial[1][i]
                if net.midpoints:
                    net.midpoints[i] = fine.midpoints[i]
        return net, run

    if kind not in {"base", "throat", "bed", "junction", "core", "sub", "compound"}:
        raise ValueError(kind)
    for i, channel in enumerate(net.channel_ids):
        u, v, length, n, sections = net.channels[i]
        if channel == 379 and kind in ("throat", "bed"):
            sections = [sections[-1], sections[-1]]
        if channel == 382 and kind in ("bed", "junction"):
            n *= 1.25
        if channel == 382 and kind in ("core", "compound"):
            # Limit through-flow to a core as wide as the narrowest section.
            widths = np.array([np.interp(1.8, *s[:2]) for s in sections])
            n *= widths.mean() / widths.min()
        if 379 <= channel <= 381 and kind in ("sub", "compound"):
            n *= float(np.mean([strips(s, 1.8) for s in sections]))
        net.channels[i] = (u, v, length, n, sections)
    return net, run
