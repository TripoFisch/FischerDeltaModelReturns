"""Carrying a gauge's record past now with a flow forecast (specification 8.2).

Up to now the record is what the gauge measured. After now it follows the
forecast, shifted so it starts from the measured value: the gap between the two
at now is closed over the first day. Past the forecast's end, or where a gauge
has no forecast (such as a dam release), the last value is held.
"""

from __future__ import annotations

import functools
from collections.abc import Sequence


def on_grid(
    samples: Sequence[tuple[int, float | None]], t0: int, step: int, n: int, max_gap_s: int | None = None
) -> list[float | None]:
    """Samples resampled onto a regular grid, linear between them; None outside
    their span, and across any gap longer than `max_gap_s`."""
    pts = [(t, v) for t, v in samples if v is not None]
    out: list[float | None] = [None] * n
    j = 0
    for i in range(n):
        t = t0 + i * step
        while j + 1 < len(pts) and pts[j + 1][0] <= t:
            j += 1
        if not pts or t < pts[0][0] or t > pts[-1][0]:
            continue
        t1, v1 = pts[j]
        if t1 == t or j + 1 >= len(pts):
            out[i] = v1
        else:
            t2, v2 = pts[j + 1]
            if max_gap_s is not None and t2 - t1 > max_gap_s:
                continue
            out[i] = v1 + (v2 - v1) * (t - t1) / (t2 - t1)
    return out


def _first_supplied(values: Sequence[float | None], i_now: int) -> int | None:
    """Index that sets the forecast offset, even if the issue hour is absent."""
    return next((i for i in range(i_now, len(values)) if values[i] is not None), None)


def extend(
    measured: Sequence[float | None],
    forecast: Sequence[float | None] | None,
    i_now: int,
    n: int,
    blend_steps: int,
    floor: float | None = 0.0,
) -> tuple[list[float | None], int | None]:
    """The record on a grid of `n` steps: measured up to `i_now`, forecast after.

    Returns the series and the last step the forecast covers (None if it covers
    nothing after now). Measured gaps before now are left for the model to fill.
    The forecast is kept at or above `floor` (flows; None for no floor).
    """
    out: list[float | None] = list(measured[: i_now + 1]) + [None] * (n - i_now - 1)
    m_now = next((v for v in reversed(out[: i_now + 1]) if v is not None), None)
    if m_now is None:
        return out, None
    last, end = m_now, None
    if forecast is not None:
        first = _first_supplied(forecast, i_now)
        f_now = forecast[first] if first is not None else None
        offset = m_now - f_now if f_now is not None else 0.0
        for i in range(i_now + 1, min(n, len(forecast))):
            f = forecast[i]
            if f is None:
                continue
            w = max(0.0, 1.0 - (i - i_now) / blend_steps) if blend_steps > 0 else 0.0
            last = f + offset * w if floor is None else max(f + offset * w, floor)
            out[i], end = last, i
    last = m_now  # gaps before the first forecast hold the latest measured value
    for i in range(i_now + 1, n):  # hold past the forecast, and in its gaps
        if out[i] is None:
            out[i] = last
        else:
            last = out[i]
    return out, end


