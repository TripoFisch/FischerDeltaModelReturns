"""Carrying a 2D field past the end of its forecast (specification 7.3).

At every node, each of u, v and the water level is fitted, by least squares
over a long record of past fields, to

    f(t) = a0 + b q(t) + e_x S_x(t) + e_y S_y(t) + sum_k [ c_k cos(w_k t) + s_k sin(w_k t) ]

where q is the river outflow into the estuary (m3/s), w_k the speeds of the
tidal constituents below, and S the wind's pseudo-stress remembered over the
past hours (below). The tides carry the water back and forth; the b q term is
the net drift that grows with outflow, which in an estuary's upper bays matters
as much as the tide; the wind term is the drift the wind drives, which on the
open coast outside the estuary is most of the current that is not tide.

The wind term (issue #106). Over a continental shelf the currents that are not
tidal follow the wind stress, above all its alongshore part, and lag it by
hours to a day (Winant, Beardsley and Davis 1987, ref:winant1987, and Largier,
Magnell and Winant 1993, ref:largier1993, off northern California, where they
regressed the subtidal currents on the wind stress). The stress goes as the
wind speed times the wind (bulk formula, Large and Pond 1981, ref:large1981),
so the regressor is the pseudo-stress W|W| (m2/s2) at one place, the region's
choice. Its lag is the response of a slab of water with linear bottom friction,
du/dt = tau/(rho H) - u/T (Csanady 1982, ref:csanady1982, ch. 7): the current
is the stress remembered with weight exp(-age/T), so S is the pseudo-stress so
filtered, causally (only the past), with T the region's `memory_h`. Both
components are fitted, so each node finds its own direction of response; no
coastline angle is set. Where no wind is known (past the wind's forecast), S
relaxes from its last value to the year's mean with the same memory.

Constituent speeds are the standard astronomical ones (degrees per mean solar
hour; Schureman 1958, ref:schureman1958, *Manual of Harmonic Analysis and Prediction of Tides*,
US Coast and Geodetic Survey Special Publication 98). The 18.6-year nodal
modulation of each constituent is left out: fitted over the year just past and
used for the two weeks after it, it changes by well under 1%. The record may be
sampled every 2 hours (Nyquist period 4 hours): every constituent here is
slower than that; the sixth-diurnal tides are left out for that reason.
Seasonal constituents (Sa, Ssa) are left out too: over one year they cannot be
told apart from the seasons of the outflow itself.

Past the forecast's end the fitted field takes over, plus the recent
non-tidal offset (`anomaly`, applied by `carry_anomaly`): the fit's mean miss
over the last days before the end. For water level (`level`), that offset is
carried on unchanged because a constant yearly mean cannot follow slow steric
changes of sea level: in San Francisco Bay NOAA's mean level rose from about
0.1 m in winter 2025-26 to 0.4 m in autumn 2026 (checked 25 Nov 2026), and
without the offset a 14-day hindcast was 0.3 m low throughout. For currents
(`u`, `v`), any recent subtidal residual not driven by ongoing wind stress or
river outflow spins down by the same linear bottom-friction slab law
`exp(-hours_after / velocity_decay_h)` (Csanady 1982, ref:csanady1982, ch. 7)
instead of freezing a transient 3-day eddy across two weeks. The extended field
is then joined to the forecast's last hour over `blend_h` hours.

How much the wind term adds is measured on every refit (`held_out`): fitted
without the last weeks of the record, with and without the wind, and scored on
those weeks.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# Degrees per mean solar hour (Schureman 1958).
SPEEDS = {
    "M2": 28.9841042, "S2": 30.0000000, "N2": 28.4397295, "K2": 30.0821373, "2N2": 27.8953548,
    "K1": 15.0410686, "O1": 13.9430356, "P1": 14.9589314, "Q1": 13.3986609,
    "M4": 57.9682084, "MS4": 58.9841042, "MN4": 57.4238337, "MK3": 44.0251729,
    "Mf": 1.0980331, "MSf": 1.0158958,
}
EPOCH = 946_684_800  # 2000-01-01T00:00Z: phases are reckoned from here
# The constituents in order of their usual size, for `resolvable`: the largest
# keeps its place where two cannot be told apart.
BY_SIZE = ("M2", "K1", "S2", "O1", "N2", "P1", "K2", "Q1", "2N2", "M4", "MS4", "MN4", "MK3", "Mf", "MSf")


def resolvable(span_h: float, every_h: float, names: Sequence[str] = BY_SIZE) -> tuple[str, ...]:
    """The constituents a record `span_h` hours long, sampled every `every_h`
    hours, can fit: by Rayleigh's criterion two are told apart only if their
    frequencies differ by at least one cycle over the record (Godin 1972,
    ref:godin1972), so of two closer than that the smaller (later in `names`)
    is left out; and none whose period is under 2.5 samples, too near the
    record's Nyquist period to be fitted well (FDMR's choice: a 3-hourly
    record keeps MK3, 8.2 h, and leaves out the quarter-diurnal tides, 6.1-6.3
    h). A record sampled every 2 hours for a year keeps them all."""
    kept: list[str] = []
    for n in names:
        f = SPEEDS[n] / 360.0  # cycles per hour
        if 1.0 / f < 2.5 * every_h:
            continue
        if all(abs(f - SPEEDS[k] / 360.0) * span_h >= 1.0 for k in kept):
            kept.append(n)
    return tuple(kept)
Q_SCALE = 1000.0  # outflow in thousands of m3/s, so the columns are of a size
S_SCALE = 100.0  # pseudo-stress in hundreds of m2/s2 (a 10 m/s wind), likewise


def pseudo_stress(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The wind's pseudo-stress W|W| (m2/s2), (n, 2), from its eastward and northward speed (m/s)."""
    u, v = np.asarray(u, dtype=float), np.asarray(v, dtype=float)
    s = np.hypot(u, v)
    return np.column_stack([u * s, v * s])


