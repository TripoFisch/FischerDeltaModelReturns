"""The standard measures (issue #103): one set, used by every check of the
model against measurements, so that every check reports the same numbers in
the same way.

Conventions, for every function here:
- `observed` and `modelled` are paired values at the same times; a pair with
  a missing value (None or NaN) on either side is dropped.
- The error is modelled less observed: a positive bias is a model too high.
  (The prediction ledger, fdmr_runner.ledger, stores its misfit the other way
  round, measured less predicted; `ledger_measures` turns it round.)
- An undefined measure (too few pairs, no variance) is None, never NaN, so
  every result can be written as JSON.

The measures:
- `bias`, mean error; `rmse`, root-mean-square error; `crmse`, the centred
  RMS error (the RMS of the error after each series' mean is taken off);
- `correlation`, Pearson's r;
- `nse`, the Nash-Sutcliffe efficiency, 1 - SSE / the observed variance's
  sum (Nash and Sutcliffe 1970, ref:nash1970): 1 is perfect, 0 no better
  than the observed mean;
- `kge`, the Kling-Gupta efficiency, 1 - sqrt((r-1)^2 + (alpha-1)^2 +
  (beta-1)^2), alpha the ratio of standard deviations and beta of means
  (Gupta et al. 2009, ref:gupta2009, eq. 9). Its beta
  means nothing where the observed mean is near zero (a tidal flow), so it
  is None where |mean| is less than a hundredth of the standard deviation;
- `willmott`, Willmott's index of agreement d, 1 - SSE / sum((|m - obar| +
  |o - obar|)^2) (Willmott 1981, ref:willmott1981), 0 to 1, the skill measure
  the estuary-model literature reports;
- `central_frequency`, the share of errors within a tolerance (NOAA's
  standard for its forecast systems, CF; Hess et al. 2003, ref:hess2003);
- `skill_vs`, 1 - RMSE / the RMSE of a baseline on the same pairs
  (persistence, climatology, the unmodified source model): above 0 the model
  beats the baseline;
- `timing`, the lag, s, at which the modelled series best matches the
  observed one, by cross-correlation (positive: the model is late);
- `tidal_phase`, each tidal constituent's amplitude ratio and phase error,
  degrees and minutes (positive: the model is late), by a least-squares fit
  of the constituents (the classical harmonic method; frequencies as T_TIDE
  tabulates them, Pawlowicz et al. 2002, ref:pawlowicz2002).

`standard` gives all the scalar measures at once; `compare` gives them for
the raw series and, apart, for the tidally filtered series (Godin's filter,
ref:godin1972, the engine's own: fdmr_math::signal::godin through fdmr_py),
with the timing and the tidal phase where asked.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np

# Tidal constituents' speeds, degrees per hour (T_TIDE's table, ref:pawlowicz2002).
CONSTITUENTS = {
    "M2": 28.9841042,
    "S2": 30.0,
    "N2": 28.4397295,
    "K2": 30.0821373,
    "K1": 15.0410686,
    "O1": 13.9430356,
    "P1": 14.9589314,
    "Q1": 13.3986609,
}

# The order measures are reported in, everywhere (the validation report's columns).
STANDARD = ("n", "bias", "rmse", "crmse", "correlation", "nse", "kge", "willmott")

Values = Sequence[float | None] | np.ndarray


def pairs(observed: Values, modelled: Values) -> tuple[np.ndarray, np.ndarray]:
    """The pairs with a value on both sides, as two float arrays."""
    o = np.asarray([np.nan if v is None else v for v in observed], dtype=float)
    m = np.asarray([np.nan if v is None else v for v in modelled], dtype=float)
    if o.shape != m.shape:
        raise ValueError(f"observed and modelled differ in length: {o.size} and {m.size}")
    keep = np.isfinite(o) & np.isfinite(m)
    return o[keep], m[keep]


def _f(x: float) -> float | None:
    return float(x) if np.isfinite(x) else None


def bias(observed: Values, modelled: Values) -> float | None:
    """Mean of modelled less observed."""
    o, m = pairs(observed, modelled)
    return _f((m - o).mean()) if o.size else None


def rmse(observed: Values, modelled: Values) -> float | None:
    """Root-mean-square of modelled less observed."""
    o, m = pairs(observed, modelled)
    return _f(np.sqrt(((m - o) ** 2).mean())) if o.size else None


def crmse(observed: Values, modelled: Values) -> float | None:
    """The centred RMS error: the RMS of the error once each series' mean is
    taken off, so rmse^2 = bias^2 + crmse^2."""
    o, m = pairs(observed, modelled)
    return _f(np.sqrt((((m - m.mean()) - (o - o.mean())) ** 2).mean())) if o.size else None


def correlation(observed: Values, modelled: Values) -> float | None:
    """Pearson's r; None with fewer than 3 pairs or no variance."""
    o, m = pairs(observed, modelled)
    if o.size < 3 or o.std() == 0 or m.std() == 0:
        return None
    return _f(np.corrcoef(o, m)[0, 1])


