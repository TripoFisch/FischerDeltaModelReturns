"""Plan open-network boundary support without filling observation gaps.

Preserve each provider's entire available forecast. Only networks configured for
a fitted tide may continue measured tidal stations after the supplied forecast.
The slower exchange of a non-tidal strait needs different physics.
"""
from __future__ import annotations

from functools import partial

import numpy as np

from . import baselines, writer

DAY = 86400
STEP = 900
LUNAR_DAY = 2 * 12.4206012 * 3600
MAX_AHEAD = 15 * DAY  # allow one day for marine observation and publication lag
PRIMARY_WINDOW = 2 * DAY
MAX_HOLD = 6 * 3600  # same maximum unsupported endpoint as open_network


def _design(t):
    """Add the M4 and MS4 shallow-water constituents to the four main tides."""
    m2, s2 = baselines.TIDE_FREQUENCIES[:2]
    phase = np.outer(t, [2 * m2, m2 + s2])
    return np.column_stack([baselines.harmonics(t), np.sin(phase), np.cos(phase)])


def continuation(history, now, forecast_end, end):
    """Match the supplied endpoint. Discard the meteorological residual over one tidal day."""
    measured = [(t, v) for t, v in history if now - 30 * DAY <= t <= now and np.isfinite(v)]
    if not measured:
        return []
    t, v = np.array(measured).T
    if t[0] > now - 13.5 * DAY or t[-1] < now - 3600 or np.any(np.diff(t) <= 0):
        return []
    recent = t[t > now - 2 * DAY]
    if (len(np.unique(t[t > now - 14 * DAY] // 3600)) < 252
            or len(recent) < 2 or recent[0] > now - 2 * DAY + MAX_HOLD
            or np.max(np.diff(recent)) > MAX_HOLD):
        return []
    x = _design(t - now)
    beta, _, rank, singular = np.linalg.lstsq(x, v, rcond=None)
    if rank < x.shape[1] or singular[-1] < singular[0] * 1e-6:
        return []
    last, anchor = forecast_end
    if last <= now or last >= end or not np.isfinite(anchor):
        return []
    grid = np.arange(last, end + STEP, STEP)
    tide = _design(grid - now) @ beta
    tide += (anchor - tide[0]) * np.exp(-(grid - last) / LUNAR_DAY)
    if not np.isfinite(tide).all():
        return []
    return list(zip(grid[1:].tolist(), tide[1:].tolist()))


def _read(series, tails, source, site, quantity, start, end):
    rows = series(source, site, quantity, start, end)
    tail = tails.get((source, site, quantity))
    if tail:
        rows = rows + [(t, v) for t, v in tail if start <= t <= end and (not rows or t > rows[-1][0])]
    return rows


def plan(stages, series, now, *, harmonic=False):
    """Respect the earliest end time and the old brief end holds at secondary stations."""
    end = now + MAX_AHEAD
    original_end = None
    tails, notes, seen = {}, [], set()
    for stage in stages:
        src = stage if stage.get("forecast") else stage.get("forecast_from", stage)
        quantity = src.get("quantity", "water_level_forecast")
        key = src["source"], src["site"], quantity
        if key in seen:
            continue
        seen.add(key)
        provided = series(*key, now, now + MAX_AHEAD + 3600)
        if original_end is None:
            original_end = max((t for t, _ in provided if t <= now + PRIMARY_WINDOW), default=now)
            original_end = original_end // STEP * STEP
        last = provided[-1][0] if provided else now
        if harmonic and quantity == "water_level_forecast" and now < last < now + MAX_AHEAD:
            # With a shorter secondary provider, the old solution held its final
            # level through the primary cutoff. Start the fitted tide only then.
            if original_end - last <= MAX_HOLD:
                anchor = max(last, original_end)
                history = series(*key[:2], "water_level", now - 30 * DAY, now)
                value = provided[-1][1]
                tail = continuation(history, now, (anchor, value), now + MAX_AHEAD)
                if tail:
                    tails[key] = ([(anchor, value)] if anchor > last else []) + tail
                    if anchor > last:
                        notes.append(f"{key[1]} holds the last forecast level through {writer.utc(anchor)}.")
                    notes.append(f"{key[1]} uses a tide fitted to earlier water levels after {writer.utc(anchor)}. "
                                 "The initial offset fades over one tidal day. This cannot predict new storm surge.")
                    last = tail[-1][0]
        end = min(end, last)
    if not seen:
        raise ValueError("No tidal stage boundaries")
    return max(now, end // STEP * STEP), partial(_read, series, tails), notes