def remembered(t: np.ndarray, s: np.ndarray, memory_h: float, start: np.ndarray | None = None) -> np.ndarray:
    """The pseudo-stress s (n, 2) at times t (s, ascending) remembered with
    weight exp(-age / memory_h): the current of a slab with linear friction
    (the module's docstring), starting from `start` (default: the first
    value). Each step takes the mean of the step's two ends. A missing value
    (NaN) is taken as the last one known."""
    t = np.asarray(t, dtype=float)
    s = np.array(s, dtype=float)
    for i in range(len(s)):
        if not np.isfinite(s[i]).all():
            s[i] = s[i - 1] if i else 0.0
    out = np.empty_like(s)
    out[0] = s[0] if start is None else np.asarray(start, dtype=float)
    a = np.exp(-np.diff(t) / (memory_h * 3600.0))
    for i in range(1, len(t)):
        out[i] = out[i - 1] * a[i - 1] + (1 - a[i - 1]) * 0.5 * (s[i] + s[i - 1])
    return out


def design(t: np.ndarray, q: np.ndarray, names: Sequence[str] = tuple(SPEEDS), wind: np.ndarray | None = None) -> np.ndarray:
    """The least-squares design matrix: one row per time (s since 1970); with
    `wind`, the remembered pseudo-stress (n, 2), its two columns."""
    h = (np.asarray(t, dtype=float) - EPOCH) / 3600.0
    cols = [np.ones_like(h), np.asarray(q, dtype=float) / Q_SCALE]
    if wind is not None:
        w = np.asarray(wind, dtype=float) / S_SCALE
        cols += [w[:, 0], w[:, 1]]
    for n in names:
        w = np.radians(SPEEDS[n]) * h
        cols += [np.cos(w), np.sin(w)]
    return np.column_stack(cols)


@dataclass
class Fit:
    names: tuple[str, ...]
    coef: dict[str, np.ndarray]  # field -> (columns, nodes)
    skill: dict[str, np.ndarray]  # field -> share of each node's variance explained, 0 to 1
    t0: int
    t1: int
    memory_h: float | None = None  # the wind's memory; None: fitted without the wind
    wind_mean: np.ndarray | None = None  # the remembered pseudo-stress's mean over the record (2,)

    @property
    def has_wind(self) -> bool:
        return self.memory_h is not None

    def predict(self, t: np.ndarray, q: np.ndarray, wind: np.ndarray | None = None) -> dict[str, np.ndarray]:
        """The fitted fields at times t; `wind`, the remembered pseudo-stress
        there (n, 2), or the record's mean where not given."""
        if self.has_wind and wind is None:
            wind = np.tile(self.wind_mean, (len(np.atleast_1d(t)), 1))
        x = design(t, q, self.names, wind if self.has_wind else None)
        return {k: (x @ c).astype(np.float32) for k, c in self.coef.items()}

    def save(self, path: Path) -> None:
        extra = {"memory_h": self.memory_h, "wind_mean": self.wind_mean} if self.has_wind else {}
        np.savez(path, names=np.array(self.names), t0=self.t0, t1=self.t1, **extra,
                 **{f"coef_{k}": v for k, v in self.coef.items()}, **{f"skill_{k}": v for k, v in self.skill.items()})

    @staticmethod
    def load(path: Path) -> Fit:
        d = np.load(path)
        wind = "memory_h" in d.files
        return Fit(tuple(str(n) for n in d["names"]),
                   {k[5:]: d[k] for k in d.files if k.startswith("coef_")},
                   {k[6:]: d[k] for k in d.files if k.startswith("skill_")}, int(d["t0"]), int(d["t1"]),
                   float(d["memory_h"]) if wind else None, d["wind_mean"] if wind else None)