def nse(observed: Values, modelled: Values) -> float | None:
    """Nash-Sutcliffe efficiency (ref:nash1970)."""
    o, m = pairs(observed, modelled)
    var = ((o - o.mean()) ** 2).sum() if o.size else 0.0
    return _f(1 - ((m - o) ** 2).sum() / var) if var > 0 else None


def kge(observed: Values, modelled: Values) -> float | None:
    """Kling-Gupta efficiency (ref:gupta2009, eq. 9)."""
    c = kge_parts(observed, modelled)
    return None if c is None else c["kge"]


def kge_parts(observed: Values, modelled: Values) -> dict | None:
    """The Kling-Gupta efficiency with its three parts: r, alpha (sd ratio)
    and beta (mean ratio). None where beta means nothing (|mean| < sd/100)."""
    o, m = pairs(observed, modelled)
    r = correlation(o, m)
    if r is None or abs(o.mean()) < o.std() / 100:
        return None
    alpha, beta = m.std() / o.std(), m.mean() / o.mean()
    return {"kge": _f(1 - math.sqrt((r - 1) ** 2 + (alpha - 1) ** 2 + (beta - 1) ** 2)),
            "r": r, "alpha": _f(alpha), "beta": _f(beta)}


def willmott(observed: Values, modelled: Values) -> float | None:
    """Willmott's index of agreement d (ref:willmott1981)."""
    o, m = pairs(observed, modelled)
    if not o.size:
        return None
    ob = o.mean()
    pot = ((np.abs(m - ob) + np.abs(o - ob)) ** 2).sum()
    return _f(1 - ((m - o) ** 2).sum() / pot) if pot > 0 else None


def central_frequency(observed: Values, modelled: Values, tolerance: float) -> float | None:
    """The share of pairs whose error is within +-tolerance (ref:hess2003)."""
    o, m = pairs(observed, modelled)
    return _f((np.abs(m - o) <= tolerance).mean()) if o.size else None


def skill_vs(observed: Values, modelled: Values, baseline: Values) -> float | None:
    """1 - RMSE(model) / RMSE(baseline), on the times all three have a value."""
    o = np.asarray([np.nan if v is None else v for v in observed], dtype=float)
    m = np.asarray([np.nan if v is None else v for v in modelled], dtype=float)
    b = np.asarray([np.nan if v is None else v for v in baseline], dtype=float)
    keep = np.isfinite(o) & np.isfinite(m) & np.isfinite(b)
    rb = rmse(o[keep], b[keep])
    rm = rmse(o[keep], m[keep])
    return _f(1 - rm / rb) if rb and rm is not None else None


def standard(observed: Values, modelled: Values) -> dict:
    """Every scalar measure, in the order STANDARD, with the observed and
    modelled means for scale."""
    o, m = pairs(observed, modelled)
    out = {"n": int(o.size), "bias": bias(o, m), "rmse": rmse(o, m), "crmse": crmse(o, m),
           "correlation": correlation(o, m), "nse": nse(o, m), "kge": kge(o, m), "willmott": willmott(o, m)}
    out["observed_mean"] = _f(o.mean()) if o.size else None
    out["modelled_mean"] = _f(m.mean()) if o.size else None
    return out


