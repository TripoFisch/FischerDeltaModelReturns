"""Storm runoff from an ungauged catchment: a virtual gauge's flow (issue #116).

The NRCS curve-number method, as the National Engineering Handbook gives it:

- Direct runoff from a storm's rain (NEH 630, chapter 10, eqs. 10-11 and
  10-13; ref:nrcs2004neh630ch10): with S the potential maximum retention,
  S = 25400 / CN - 254 (mm), and the initial abstraction Ia = 0.2 S,
  Q = (P - 0.2 S)^2 / (P + 0.8 S) for P > 0.2 S, else 0, with P the storm's
  rain so far and Q its runoff so far. A storm starts with rain after
  `DRY_GAP_H` hours without, and its curve number is set at its start.
- The curve number for the ground's wetness. Chapter 10 describes the storm-
  to-storm spread of a catchment's curve number as lognormal in S, with the
  average condition (ARC II) its median and the dry and wet conditions
  (ARC I and III) its 10 and 90 percent extremes (630.1001(d), "Curve
  number variability", and its figure 10-4, after Hjelmfelt 1991).
  Here the storm's place in that spread is the root zone's wetness against
  its own climate (SMAP Level 4's percentile, ref:smap_l4): ln S moves from
  ARC II's toward ARC I's or ARC III's in proportion to the normal quantile
  of that percentile, reaching them at 10 and 90. Wetness unknown: ARC II.
  The three curve numbers are each catchment's, from GCN250 (ref:gcn250).
  That the storm's curve number ranks as the root zone's wetness was FDMR's
  assumption, judged on 130 held-out storms with nothing fitted: it made the
  estimate worse than the average condition alone
  (tools/validation/virtual_gauges/results.md), so the runner uses the
  average condition (fdmr_runner.virtual). cn_for_wetness stays for that test.
- Its timing: the watershed lag method (NEH 630, chapter 15, eq. 15-4a;
  ref:nrcs2010neh630ch15), L = l^0.8 (S + 1)^0.7 / (1900 Y^0.5) hours, with
  l the longest flow path (ft), Y the mean land slope (%), S from ARC II's
  curve number (in), clipped to 50-95 as Mockus advises. The runoff of each
  hour is spread by the NRCS triangular unit hydrograph (NEH 630, chapter
  16, appendix 16A; ref:nrcs2007neh630ch16): rising to its peak in
  Tp = D/2 + L, falling to zero at 2.67 Tp, D the hour.

Storm runoff only: a creek's flow between storms (its base flow) is not given.

`storm_part` takes the storm part of a modelled flow, its flow above the
least of the hours before (FDMR's rule, judged on held-out storms in
tools/validation/virtual_gauges): how the National Water Model's flow, which
the region's virtual gauges take first (#151), is added without its base flow.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from statistics import NormalDist

IA_RATIO = 0.2  # Ia = 0.2 S (NEH 630.10 eq. 10-10): the curve numbers are made for it
DRY_GAP_H = 24  # hours without rain that end a storm (FDMR's choice: a day, the rain record's own step)
Z90 = NormalDist().inv_cdf(0.9)  # ARC I and III sit at the 10 and 90 percent points (NEH 630.10)
TRIANGLE_BASE = 2.67  # the triangular unit hydrograph's base over its time to peak (NEH 630.16 appendix 16A)
CN_LAG_RANGE = (50.0, 95.0)  # the lag equation's curve numbers (NEH 630.15, after Mockus 1961)
FT = 0.3048
MM_IN = 25.4


def retention_mm(cn: float) -> float:
    """S, the potential maximum retention (mm), from a curve number (NEH 630.10 eq. 10-13)."""
    return 25400.0 / cn - 254.0


def curve_number(retention: float) -> float:
    return 25400.0 / (retention + 254.0)


def cn_for_wetness(cn_dry: float, cn_avg: float, cn_wet: float, percentile: float | None) -> float:
    """The storm's curve number for the root zone's wetness percentile (0-100):
    ARC II's at the median, ARC I's at 10, ARC III's at 90, lognormal in S
    between and beyond. None: ARC II's."""
    if percentile is None:
        return cn_avg
    z = NormalDist().inv_cdf(min(0.99, max(0.01, percentile / 100.0)))
    s2 = math.log(retention_mm(cn_avg))
    side = retention_mm(cn_dry if z < 0 else cn_wet)
    s = s2 + abs(z) / Z90 * (math.log(side) - s2)
    return curve_number(math.exp(s))


