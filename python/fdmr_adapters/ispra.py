"""Public coastal sea-level, marine surge, wind, and drainage-basin adapter.

Reads real 1-minute IOC Sea Level Monitoring radar/pressure observations
for exterior sea-level stations, buckets them to 10-minute UTC intervals,
builds short-term harmonic plus subtidal marine-surge forecasts joined
continuously at the latest observation, and fetches hourly weather and
precipitation for coastal wind and Curve-Number catchment runoff.

No interior or gated stations are ever synthesized: only stations configured
with an explicit `ioc_code` fetch live sea-level observations.
"""

from __future__ import annotations

import json
import math
from collections.abc import Sequence
from datetime import datetime, timedelta, timezone

import numpy as np

from fdmr_store import Store, Value

from . import http

SOURCE = "ispra"
LEVEL_ON_DATUM = "water_level"
FORECAST_WHO = "ISPRA / IOC harmonic and marine surge forecast"

IOC_BASE = "https://www.ioc-sealevelmonitoring.org/service.php"
OPEN_METEO_MARINE = "https://marine-api.open-meteo.com/v1/marine"
OPEN_METEO_WEATHER = "https://api.open-meteo.com/v1/forecast"

STEP_10MIN = 600
DAY = 86_400
HOUR = 3_600
MIN_LEVEL_M = -2.5
MAX_LEVEL_M = 3.5

# Tidal and basin-seiche periods (hours) for OLS harmonic forecasting.
FULL_PERIODS_H = (
    12.4206012,  # M2
    12.0,        # S2
    12.6583482,  # N2
    11.9672348,  # K2
    23.9344696,  # K1
    25.8193417,  # O1
    24.0658902,  # P1
    21.5,        # primary longitudinal basin seiche mode
)
SHORT_PERIODS_H = (
    12.4206012,
    12.0,
    23.9344696,
    25.8193417,
)


def river_forecast(
    store: Store,
    spec: dict,
    site: str,
    now: int,
    end: int,
    hindcast: bool,
) -> list[tuple[int, float]] | None:
    """Stored discharge forecast from 3 hours before `now` to a day past `end`;
    returns None in a hindcast since live issues are not archived."""
    if hindcast:
        return None
    fv = store.values(SOURCE, site, "discharge_forecast", now - DAY, end + DAY)
    return [(v.t, v.value) for v in fv if v.t > now - 3 * HOUR] or None


def _default_get_json(url: str, timeout: float = 30.0):
    return http.get_json(url, timeout=timeout)


