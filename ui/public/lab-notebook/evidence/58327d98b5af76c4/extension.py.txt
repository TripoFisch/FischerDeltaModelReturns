"""Terminate at the shortest supported stage. Optionally extend tidal forecasts."""
from __future__ import annotations

from functools import partial

import numpy as np

from fdmr_runner import baselines

DAY, STEP = 86400, 900
LUNAR_DAY = 2 * 12.4206012 * 3600


def _design(t):
    m2, s2 = baselines.TIDE_FREQUENCIES[:2]
    phase = np.outer(t, [2*m2, m2+s2])
    return np.column_stack([baselines.harmonics(t), np.sin(phase), np.cos(phase)])


def continuation(history, now, forecast_end, end):
    """Return quarter-hour tide estimates with a continuous join to the supplied level."""
    measured = [(t, v) for t, v in history if now-30*DAY <= t <= now and np.isfinite(v)]
    if not measured:
        return []
    t, v = np.array(measured).T
    if t[0] > now-13.5*DAY or t[-1] < now-3600 or np.any(np.diff(t)<=0):
        return []
    if len(np.unique(t[t>now-14*DAY]//3600)) < 252 or np.max(np.diff(t[t>now-2*DAY])) > 21600:
        return []
    x = _design(t-now)
    beta, _, rank, singular = np.linalg.lstsq(x, v, rcond=None)
    if rank < x.shape[1] or singular[-1] < singular[0]*1e-6:
        return []
    last, anchor = forecast_end
    if last <= now or not np.isfinite(anchor):
        return []
    grid = np.arange(last, end+STEP, STEP)
    tide = _design(grid-now) @ beta
    tide += (anchor-tide[0])*np.exp(-(grid-last)/LUNAR_DAY)
    if not np.isfinite(tide).all():
        return []
    return list(zip(grid[1:].tolist(), tide[1:].tolist()))


def _read(series, tails, source, site, quantity, start, end):
    rows = series(source, site, quantity, start, end)
    tail = tails.get((source, site, quantity))
    if tail:
        rows = rows + [(t,v) for t,v in tail if start <= t <= end and (not rows or t>rows[-1][0])]
    return rows


def window(stages, series, now, *, harmonic, limit=15*DAY):
    """Use only periods supported by every open boundary. Never add to a measured series."""
    end = now+limit
    tails, notes, seen = {}, [], set()
    for stage in stages:
        src = stage if stage.get("forecast") else stage.get("forecast_from", stage)
        quantity = src.get("quantity", "water_level_forecast")
        key = src["source"], src["site"], quantity
        if key in seen:
            continue
        seen.add(key)
        provided = series(*key, now, now+limit+3600)
        last = provided[-1][0] if provided else now
        if provided and harmonic and quantity == "water_level_forecast" and now < last < now+limit:
            history = series(*key[:2], "water_level", now-30*DAY, now)
            tail = continuation(history, now, provided[-1], now+limit)
            if tail:
                tails[key] = tail
                notes.append(f"{src['site']}: after {last}, the fitted local tide carries the last level "
                             "offset forward with a one-tidal-day decay. No new storm surge is predicted.")
                last = tail[-1][0]
        end = min(end, last)
    return max(now, end//STEP*STEP), partial(_read,series,tails), notes
