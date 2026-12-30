"""Admit measured hourly reports without manufacturing missing quarters."""

import donorheat

MODES = ("donorhour", "fullhour", "spotty")


def prepare(air, cfg, g, w, sections, clock, at, mode):
    return donorheat.prepare(
        air,
        cfg,
        g,
        w,
        sections,
        clock,
        at,
        donorheat.MODES[MODES.index(mode)],
        hourly=True,
    )