def river_join(
    measured: Sequence[float | None],
    supplied: Sequence[float | None],
    routed: Sequence[float | None],
    i_now: int,
    step: int,
    blend_s: int,
) -> dict:
    """Record the discharge inputs that distinguish a provider offset from a real trend.

    Use the same issue anchor as extend, including a delayed first forecast.
    The supplied value can be missing at the end of the blend. Preserve that
    absence separately from the value carried forward on the routing grid.
    """
    anchor = next((v for v in reversed(measured[:i_now + 1]) if v is not None), None)
    first = _first_supplied(supplied, i_now)
    if first is None or anchor is None:
        return {}
    end = min(i_now + blend_s // step, len(routed) - 1)
    return {
        "measured_m3_s": anchor,
        "forecast_anchor_m3_s": supplied[first],
        "anchor_lead_s": (first - i_now) * step,
        "check_lead_s": (end - i_now) * step,
        "forecast_at_check_m3_s": supplied[end] if end < len(supplied) else None,
        "joined_at_check_m3_s": routed[end],
    }


def extend_provenance(
    measured: Sequence[float | None],
    forecast: Sequence[float | None] | None,
    i_now: int,
    n: int,
) -> list[str]:
    """Per-step forcing policy labels *before* `extend` or `filled` erases missingness (#267)."""
    head = list(measured[: i_now + 1])
    m_now = next((v for v in reversed(head) if v is not None), None)
    labels = ["supplied_measured" if v is not None else "missing_measured" for v in head]
    if m_now is None:
        return labels + ["missing"] * max(0, n - len(labels))
    last_fc = None
    if forecast is not None:
        for i in range(i_now + 1, min(n, len(forecast))):
            if forecast[i] is not None:
                last_fc = i
    for i in range(i_now + 1, n):
        has_fc = forecast is not None and i < len(forecast) and forecast[i] is not None
        if has_fc:
            labels.append("supplied_forecast")
        elif last_fc is not None and i < last_fc:
            labels.append("held_gap")
        else:
            labels.append("held_tail")
    return labels


def repeat_last_day_provenance(labels: Sequence[str], last: int, per_day: int) -> list[str]:
    """Update per-step provenance labels when `repeat_last_day` fills `i > last` (#267)."""
    out = list(labels)
    if last + 1 < per_day:
        return out
    for i in range(last + 1, len(out)):
        src = out[i - per_day * ((i - last - 1) // per_day + 1)]
        out[i] = "missing" if src in ("missing", "missing_measured") else "repeated"
    return out


def repeat_last_day(series: Sequence[float | None], last: int, per_day: int) -> list[float | None]:
    """Past step `last`, the day up to it over again, and again: a series with
    a daily cycle, such as the weather, carried on past its forecast without
    freezing one moment of the day."""
    out = list(series)
    if last + 1 < per_day:
        return out
    for i in range(last + 1, len(out)):
        out[i] = out[i - per_day * ((i - last - 1) // per_day + 1)]
    return out


def fit_tide(
    observed: Sequence[float | None], predicted: Sequence[float | None], step: int, max_shift_steps: int = 8
) -> tuple[float, float, float] | None:
    """How a gauge's water level follows a nearby station's tide predictions:
    (shift in steps, scale, offset), so that observed(i) ~ scale * predicted(i -
    shift) + offset. The shift comes from the peak of the cross-correlation
    (either way), then scale and offset by least squares. River flow damps
    and delays the tide, and the two stations are not the same place, so all
    three are fitted to the recent record. None if too little overlaps."""
    import fdmr_py

    both = [i for i in range(min(len(observed), len(predicted))) if observed[i] is not None and predicted[i] is not None]
    if len(both) < 96:
        return None
    lo, hi = both[0], both[-1] + 1
    obs = [observed[i] for i in range(lo, hi)]
    pre = [predicted[i] for i in range(lo, hi)]
    if any(v is None for v in obs) or any(v is None for v in pre):
        # Bridge short gaps so the correlation sees an even series.
        obs, pre = _bridge(obs), _bridge(pre)
    late = fdmr_py.cross_correlation_peak(pre, obs, float(step), max_shift_steps)  # observed after predicted
    early = fdmr_py.cross_correlation_peak(obs, pre, float(step), max_shift_steps)
    if late is None or early is None:
        return None
    shift = late[0] / step if late[1] >= early[1] else -early[0] / step
    sp = shifted(pre, shift)
    pairs = [(p, o) for p, o in zip(sp, obs) if p is not None and o is not None]
    n = len(pairs)
    mp, mo = sum(p for p, _ in pairs) / n, sum(o for _, o in pairs) / n
    var = sum((p - mp) ** 2 for p, _ in pairs)
    scale = sum((p - mp) * (o - mo) for p, o in pairs) / var if var > 0 else 1.0
    return shift, scale, mo - scale * mp


def shifted(series: Sequence[float | None], shift: float) -> list[float | None]:
    """series(i - shift), linear between samples; None where it would fall outside."""
    out: list[float | None] = []
    for i in range(len(series)):
        x = i - shift
        j = int(x // 1)
        f = x - j
        if j < 0 or j + 1 >= len(series) or series[j] is None or series[j + 1] is None:
            out.append(series[j] if 0 <= j < len(series) and f == 0 else None)
        else:
            out.append(series[j] * (1 - f) + series[j + 1] * f)
    return out


def _bridge(s: Sequence[float | None]) -> list[float]:
    out = list(s)
    last = next((v for v in out if v is not None), 0.0)
    for i, v in enumerate(out):
        if v is None:
            out[i] = last
        else:
            last = v
    return out  # type: ignore[return-value]


# What a hindcast's inputs are, said once (#74), for index.json and the nightly log.
HINDCAST_NOTE = ("measured inputs as they stand in the store now (a value fetched or revised after the "
                 "hindcast's time is used as revised: the store keeps the latest version of each); river "
                 "forecasts the River Forecast Center's issue in force at the time where it was kept (kept "
                 "from 26 Nov 2026), otherwise held; release rules and weather forecasts held")


@functools.lru_cache(maxsize=None)
def adapter(source: str):
    """The adapter module of a data source (fdmr_adapters.<name>, whose SOURCE
    is `source`), or None. Engine code reads a source's forecasts and levels
    through it, so a new forecast source is an adapter, not an edit here (#180)."""
    import importlib
    import pkgutil

    import fdmr_adapters

    guess = source.replace("-", "_")
    names = [guess] + [m.name for m in pkgutil.iter_modules(fdmr_adapters.__path__) if m.name != guess]
    for name in names:
        try:
            mod = importlib.import_module(f"fdmr_adapters.{name}")
        except Exception:  # an adapter whose own dependencies are not installed here: not this source
            continue
        if getattr(mod, "SOURCE", None) == source:
            return mod
    return None


def river_forecast(store, spec: dict | None, site: str, t0: int, step: int, n: int, now: int, end: int,
                   hindcast: bool) -> tuple[list[float | None] | None, str | None]:
    """A gauge's flow forecast on the grid (t0, step, n) and who made it, from
    the adapter of the forecast's source (`spec["source"]`: its
    `river_forecast` and `FORECAST_WHO`); (None, None) where there is none,
    or the source's adapter publishes no forecast."""
    mod = adapter(spec["source"]) if spec and spec.get("source") else None
    if mod is None or not hasattr(mod, "river_forecast"):
        return None, None
    pts = mod.river_forecast(store, spec, site, now, end, hindcast)
    if not pts:
        return None, None
    return on_grid(pts, t0, step, n, getattr(mod, "MAX_GAP_S", None)), mod.FORECAST_WHO.format(**spec)


def forecast_issued(store, spec: dict, site: str, parameter: str, *, now: int | None = None):
    """The forecast in use's newest value and its fetch time (Store.latest):
    the adapter's own `forecast_issued` where it keeps its forecast apart,
    else the gauge's `<parameter>_forecast` series."""
    mod = adapter(spec["source"])
    if mod is not None and hasattr(mod, "forecast_issued"):
        return mod.forecast_issued(store, spec, site, parameter, now=now)
    return store.latest(spec["source"], site, f"{parameter}_forecast")


def level_on_datum(source: str) -> str | None:
    """The parameter in which a source reports water level against the
    region's datum (its adapter's LEVEL_ON_DATUM), or None."""
    mod = adapter(source)
    return getattr(mod, "LEVEL_ON_DATUM", None) if mod else None


def cnrfc_forecast(store, fc: dict, t0: int, step: int, n: int, now: int, end: int, hindcast: bool) -> list[float | None] | None:
    """A River Forecast Center forecast at `fc["point"]` on the grid (t0,
    step, n), or None: live, the latest fetched; in a hindcast, the issue that
    was in force at `now`, if it was archived (`fc["group"]`). One rule for
    the rivers and the Delta (#74): fdmr_adapters.cnrfc.river_forecast."""
    from fdmr_adapters import cnrfc

    pts = cnrfc.river_forecast(store, fc, fc.get("point", ""), now, end, hindcast)
    return on_grid(pts, t0, step, n, cnrfc.MAX_GAP_S) if pts else None