def fit(t: np.ndarray, q: np.ndarray, fields: Mapping[str, np.ndarray], names: Sequence[str] = tuple(SPEEDS),
        wind: np.ndarray | None = None, memory_h: float | None = None) -> Fit:
    """Fit each field (times x nodes) at every node. Nodes with a missing value
    at some time are fitted on the times they have. With `wind` (the
    pseudo-stress at the region's place, (n, 2), `pseudo_stress`) and
    `memory_h`, the wind term too."""
    s = remembered(t, wind, memory_h) if wind is not None and memory_h else None
    x = design(t, q, names, s)
    coef, skill = {}, {}
    for k, y in fields.items():
        y = np.asarray(y, dtype=float)
        ok = np.isfinite(y).all(axis=1)
        c, *_ = np.linalg.lstsq(x[ok], y[ok], rcond=None)
        resid = y[ok] - x[ok] @ c
        var = y[ok].var(axis=0)
        coef[k] = c
        skill[k] = np.where(var > 0, 1 - resid.var(axis=0) / np.where(var > 0, var, 1), 1.0)
    return Fit(tuple(names), coef, skill, int(np.min(t)), int(np.max(t)),
               memory_h if s is not None else None, s.mean(axis=0) if s is not None else None)


def held_out(t: np.ndarray, q: np.ndarray, fields: Mapping[str, np.ndarray], wind: np.ndarray, memory_h: float,
             test_days: float = 28.0, names: Sequence[str] = tuple(SPEEDS)) -> dict[str, dict[str, float]]:
    """The wind term's worth, judged on weeks it was not fitted to: fitted on
    all but the last `test_days`, with and without the wind, and scored on
    those days as the share of each node's variance there explained (median
    over the nodes, and the 90th percentile of the gain from the wind)."""
    t = np.asarray(t)
    test = t > t.max() - test_days * 86_400
    if test.sum() < 24 or (~test).sum() < 24 * 30:
        return {}
    s = remembered(t, wind, memory_h)
    out: dict[str, dict[str, float]] = {}
    for k, y in fields.items():
        y = np.asarray(y, dtype=float)
        scores = []
        for w in (None, s):
            x = design(t, q, names, w)
            ok = np.isfinite(y).all(axis=1)
            c, *_ = np.linalg.lstsq(x[ok & ~test], y[ok & ~test], rcond=None)
            yt = y[ok & test]
            var = yt.var(axis=0)
            scores.append(np.where(var > 0, 1 - (yt - x[ok & test] @ c).var(axis=0) / np.where(var > 0, var, 1), np.nan))
        out[k] = {"without_wind": round(float(np.nanmedian(scores[0])), 3), "with_wind": round(float(np.nanmedian(scores[1])), 3),
                  "gain_p90": round(float(np.nanpercentile(scores[1] - scores[0], 90)), 3)}
    return out


def join(forecast_last: Mapping[str, np.ndarray], predicted_at_last: Mapping[str, np.ndarray],
         predicted: Mapping[str, np.ndarray], hours_after: np.ndarray, blend_h: float = 6.0) -> dict[str, np.ndarray]:
    """The fitted field after the forecast's end, shifted to start from the
    forecast's last hour, the shift fading linearly over `blend_h` hours."""
    w = np.clip(1.0 - np.asarray(hours_after, dtype=float) / blend_h, 0.0, 1.0)[:, None]
    return {k: (predicted[k] + w * (forecast_last[k] - predicted_at_last[k])[None, :]).astype(np.float32) for k in predicted}


def anomaly(f: Fit, t: np.ndarray, q: np.ndarray, observed: Mapping[str, np.ndarray], wind: np.ndarray | None = None) -> dict[str, np.ndarray]:
    """The fit's mean miss over a recent stretch (times t, fields times x nodes;
    `wind`, the remembered pseudo-stress there): the slow, non-tidal part the
    fit leaves out. Over several tidal cycles the tidal part of the miss
    averages away."""
    p = f.predict(t, q, wind)
    return {k: np.nanmean(np.asarray(observed[k], dtype=float) - p[k], axis=0).astype(np.float32) for k in f.coef if k in observed}


def carry_anomaly(
    predicted: Mapping[str, np.ndarray],
    offset: Mapping[str, np.ndarray],
    hours_after: np.ndarray,
    velocity_decay_h: float | None = None,
    velocity_fields: Sequence[str] = ("u", "v"),
) -> dict[str, np.ndarray]:
    """Add the recent non-tidal `offset` to `predicted` at `hours_after` the
    forecast's end. Sea-level offsets persist (`weight = 1`); velocity offsets
    in `velocity_fields` relax as `exp(-max(hours_after, 0) / velocity_decay_h)`
    when `velocity_decay_h` is set (Csanady 1982, ref:csanady1982, ch. 7)."""
    if velocity_decay_h is not None and (not np.isfinite(velocity_decay_h) or velocity_decay_h < 0.0):
        raise ValueError("velocity_decay_h must be finite and >= 0, or None")
    h = np.asarray(hours_after, dtype=float)
    vset = set(velocity_fields)
    out: dict[str, np.ndarray] = {}
    for k, v in predicted.items():
        if k not in offset:
            out[k] = np.asarray(v, dtype=np.float32)
            continue
        off = np.asarray(offset[k], dtype=float)[None, :]
        if velocity_decay_h is None or k not in vset:
            w = 1.0
        elif velocity_decay_h == 0.0:
            w = (h <= 0.0).astype(float)[:, None]
        else:
            w = np.exp(-np.maximum(h, 0.0) / float(velocity_decay_h))[:, None]
        out[k] = (np.asarray(v, dtype=float) + w * off).astype(np.float32)
    return out
