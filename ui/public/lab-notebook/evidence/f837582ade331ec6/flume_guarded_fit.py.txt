"""The existing Sturgeon fit plus only the constant-target diagnostic guard."""

from __future__ import annotations

import math
from collections.abc import Sequence

import fdmr_py
import numpy as np
from fdmr_plugins.river_routing.channel import HINGE_MIN_BIC, ChannelShape, _hinge
from fdmr_store import ChannelMeasurement


def fit(
    ms: Sequence[ChannelMeasurement], since: int | None = None, min_n: int = 8
) -> ChannelShape | None:
    """Fit from measurements taken at or after `since` that have flow, area and
    width: a power law, or a hinged one where the measurements strongly
    support two regimes (module docstring)."""
    use = [
        m
        for m in ms
        if (since is None or m.t >= since) and m.area and m.width and m.flow > 0
    ]
    if len(use) < min_n:
        return None
    a = fdmr_py.fit_power_law([m.flow for m in use], [m.area for m in use])
    w = fdmr_py.fit_power_law([m.flow for m in use], [m.width for m in use])
    if a is None or w is None:
        return None
    single = ChannelShape(a[0], a[1], w[0], w[1], a[2], w[2], len(use))
    x = np.log([m.flow for m in use])
    la, lw = np.log([m.area for m in use]), np.log([m.width for m in use])
    h = _hinge(x, la, lw)
    if h is None:
        return single
    sse1 = float(
        ((math.log(a[0]) + a[1] * x - la) ** 2).sum()
        + ((math.log(w[0]) + w[1] * x - lw) ** 2).sum()
    )
    n2 = 2 * len(use)

    def bic(sse: float, k: int) -> float:
        return n2 * math.log(max(sse, 1e-12) / n2) + k * math.log(n2)

    if bic(sse1, 4) - bic(h[0], 7) <= HINGE_MIN_BIC:
        return single
    _, xb, ca, cw = h
    d = np.stack([np.ones_like(x), x, np.clip(x - xb, 0, None)], 1)

    def r2(c: np.ndarray, y: np.ndarray) -> float:
        # A rectangular section can have identical widths at every flow.
        # R-squared is undefined for constant targets. Report a finite fit
        # diagnostic without changing either exponent or hinge selection.
        if np.ptp(y) == 0:
            tol = 64 * np.finfo(float).eps * max(1.0, abs(float(y[0])))
            return float(np.max(np.abs(d @ c - y)) <= tol)
        return 1 - float(((d @ c - y) ** 2).sum()) / float(((y - y.mean()) ** 2).sum())

    return ChannelShape(
        math.exp(ca[0]),
        float(ca[1]),
        math.exp(cw[0]),
        float(cw[1]),
        r2(ca, la),
        r2(cw, lw),
        len(use),
        q_break=math.exp(xb),
        area_b2=float(ca[1] + ca[2]),
        width_b2=float(cw[1] + cw[2]),
    )