def timing(observed: Values, modelled: Values, step_s: float, max_lag_s: float) -> dict | None:
    """The lag at which modelled best matches observed, by cross-correlation
    of the two series' anomalies over the samples both have, s (positive: the
    model is late), with the correlation there. Both series regularly spaced
    `step_s` apart, the same times; searched to +-max_lag_s."""
    o = np.asarray([np.nan if v is None else v for v in observed], dtype=float)
    m = np.asarray([np.nan if v is None else v for v in modelled], dtype=float)
    if o.shape != m.shape:
        raise ValueError("observed and modelled differ in length")
    best = None
    for k in range(-int(max_lag_s // step_s), int(max_lag_s // step_s) + 1):
        a, b = (o[: o.size - k], m[k:]) if k >= 0 else (o[-k:], m[: m.size + k])
        keep = np.isfinite(a) & np.isfinite(b)
        if keep.sum() < 3:
            continue
        r = correlation(a[keep], b[keep])
        if r is not None and (best is None or r > best[1]):
            best = (k, r)
    return None if best is None else {"lag_s": best[0] * step_s, "correlation": best[1]}


def harmonics(t_s: Values, x: Values, names: Sequence[str] = ("M2", "S2", "N2", "K1", "O1")) -> dict:
    """Each constituent's amplitude and phase, degrees, fitted by least squares
    with a mean: x = mean + sum A cos(w t - phi), t in seconds from any fixed
    epoch (only phase differences on one epoch mean anything)."""
    t = np.asarray(t_s, dtype=float)
    v = np.asarray([np.nan if e is None else e for e in x], dtype=float)
    keep = np.isfinite(t) & np.isfinite(v)
    t, v = t[keep], v[keep]
    w = [math.radians(CONSTITUENTS[n]) / 3600.0 for n in names]
    cols = [np.ones_like(t)] + [f(wi * t) for wi in w for f in (np.cos, np.sin)]
    coef, *_ = np.linalg.lstsq(np.column_stack(cols), v, rcond=None)
    out = {"mean": float(coef[0])}
    for i, n in enumerate(names):
        a, b = coef[1 + 2 * i], coef[2 + 2 * i]
        out[n] = {"amplitude": float(math.hypot(a, b)), "phase_deg": float(math.degrees(math.atan2(b, a)) % 360)}
    return out


def tidal_phase(t_s: Values, observed: Values, modelled: Values,
                names: Sequence[str] = ("M2", "S2", "N2", "K1", "O1")) -> dict:
    """Per constituent, the modelled amplitude over the observed and the phase
    error, degrees and minutes (positive: the model is late), on the times
    both have a value. A fit needs at least a spring-neap cycle (15 days) to
    separate M2 from S2 and N2, and a month for K1 from P1."""
    t = np.asarray(t_s, dtype=float)
    o = np.asarray([np.nan if v is None else v for v in observed], dtype=float)
    m = np.asarray([np.nan if v is None else v for v in modelled], dtype=float)
    keep = np.isfinite(o) & np.isfinite(m) & np.isfinite(t)
    ho, hm = harmonics(t[keep], o[keep], names), harmonics(t[keep], m[keep], names)
    out = {}
    for n in names:
        dphi = (hm[n]["phase_deg"] - ho[n]["phase_deg"] + 180) % 360 - 180
        a = ho[n]["amplitude"]
        out[n] = {"amplitude_observed": a, "amplitude_ratio": hm[n]["amplitude"] / a if a > 0 else None,
                  "phase_error_deg": dphi, "phase_error_min": dphi / CONSTITUENTS[n] * 60}
    return out


def tidally_filtered(x: Values, per_hour: float) -> np.ndarray:
    """Godin's filter (ref:godin1972), the engine's own (fdmr_py.godin): the
    subtidal part of a series sampled per_hour times an hour; NaN where the
    filter cannot fully average."""
    import fdmr_py  # the bindings: the filter is not copied here

    v = [math.nan if e is None else float(e) for e in x]
    return np.asarray(fdmr_py.godin(v, per_hour), dtype=float)


def compare(observed: Values, modelled: Values, *, per_hour: float | None = None, t_s: Values | None = None,
            baseline: Values | None = None, max_lag_s: float | None = None, tides: bool = False) -> dict:
    """The standard measures of one check, raw and tidally filtered apart.

    - `raw`: `standard` on the series as they are;
    - `filtered`: the same after Godin's filter of both, when the series are
      regular at `per_hour` samples an hour (omitted otherwise);
    - `skill_vs_baseline`: `skill_vs` against `baseline`, raw (and filtered);
    - `timing`: the cross-correlation lag, searched to max_lag_s (needs per_hour);
    - `tides`: `tidal_phase` (needs t_s).
    """
    out: dict = {"raw": standard(observed, modelled)}
    if baseline is not None:
        out["skill_vs_baseline"] = {"raw": skill_vs(observed, modelled, baseline)}
    if per_hour:
        fo, fm = tidally_filtered(observed, per_hour), tidally_filtered(modelled, per_hour)
        out["filtered"] = standard(fo, fm)
        if baseline is not None:
            out["skill_vs_baseline"]["filtered"] = skill_vs(fo, fm, tidally_filtered(baseline, per_hour))
        if max_lag_s:
            out["timing"] = timing(observed, modelled, 3600.0 / per_hour, max_lag_s)
    if tides and t_s is not None:
        out["tides"] = tidal_phase(t_s, observed, modelled)
    return out


STEPS_S = (300, 600, 900, 1800, 3600)  # regular steps a station's readings are put on: each a divisor of an hour


def compare_readings(t_s: Values, observed: Values, modelled: Values, *, max_lag_s: float | None = None) -> dict:
    """`compare` for readings at their own times (a station's, each paired
    with the model at that moment), as the per-cycle checks have them (#132):
    the pairs are put on regular steps of the readings' own usual spacing
    (the median gap, to the nearest of STEPS_S) from the first, each at its
    nearest step, so raw and tidally filtered are reported apart. A step with
    no reading is a gap; the filter leaves out what a gap touches."""
    t = np.asarray(t_s, dtype=float)
    o = np.asarray([np.nan if v is None else v for v in observed], dtype=float)
    m = np.asarray([np.nan if v is None else v for v in modelled], dtype=float)
    keep = np.isfinite(t) & np.isfinite(o) & np.isfinite(m)
    t, o, m = t[keep], o[keep], m[keep]
    if t.size < 3:
        return {"raw": standard(o, m)}
    order = np.argsort(t)
    t, o, m = t[order], o[order], m[order]
    gap = float(np.median(np.diff(t))) or STEPS_S[0]
    step = min(STEPS_S, key=lambda s: abs(s - gap))
    k = np.rint((t - t[0]) / step).astype(np.int64)
    go, gm = np.full(k[-1] + 1, np.nan), np.full(k[-1] + 1, np.nan)
    go[k], gm[k] = o, m
    out = compare(go, gm, per_hour=3600.0 / step, max_lag_s=max_lag_s)
    out["step_s"] = step
    return out


def rounded(x, digits: int = 4):
    """Floats to `digits` significant figures, through dicts and lists, for publishing."""
    if isinstance(x, dict):
        return {k: rounded(v, digits) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rounded(v, digits) for v in x]
    if isinstance(x, float):
        return float(f"{x:.{digits}g}") if math.isfinite(x) else None
    return x


def ledger_measures(misfits: Values, observed: Values) -> dict:
    """The standard measures from the ledger's misfits (measured less
    predicted) and the readings they were measured against."""
    o = np.asarray([np.nan if v is None else v for v in observed], dtype=float)
    d = np.asarray([np.nan if v is None else v for v in misfits], dtype=float)
    return standard(o, o - d)