def storm_runoff(rain_mm: Sequence[float], retention_at: Callable[[int], float]) -> list[float]:
    """Each step's direct runoff (mm) from each step's rain (mm). A storm
    begins with rain after DRY_GAP_H dry steps (the steps are hours);
    `retention_at(i)` gives its S (mm) at the step it begins."""
    out = [0.0] * len(rain_mm)
    p = q = 0.0
    s = None
    dry = DRY_GAP_H
    for i, r in enumerate(rain_mm):
        r = max(0.0, r or 0.0)
        if r <= 0:
            dry += 1
            if dry >= DRY_GAP_H:
                p = q = 0.0
                s = None
            continue
        if s is None:
            s = max(1e-6, retention_at(i))
        dry = 0
        p += r
        ia = IA_RATIO * s
        q_new = (p - ia) ** 2 / (p - ia + s) if p > ia else 0.0
        out[i] = q_new - q
        q = q_new
    return out


def lag_hours(flow_length_m: float, slope_pct: float, cn_avg: float) -> float:
    """The watershed lag (h), NEH 630.15 eq. 15-4a."""
    cn = min(CN_LAG_RANGE[1], max(CN_LAG_RANGE[0], cn_avg))
    s_in = 1000.0 / cn - 10.0
    return (flow_length_m / FT) ** 0.8 * (s_in + 1) ** 0.7 / (1900.0 * math.sqrt(max(slope_pct, 0.1)))


def unit_hydrograph(lag_h: float, step_h: float = 1.0) -> list[float]:
    """The NRCS triangular unit hydrograph for one step of runoff: each
    step's share of it, summing to 1."""
    tp = step_h / 2 + lag_h
    tb = TRIANGLE_BASE * tp

    def cum(t: float) -> float:  # the share passed by t
        if t <= 0:
            return 0.0
        if t <= tp:
            return (t / tp) ** 2 * tp / tb
        if t < tb:
            return 1.0 - ((tb - t) / (tb - tp)) ** 2 * (tb - tp) / tb
        return 1.0

    n = int(math.ceil(tb / step_h)) + 1
    w = [cum((k + 1) * step_h) - cum(k * step_h) for k in range(n)]
    total = sum(w)
    return [x / total for x in w]


def flow_m3s(runoff_mm: Sequence[float], area_km2: float, lag_h: float, step_h: float = 1.0) -> list[float]:
    """The catchment's storm flow at its outlet (m3/s), each step's runoff
    spread by the unit hydrograph."""
    uh = unit_hydrograph(lag_h, step_h)
    k = area_km2 * 1e6 / 1000.0 / (step_h * 3600.0)  # mm over the area in one step, as m3/s
    out = [0.0] * len(runoff_mm)
    for i, q in enumerate(runoff_mm):
        if q <= 0:
            continue
        for j, w in enumerate(uh):
            if i + j < len(out):
                out[i + j] += q * w * k
    return out


def storm_part(flow: Sequence[float | None], window: int) -> list[float | None]:
    """Each step's flow above the least of the `window` steps up to it: the
    storm part of a modelled flow whose own base flow cannot be trusted (#151;
    the National Water Model's at a small creek). None where there is no flow."""
    out: list[float | None] = []
    for i, q in enumerate(flow):
        if q is None:
            out.append(None)
            continue
        past = [v for v in flow[max(0, i - window):i + 1] if v is not None]
        out.append(max(0.0, q - min(past)))
    return out


JOIN_MODES = ("none", "shift", "scale")


def join_forecast(last: float | None, first: float | None, values: Sequence[float | None], leads_h: Sequence[float],
                  how: str = "shift", fade_h: float | None = None) -> list[float | None]:
    """A forecast's flows matched to the analysis where they join (#166).

    `last` is the analysis's flow at its last hour; `first` the forecast's at
    the first hour after it (its lead 1); `values` the forecast's flows at
    `leads_h` hours after the analysis's last hour. "shift" adds
    last - first; "scale" multiplies by last / first; "none" leaves them.
    With `fade_h`, the correction is whole at lead 1 and fades linearly to
    nothing at `fade_h` hours; without, it is whole throughout. Flows stay
    at or above zero. Nothing to match against (either end missing, or a
    zero first flow to scale): the forecast as it is."""
    if how not in JOIN_MODES:
        raise ValueError(f"join: {how!r} is not one of {JOIN_MODES}")
    if how == "none" or last is None or first is None or (how == "scale" and first <= 0.0):
        return list(values)
    out: list[float | None] = []
    for v, lead in zip(values, leads_h):
        if v is None:
            out.append(None)
            continue
        w = 1.0 if fade_h is None else min(1.0, max(0.0, (fade_h - lead) / (fade_h - 1.0)))
        out.append(max(0.0, v + (last - first) * w if how == "shift" else v * (1.0 + (last / first - 1.0) * w)))
    return out
