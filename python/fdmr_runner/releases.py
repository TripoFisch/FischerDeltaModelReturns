"""A dam's release forecast where its operator publishes no schedule for the
gauge below it (issue #21; region.toml, a release gauge's `release_rule`).

Two ways, in this order:

- `release_forecast`: the River Forecast Center (ref:cnrfc) publishes a release forecast
  for a dam upstream of the gauge (a point ending in R, such as a reservoir's
  regulated outflow). The gauge's release follows its changes: today's
  measured release, plus the forecast less the forecast's value now.
- `reservoir` with `report` and `inflow`: the flood-control rule. From the
  reservoir's storage now (CDEC), its top of conservation (ref:usace_fcr; the US Army Corps
  of Engineers' daily report: the most it may hold, the rest kept for
  floods; held at the latest day's value) and its forecast inflow (the River
  Forecast Center), advance storage from the issue time. Pass only the
  excess during a step that fills the pool. Once full, pass all inflow
  above today's release. Add the increase to the downstream gauge.
  A drop in inflow can reopen space. Keep any initial excess until this
  happens, since operator drawdown schedules are unavailable. Stop the
  calculation at the first missing inflow and hold the last release.

Either way the gauge's release never falls below today's (the rule only ever
forces releases up), and how it was made is recorded for the cycle's
assumptions.
"""

from __future__ import annotations

import numpy as np
from fdmr_adapters import cnrfc
from fdmr_store import Store

from .forecast import on_grid

DAY = 86_400


REPORT_AGE_DAYS = 4  # the flood-control report and the release, daily, still used this old: a long weekend (FDMR's choice)
STORAGE_AGE_DAYS = 2  # the reservoir's storage, reported hourly or daily, still used this old (FDMR's choice)


def _forecast_grid(store: Store, point: str, t0: int, step: int, n: int, now: int) -> np.ndarray | None:
    # Include the next hourly value for a final partial hour on the river grid.
    end = t0 + (n - 1) * step
    fv = cnrfc.live_series(store, point, now, end + cnrfc.MAX_GAP_S + 1)
    if not fv:
        return None
    return np.array([np.nan if v is None else v for v in on_grid([(v.t, v.value) for v in fv], t0, step, n, cnrfc.MAX_GAP_S)], dtype=float)


def rule_forecast(store: Store, rule: dict, gauge_now: float, t0: int, step: int, n: int, i_now: int, now: int) -> tuple[list | None, dict]:
    """The gauge's release on the grid (None before now, the forecast after),
    and the record of how it was made."""
    out: list = [None] * n
    if "release_forecast" in rule:
        p = rule["release_forecast"]["point"]
        f = _forecast_grid(store, p, t0, step, n, now)
        if f is None or not np.isfinite(f[i_now:]).any():
            return None, {"how": f"held: the River Forecast Center's release forecast {p} has nothing ahead"}
        f_now = f[i_now] if np.isfinite(f[i_now]) else f[i_now:][np.isfinite(f[i_now:])][0]
        for i in range(i_now, n):
            if np.isfinite(f[i]):
                out[i] = max(gauge_now, gauge_now + (f[i] - f_now))
        rises = max((x for x in out[i_now:] if x is not None), default=gauge_now) - gauge_now
        return out, {"how": f"follows the River Forecast Center's release forecast {p} upstream (its changes added to today's release)",
                     "largest_rise_m3s": round(float(rises), 2)}
    site = rule["reservoir"]
    # Where the reservoir's figures come from: the rule says (region.toml), not the engine (#66).
    toc = store.last_value(rule["flood_pool_source"], site, "top_of_conservation", now - REPORT_AGE_DAYS * DAY, now + 1)
    storage = store.last_value(rule["reservoir_source"], site, "reservoir_storage", now - STORAGE_AGE_DAYS * DAY, now + 1)
    release = store.last_value(rule["reservoir_source"], site, "reservoir_outflow", now - REPORT_AGE_DAYS * DAY, now + 1)
    inflow = _forecast_grid(store, rule["inflow"]["point"], t0, step, n, now)
    if toc is None or storage is None or release is None or inflow is None:
        missing = [k for k, v in (("top of conservation", toc), ("storage", storage), ("release", release), ("inflow forecast", inflow)) if v is None]
        return None, {"how": f"held: no {', '.join(missing)} for the flood-control rule"}
    s = storage.value
    r0 = release.value
    space0 = toc.value - s
    least = space0
    reached_at = now if space0 <= 0 else None
    # Storage is known at issue. Each subsequent release is the mean over
    # the interval ending at i. Anchor the issue to the measured river so
    # the standard forecast join cannot subtract a second offset.
    out[i_now] = gauge_now
    for i in range(i_now + 1, n):
        if not np.isfinite(inflow[i]):
            break  # Storage after a gap cannot be reconstructed from later inflows.
        net = float(inflow[i]) - r0
        room = max(0.0, toc.value - s)
        retained = min(net * step, room)
        if reached_at is None and net > 0 and net * step >= room:
            reached_at = round(t0 + (i - 1) * step + room / net)
        # Pass just the excess on the crossing step. Existing encroachment
        # remains until a lower inflow actually creates space.
        extra = (net * step - retained) / step
        s += retained
        least = min(least, toc.value - s)
        out[i] = gauge_now + extra
    if i_now + 1 >= n or out[i_now + 1] is None:
        return None, {"how": "held: no continuous forecast inflow from the start of the flood-control rule"}
    ends = max((i for i in range(i_now, n) if out[i] is not None), default=None)
    rec = {"how": ("flood-control rule: storage reaches its top of conservation, so the release rises to at least the inflow"
                   if reached_at is not None else "flood-control rule: storage stays below its top of conservation over the inflow forecast, so the release is held"),
           "reservoir": site, "flood_space_m3": round(space0), "least_flood_space_m3": round(least),
           "inflow_forecast": rule["inflow"]["point"], "top_of_conservation_from": toc.t,
           **({"reaches_top_at": reached_at} if reached_at is not None else {}),
           **({"forecast_ends": int(t0 + ends * step)} if ends is not None else {})}
    return out, rec