def _bucket_10min(samples: Sequence[tuple[int, float]], lag_s: float, start: int, end: int) -> list[Value]:
    """Shift timestamps by `lag_s`, average into 10-minute UTC buckets, and filter to `[start, end]`."""
    shift = int(round(lag_s))
    buckets: dict[int, list[float]] = {}
    for ts, val in samples:
        t_adj = ts + shift
        if t_adj < start or t_adj > end:
            continue
        tb = (t_adj // STEP_10MIN) * STEP_10MIN
        buckets.setdefault(tb, []).append(val)
    return [
        Value(t=tb, value=round(sum(vals) / len(vals), 4), qualifier="ioc:rad")
        for tb, vals in sorted(buckets.items())
    ]


def _harmonic_design(times_h: np.ndarray, periods_h: Sequence[float]) -> np.ndarray:
    cols = [np.ones_like(times_h)]
    for p in periods_h:
        w = 2.0 * math.pi / p
        cols.append(np.cos(w * times_h))
        cols.append(np.sin(w * times_h))
    return np.column_stack(cols)


def _fit_harmonics(times_s: np.ndarray, values: np.ndarray, t_ref: float, periods_h: Sequence[float], ridge: float = 1e-6) -> np.ndarray:
    t_h = (times_s - t_ref) / 3600.0
    a = _harmonic_design(t_h, periods_h)
    ata = a.T @ a
    reg = np.eye(ata.shape[0]) * ridge
    reg[0, 0] = 0.0
    coef = np.linalg.solve(ata + reg, a.T @ values)
    return coef


def _subtidal_surge_departure(
    times_s: Sequence[int],
    heights_m: Sequence[float | None],
    now: int,
) -> tuple[np.ndarray, np.ndarray] | None:
    """Compute 25-hour centered moving-mean subtidal departure relative to `[-24h, 0h]`."""
    pts = [(float(t), float(v)) for t, v in zip(times_s, heights_m) if v is not None and math.isfinite(float(v))]
    if len(pts) < 30:
        return None
    ts = np.array([p[0] for p in pts], dtype=float)
    ys = np.array([p[1] for p in pts], dtype=float)
    # 25-hour centered window on hourly series removes diurnal + semidiurnal tides.
    win = 25
    pad_l = win // 2
    pad_r = win - 1 - pad_l
    padded = np.pad(ys, (pad_l, pad_r), mode="edge")
    kernel = np.ones(win, dtype=float) / win
    subtidal = np.convolve(padded, kernel, mode="valid")
    base_mask = (ts >= now - DAY) & (ts <= now)
    baseline = float(np.mean(subtidal[base_mask])) if np.any(base_mask) else float(np.mean(subtidal[: min(24, len(subtidal))]))
    return ts, subtidal - baseline


def _scs_runoff_route(
    times_s: Sequence[int],
    precip_mm: Sequence[float | None],
    catchment: dict,
) -> list[tuple[int, float]]:
    """Continuous hourly SCS Curve-Number excess runoff + linear-reservoir routing."""
    area_km2 = float(catchment["area_km2"])
    cn = min(98.0, max(35.0, float(catchment.get("cn_avg", 76.0))))
    lag_h = max(1.0, float(catchment.get("lag_h", 8.0)))
    baseflow = float(catchment.get("baseflow_m3_s", 5.0))
    max_flow = catchment.get("max_flow_m3_s")
    max_cap = float(max_flow) if max_flow is not None else None

    # Potential maximum retention S (mm) and initial abstraction Ia = 0.2 * S.
    s_base = 25_400.0 / cn - 254.0
    p_clean = [max(0.0, float(p)) if p is not None and math.isfinite(float(p)) else 0.0 for p in precip_mm]

    # Rolling 5-day (120 h) antecedent precipitation adjusts wetness smoothly.
    ia_frac = 0.2
    storage_m3 = 0.0
    alpha = 1.0 - math.exp(-1.0 / lag_h)
    out: list[tuple[int, float]] = []
    cum_p = 0.0
    for idx, (t, p_h) in enumerate(zip(times_s, p_clean)):
        win_start = max(0, idx - 120)
        api_5d = sum(p_clean[win_start : idx + 1])
        # Higher antecedent rainfall lowers remaining soil retention down toward 0.35 * S_base.
        wet_factor = max(0.35, 1.0 / (1.0 + api_5d / 60.0))
        s_eff = max(5.0, s_base * wet_factor)
        ia = ia_frac * s_eff

        if p_h <= 0.01:
            cum_p *= 0.96
            q_in_m3 = 0.0
        else:
            prev_p = cum_p
            cum_p += p_h
            q_prev = ((prev_p - ia) ** 2) / (prev_p - ia + s_eff) if prev_p > ia else 0.0
            q_curr = ((cum_p - ia) ** 2) / (cum_p - ia + s_eff) if cum_p > ia else 0.0
            excess_mm = max(0.0, q_curr - q_prev)
            # 1 mm over 1 km^2 = 1000 m^3.
            q_in_m3 = excess_mm * area_km2 * 1000.0

        storage_m3 += q_in_m3
        release_m3 = storage_m3 * alpha
        storage_m3 -= release_m3
        q_m3_s = baseflow + release_m3 / 3600.0
        if max_cap is not None:
            q_m3_s = min(q_m3_s, max_cap)
        out.append((int(t), round(q_m3_s, 4)))
    return out


class IspraAdapter:
    """Adapter for IOC exterior coastal sea-level observations and Open-Meteo marine/weather forcing."""

    def __init__(self, store: Store, get_json=_default_get_json) -> None:
        self.store = store
        self.get_json = get_json
        self._ioc_cache: dict[tuple[str, int, int], list[tuple[int, float]]] = {}
        self._wx_cache: dict[tuple[str, float, float, int], dict] = {}
        self._marine_cache: dict[tuple[float, float], dict | None] = {}

    def _fetch_ioc_raw(self, ioc_code: str, start: int, end: int) -> list[tuple[int, float]]:
        code = ioc_code.lower()
        for (c_code, c0, c1), cached in self._ioc_cache.items():
            if c_code == code and c0 <= start and c1 >= end:
                return [(ts, val) for ts, val in cached if start <= ts <= end]
        key = (code, start, end)
        t0 = datetime.fromtimestamp(start, timezone.utc)
        t1 = datetime.fromtimestamp(end, timezone.utc)
        pts: dict[int, float] = {}
        cur = t0
        while cur < t1:
            nxt = min(t1, cur + timedelta(days=3))
            url = (
                f"{IOC_BASE}?query=data&code={code}&format=json"
                f"&timestart={cur.strftime('%Y-%m-%dT%H:%M:%S')}"
                f"&timestop={nxt.strftime('%Y-%m-%dT%H:%M:%S')}"
            )
            try:
                rows = self.get_json(url, timeout=30.0)
            except Exception:  # noqa: BLE001  partial window must not drop already-fetched chunks
                rows = None
            if isinstance(rows, str):
                try:
                    rows = json.loads(rows)
                except ValueError:
                    rows = None
            if isinstance(rows, list):
                for row in rows:
                    if not isinstance(row, dict):
                        continue
                    if row.get("sensor") not in (None, "rad", "prs"):
                        continue
                    sv = row.get("slevel")
                    st = row.get("stime")
                    if sv is None or not st:
                        continue
                    try:
                        val = float(sv)
                        ts = int(
                            datetime.strptime(str(st).strip()[:19], "%Y-%m-%d %H:%M:%S")
                            .replace(tzinfo=timezone.utc)
                            .timestamp()
                        )
                    except (TypeError, ValueError):
                        continue
                    if MIN_LEVEL_M <= val <= MAX_LEVEL_M:
                        pts[ts] = val
            cur = nxt
        series = sorted(pts.items())
        self._ioc_cache[key] = series
        return series

    def fetch_water_level(self, site: str, ioc_code: str, start: int, end: int, lag_s: float = 0.0) -> int:
        """Fetch real 1-minute IOC radar/pressure levels, apply `lag_s`, bucket to 10 min, and store."""
        pad = max(1800, abs(int(round(lag_s))) + STEP_10MIN)
        raw = self._fetch_ioc_raw(ioc_code, start - pad, end + pad)
        if not raw:
            return 0
        values = _bucket_10min(raw, lag_s, start, end)
        if not values:
            return 0
        return self.store.put_values(SOURCE, site, "water_level", "m", values)

    def _fetch_marine_surge(self, lon: float, lat: float, past_days: int = 3, forecast_days: int = 5) -> dict | None:
        key = (round(lat, 3), round(lon, 3), int(past_days), int(forecast_days))
        if key in self._marine_cache:
            return self._marine_cache[key]
        url = (
            f"{OPEN_METEO_MARINE}?latitude={lat:.4f}&longitude={lon:.4f}"
            f"&hourly=sea_level_height_msl&past_days={int(past_days)}&forecast_days={int(forecast_days)}&timeformat=unixtime"
        )
        try:
            data = self.get_json(url, timeout=20.0)
        except Exception:  # noqa: BLE001  optional surge overlay degrades cleanly to harmonics
            data = None
        if not isinstance(data, dict) or not isinstance(data.get("hourly"), dict):
            data = None
        self._marine_cache[key] = data
        return data

    def fetch_marine_water_level(
        self,
        site: str,
        lon: float,
        lat: float,
        start: int,
        now: int,
        *,
        datum_offset_m: float = 0.0,
        forecast: bool = True,
        ahead_s: int = 4 * DAY,
    ) -> int:
        """Fetch Open-Meteo Marine `sea_level_height_msl` plus steric `datum_offset_m`,
        interpolated onto 10-minute UTC steps for exterior sea boundaries without an active IOC gauge."""
        past_days = min(92, max(16, int((now - start) // DAY) + 3))
        fc_days = min(8, max(2, int(math.ceil(ahead_s / DAY)) + 1))
        data = self._fetch_marine_surge(lon, lat, past_days=past_days, forecast_days=fc_days)
        if data is None:
            return 0
        h = data["hourly"]
        pts = [
            (float(t), float(v) + float(datum_offset_m))
            for t, v in zip(h.get("time") or [], h.get("sea_level_height_msl") or [])
            if t is not None and v is not None and math.isfinite(float(v))
        ]
        if len(pts) < 2:
            return 0
        ts = np.array([p[0] for p in pts], dtype=float)
        ys = np.array([p[1] for p in pts], dtype=float)
        t_obs0 = max(int(ts[0]), int(start))
        t_obs1 = min(int(ts[-1]), int(now))
        n = 0
        if t_obs1 >= t_obs0:
            grid_obs = np.arange((t_obs0 // STEP_10MIN) * STEP_10MIN, t_obs1 + STEP_10MIN, STEP_10MIN, dtype=float)
            vals_obs = np.interp(grid_obs, ts, ys)
            n += self.store.put_values(
                SOURCE, site, "water_level", "m",
                [Value(t=int(gt), value=round(float(gv), 4), qualifier="om:marine") for gt, gv in zip(grid_obs, vals_obs) if start <= gt <= now],
            )
        if forecast:
            t_fc0 = max(int(ts[0]), ((int(now) - 3 * HOUR) // STEP_10MIN) * STEP_10MIN)
            t_fc1 = min(int(ts[-1]), int(now) + int(ahead_s))
            if t_fc1 >= t_fc0:
                grid_fc = np.arange(t_fc0, t_fc1 + STEP_10MIN, STEP_10MIN, dtype=float)
                vals_fc = np.interp(grid_fc, ts, ys)
                n += self.store.put_values(
                    SOURCE, site, "water_level_forecast", "m",
                    [Value(t=int(gt), value=round(float(gv), 4), qualifier="om:marine_fc") for gt, gv in zip(grid_fc, vals_fc)],
                )
        return n

    def _fetch_weather(self, fields: str, lon: float, lat: float, past_days: int, forecast_days: int) -> dict | None:
        key = (fields, round(lat, 3), round(lon, 3), past_days)
        if key in self._wx_cache:
            return self._wx_cache[key]
        url = (
            f"{OPEN_METEO_WEATHER}?latitude={lat:.4f}&longitude={lon:.4f}"
            f"&hourly={fields}&wind_speed_unit=ms&past_days={past_days}"
            f"&forecast_days={forecast_days}&timeformat=unixtime"
        )
        data = self.get_json(url, timeout=25.0)
        if not isinstance(data, dict) or not isinstance(data.get("hourly"), dict):
            return None
        self._wx_cache[key] = data
        return data

    def fetch_water_level_forecast(
        self,
        site: str,
        lon: float | None,
        lat: float | None,
        now: int,
        ahead_s: int = 4 * DAY,
    ) -> int:
        """Fit OLS tidal + basin-seiche harmonics to stored observations, add optional
        subtidal marine-surge departure, blend continuously at `t_last`, and store
        `water_level_forecast` on a 10-minute grid."""
        obs = self.store.values(SOURCE, site, "water_level", now - 21 * DAY, now + 1, present=True)
        if len(obs) < 48:
            return 0
        ts = np.array([v.t for v in obs], dtype=float)
        ys = np.array([v.value for v in obs], dtype=float)
        span_days = (ts[-1] - ts[0]) / DAY
        periods = FULL_PERIODS_H if span_days >= 7.0 else SHORT_PERIODS_H
        t_ref = float(ts[-1])
        coef = _fit_harmonics(ts, ys, t_ref, periods)

        t_last = int(ts[-1])
        v_last = float(ys[-1])
        pred_last = float((_harmonic_design(np.array([0.0]), periods) @ coef)[0])

        surge_ts: np.ndarray | None = None
        surge_vals: np.ndarray | None = None
        if lon is not None and lat is not None:
            marine = self._fetch_marine_surge(lon, lat)
            if marine is not None:
                h = marine["hourly"]
                dep = _subtidal_surge_departure(h.get("time") or [], h.get("sea_level_height_msl") or [], now)
                if dep is not None:
                    surge_ts, surge_vals = dep

        t_start = ((max(t_last, now) - 3 * HOUR) // STEP_10MIN) * STEP_10MIN
        t_end = ((max(t_last, now) + ahead_s) // STEP_10MIN) * STEP_10MIN
        grid = np.arange(t_start, t_end + STEP_10MIN, STEP_10MIN, dtype=float)
        pred = _harmonic_design((grid - t_ref) / 3600.0, periods) @ coef
        if surge_ts is not None and surge_vals is not None:
            surge_grid = np.interp(grid, surge_ts, surge_vals, left=float(surge_vals[0]), right=float(surge_vals[-1]))
            surge_last = float(np.interp(t_last, surge_ts, surge_vals, left=float(surge_vals[0]), right=float(surge_vals[-1])))
            pred = pred + surge_grid
            pred_last = pred_last + surge_last

        residual = v_last - pred_last
        # Decay residual with a 12-hour e-folding timescale so forecast joins observations seamlessly.
        blend = np.where(grid >= t_last, np.exp(-np.maximum(0.0, grid - t_last) / (12.0 * HOUR)), 1.0)
        fc = pred + residual * blend
        values = [Value(t=int(gt), value=round(float(gv), 4), qualifier="ioc:harm+surge") for gt, gv in zip(grid, fc)]
        return self.store.put_values(SOURCE, site, "water_level_forecast", "m", values)

    def fetch_wind(self, site: str, lon: float, lat: float, start: int, now: int) -> int:
        """Fetch hourly 10 m wind speed (m/s) and direction (deg) up to `now`."""
        past_days = min(92, max(2, int((now - start) // DAY) + 2))
        data = self._fetch_weather("wind_speed_10m,wind_direction_10m", lon, lat, past_days, 1)
        if data is None:
            return 0
        h = data["hourly"]
        times = h.get("time") or []
        speeds = h.get("wind_speed_10m") or []
        dirs = h.get("wind_direction_10m") or []
        ws_vals = [
            Value(t=int(t), value=round(float(s), 3), qualifier="om:10m")
            for t, s in zip(times, speeds)
            if t <= now and s is not None and math.isfinite(float(s))
        ]
        wd_vals = [
            Value(t=int(t), value=round(float(d), 1), qualifier="om:10m")
            for t, d in zip(times, dirs)
            if t <= now and d is not None and math.isfinite(float(d))
        ]
        n = 0
        if ws_vals:
            n += self.store.put_values(SOURCE, site, "wind_speed", "m/s", ws_vals)
        if wd_vals:
            n += self.store.put_values(SOURCE, site, "wind_direction", "deg", wd_vals)
        return n

    def fetch_discharge(
        self,
        site: str,
        lon: float,
        lat: float,
        catchment: dict,
        start: int,
        now: int,
        forecast: bool = True,
        ahead_s: int = 7 * DAY,
        also_sites: Sequence[str] = (),
    ) -> int:
        """Fetch hourly precipitation, route SCS Curve-Number runoff, and store
        `discharge` (<= `now`) and optional `discharge_forecast` (>= `now - 3h`)."""
        past_days = min(92, max(5, int((now - start) // DAY) + 5))
        data = self._fetch_weather("precipitation", lon, lat, past_days, 7)
        if data is None:
            return 0
        h = data["hourly"]
        routed = _scs_runoff_route(h.get("time") or [], h.get("precipitation") or [], catchment)
        if not routed:
            return 0
        obs_vals = [Value(t=t, value=q, qualifier="om:scs") for t, q in routed if start <= t <= now]
        fc_vals = (
            [Value(t=t, value=q, qualifier="om:scs_fc") for t, q in routed if now - 3 * HOUR <= t <= now + ahead_s]
            if forecast
            else []
        )
        n = 0
        for target_site in dict.fromkeys([site, *also_sites]):
            if obs_vals:
                n += self.store.put_values(SOURCE, target_site, "discharge", "m3/s", obs_vals)
            if fc_vals:
                n += self.store.put_values(SOURCE, target_site, "discharge_forecast", "m3/s", fc_vals)
        return n


def radar_samples(rows, start, end):
    """Only original quarter-hour radar readings, on the instrument datum."""

    for row in rows:
        if not isinstance(row, dict) or row.get("sensor") != "rad":
            continue
        try:
            t = int(
                datetime.strptime(row["stime"], "%Y-%m-%d %H:%M:%S")
                .replace(tzinfo=timezone.utc)
                .timestamp()
            )
            v = float(row["slevel"])
        except (ValueError, TypeError, KeyError):
            continue
        if start <= t <= end and t % 900 == 0 and MIN_LEVEL_M <= v <= MAX_LEVEL_M:
            yield t, v


def quarter_hour_radar(site, start, end, get=None):
    """Fetch one instrument without phase shifting, bucketing or mixing sensors."""
    def clock(t):
        return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")

    url = (f"{IOC_BASE}?query=data&code={site}&format=json"
           f"&timestart={clock(start)}&timestop={clock(end)}")
    rows = (get or http.get_json)(url, timeout=7, retries=0, max_bytes=3_000_000)
    if not isinstance(rows, list):
        raise TypeError("unexpected radar response")
    return list(radar_samples(rows, start, end))
