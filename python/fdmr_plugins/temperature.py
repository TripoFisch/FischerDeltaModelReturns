"""Two-layer estuarine and shallow-mudflat water temperature pipeline (#205, #213, #297).

Enforces the `kPa` saturation vapour-pressure guardrail (`0.6108 * exp(17.27 * T / (T + 237.3))`,
ref:allen1998fao56) paired with SI `W / (m² · kPa)` wind-evaporation coefficients and humid
marine boundary-layer longwave sky emissivity (`0.935`, ref:chapra2008qual2k), plus shallow
lateral mudflat solar warming exchange and Kraus–Turner `u_*^3` wind-shear vertical mixing
(ref:wu1982wind).
"""

from __future__ import annotations

import math

import numpy as np

try:
    import fdmr_py as _native
except ImportError:  # pragma: no cover - Windows pure-Python test path
    _native = None

STEFAN_BOLTZMANN = 5.670_374e-8  # W/(m2*K4), Stefan-Boltzmann constant (ref:chapra1997)
WATER_RHO_CP = 4_186_000.0  # J/(m3*K), volumetric heat capacity of water (ref:chapra1997)
SHORTWAVE_ALBEDO = 0.06  # surface shortwave reflection fraction (ref:chapra1997)
WATER_EMISSIVITY = 0.97  # water longwave emissivity (ref:chapra1997)
MARINE_AIR_EMISSIVITY = 0.935  # humid marine boundary-layer clear-sky emissivity (#297, ref:chapra2008qual2k)
CLOUD_LONGWAVE_FACTOR = 0.17  # cloud sky longwave enhancement factor (ref:chapra2008qual2k)
LONGWAVE_REFLECTED = 0.03  # sky longwave surface reflection fraction (ref:chapra1997)
BOWEN_KPA_PER_C = 0.062_66  # psychrometric Bowen ratio in kPa/degC (#297, ref:chapra1997)
WIND_EVAP_BASE_KPA = 68.98  # base wind evaporation coefficient in W/(m2*kPa) (#297, ref:chapra1997)
WIND_EVAP_QUAD_KPA = 3.449  # quadratic wind evaporation slope in W/(m2*kPa*(m/s)^2) (#297, ref:chapra1997)
KRAUS_TURNER_EFFICIENCY = 1.25  # Kraus-Turner surface wind-shear mixing efficiency (#297, ref:wu1982wind)
DEFAULT_FLAT_DEPTH_M = 1.35  # characteristic shallow mudflat solar exchange depth, m (#297)


def saturation_vapour_pressure_kpa(temp_c: float | np.ndarray) -> float | np.ndarray:
    """Saturation vapour pressure strictly in **kPa** (ref:allen1998fao56 eq. 11, #297)."""
    if np.ndim(temp_c) == 0:
        val = float(temp_c)
        if not math.isfinite(val):
            return 0.6108
        t = min(max(val, -50.0), 60.0)
        return 0.6108 * math.exp(17.27 * t / (t + 237.3))
    t_arr = np.clip(np.asarray(temp_c, dtype=float), -50.0, 60.0)
    return 0.6108 * np.exp(17.27 * t_arr / (t_arr + 237.3))


def _eos80_density(sal_psu: float, temp_c: float) -> float:
    s = max(float(sal_psu), 0.0)
    t = float(temp_c)
    rw = (
        999.842_594
        + 6.793_952e-2 * t
        - 9.095_290e-3 * (t**2)
        + 1.001_685e-4 * (t**3)
        - 1.120_083e-6 * (t**4)
        + 6.536_332e-9 * (t**5)
    )
    a = 8.244_93e-1 - 4.0899e-3 * t + 7.6438e-5 * (t**2) - 8.2467e-7 * (t**3) + 5.3875e-9 * (t**4)
    b = -5.724_66e-3 + 1.0227e-4 * t - 1.6546e-6 * (t**2)
    return rw + a * s + b * s * math.sqrt(s) + 4.8314e-4 * s * s


def net_surface_heat_flux_kpa(
    water_temp_c: float,
    air_temp_c: float,
    rel_humidity_frac: float,
    wind_10m_m_s: float,
    shortwave_w_m2: float,
    cloud_frac: float = 0.0,
    air_emissivity: float = MARINE_AIR_EMISSIVITY,
) -> float:
    """Net surface heat flux into water (W/m², positive warms) with strict kPa units (#297)."""
    if _native is not None and hasattr(_native, "thermal_net_flux_kpa"):
        return float(
            _native.thermal_net_flux_kpa(
                water_temp_c,
                air_temp_c,
                rel_humidity_frac,
                wind_10m_m_s,
                shortwave_w_m2,
                cloud_frac,
                air_emissivity,
            )
        )
    if not (math.isfinite(water_temp_c) and math.isfinite(air_temp_c)):
        return 0.0
    rh = min(max(float(rel_humidity_frac), 0.05), 1.0) if math.isfinite(rel_humidity_frac) else 0.75
    cloud = min(max(float(cloud_frac), 0.0), 1.0) if math.isfinite(cloud_frac) else 0.20
    eps_a = min(max(float(air_emissivity), 0.70), 0.99) if math.isfinite(air_emissivity) else MARINE_AIR_EMISSIVITY
    e_sat_w = float(saturation_vapour_pressure_kpa(water_temp_c))
    e_air = rh * float(saturation_vapour_pressure_kpa(air_temp_c))
    wind_clean = abs(float(wind_10m_m_s)) if math.isfinite(wind_10m_m_s) else 0.0
    sw_clean = max(float(shortwave_w_m2), 0.0) if math.isfinite(shortwave_w_m2) else 0.0
    w_7m = wind_clean * (0.7 ** (1.0 / 7.0))
    f_wind = WIND_EVAP_BASE_KPA + WIND_EVAP_QUAD_KPA * w_7m * w_7m
    q_sw = (1.0 - SHORTWAVE_ALBEDO) * sw_clean
    cloud_mult = min(1.0 + CLOUD_LONGWAVE_FACTOR * cloud * cloud, 1.03 / eps_a)
    q_lw_in = STEFAN_BOLTZMANN * ((float(air_temp_c) + 273.15) ** 4) * eps_a * (1.0 - LONGWAVE_REFLECTED) * cloud_mult
    q_lw_out = WATER_EMISSIVITY * STEFAN_BOLTZMANN * ((float(water_temp_c) + 273.15) ** 4)
    q_evap = f_wind * (e_sat_w - e_air)
    q_sens = BOWEN_KPA_PER_C * f_wind * (float(water_temp_c) - float(air_temp_c))
    return q_sw + q_lw_in - q_lw_out - q_evap - q_sens


def step_two_layer_flat_thermal(
    t_top_c: float,
    t_bot_c: float,
    t_flat_c: float,
    h_top_m: float,
    h_bot_m: float,
    *,
    h_flat_m: float = DEFAULT_FLAT_DEPTH_M,
    flat_area_ratio: float = 0.5,
    flat_exchange_tau_s: float = 7200.0,
    sal_top_psu: float = 0.0,
    sal_bot_psu: float = 0.0,
    air_temp_c: float = 15.0,
    rel_humidity_frac: float = 0.75,
    wind_10m_m_s: float = 3.0,
    shortwave_w_m2: float = 250.0,
    cloud_frac: float = 0.2,
    dt_s: float = 900.0,
) -> tuple[float, float, float]:
    """Advance `(t_top_c, t_bot_c, t_flat_c)` over `dt_s` (#297)."""
    if _native is not None and hasattr(_native, "step_two_layer_flat_thermal"):
        a, b, c = _native.step_two_layer_flat_thermal(
            t_top_c,
            t_bot_c,
            t_flat_c,
            h_top_m,
            h_bot_m,
            h_flat_m,
            flat_area_ratio,
            flat_exchange_tau_s,
            sal_top_psu,
            sal_bot_psu,
            air_temp_c,
            rel_humidity_frac,
            wind_10m_m_s,
            shortwave_w_m2,
            cloud_frac,
            dt_s,
        )
        return float(a), float(b), float(c)

    if (
        not math.isfinite(dt_s)
        or dt_s <= 0.0
        or not (math.isfinite(t_top_c) and math.isfinite(t_bot_c) and math.isfinite(t_flat_c))
    ):
        return (
            float(t_top_c) if math.isfinite(t_top_c) else 15.0,
            float(t_bot_c) if math.isfinite(t_bot_c) else 15.0,
            float(t_flat_c) if math.isfinite(t_flat_c) else 15.0,
        )
    h1 = max(float(h_top_m), 0.25) if math.isfinite(h_top_m) else 1.0
    h2 = max(float(h_bot_m), 0.25) if math.isfinite(h_bot_m) else 1.0
    hf = min(max(float(h_flat_m), 0.15), 4.0) if math.isfinite(h_flat_m) else 1.0

    q_top = net_surface_heat_flux_kpa(t_top_c, air_temp_c, rel_humidity_frac, wind_10m_m_s, shortwave_w_m2, cloud_frac)
    q_flat = net_surface_heat_flux_kpa(t_flat_c, air_temp_c, rel_humidity_frac, wind_10m_m_s, shortwave_w_m2, cloud_frac)
    top = min(max(float(t_top_c) + dt_s * q_top / (WATER_RHO_CP * h1), -2.0), 45.0)
    bot = min(max(float(t_bot_c), -2.0), 45.0)
    flat = min(max(float(t_flat_c) + dt_s * q_flat / (WATER_RHO_CP * hf), -2.0), 45.0)

    a_ratio = min(max(float(flat_area_ratio), 0.0), 5.0) if math.isfinite(flat_area_ratio) else 0.0
    if a_ratio > 0.0 and math.isfinite(flat_exchange_tau_s) and flat_exchange_tau_s > 0.0:
        v_ratio = a_ratio * (hf / h1)
        alpha = min(dt_s / float(flat_exchange_tau_s), 0.45)
        t_eq = (top + v_ratio * flat) / (1.0 + v_ratio)
        flat += alpha * (top - flat)
        top = min(max(t_eq * (1.0 + v_ratio) - v_ratio * flat, -2.0), 45.0)

    w = abs(float(wind_10m_m_s)) if math.isfinite(wind_10m_m_s) else 0.0
    cd = (0.8 + 0.065 * w) * 1e-3
    tau_wind = 1.2 * cd * w * w
    s_top = max(float(sal_top_psu), 0.0) if math.isfinite(sal_top_psu) else 0.0
    s_bot = max(float(sal_bot_psu), 0.0) if math.isfinite(sal_bot_psu) else 0.0
    rho_top = _eos80_density(s_top, top)
    rho_bot = _eos80_density(s_bot, bot)
    u_star = math.sqrt(tau_wind / max(rho_top, 990.0))

    if rho_top >= rho_bot:
        t_mix = (h1 * top + h2 * bot) / (h1 + h2)
        top, bot = t_mix, t_mix
    elif u_star > 0.0:
        gp = 9.81 * (rho_bot - rho_top) / rho_bot
        denom = max(gp * h1, 4.0 * u_star * u_star)
        w_kt = KRAUS_TURNER_EFFICIENCY * (u_star**3) / denom
        exch_m = min(w_kt * dt_s, 0.5 * min(h1, h2))
        dt_top = (exch_m / h1) * (bot - top)
        dt_bot = (exch_m / h2) * (top - bot)
        top += dt_top
        bot += dt_bot
    return top, bot, flat


def simulate_corridor_thermal(
    initial_top_c: np.ndarray,
    initial_bot_c: np.ndarray,
    h_top_m: np.ndarray,
    h_bot_m: np.ndarray,
    weather_series: dict[str, np.ndarray],
    dt_s: float,
    *,
    sal_top_psu: np.ndarray | None = None,
    sal_bot_psu: np.ndarray | None = None,
    flat_area_ratio: np.ndarray | float = 0.5,
    h_flat_m: float = DEFAULT_FLAT_DEPTH_M,
    flat_exchange_tau_s: float = 7200.0,
) -> dict[str, np.ndarray]:
    """Run the 2-layer + shallow-flat thermal budget across `[steps, cells]` (#205, #213, #297)."""
    n_cells = len(initial_top_c)
    ta = np.asarray(weather_series["air_temperature_c"], dtype=float)
    rh = np.asarray(weather_series["rel_humidity_frac"], dtype=float)
    wind = np.asarray(weather_series["wind_10m_m_s"], dtype=float)
    sw = np.asarray(weather_series["shortwave_w_m2"], dtype=float)
    cloud = np.asarray(weather_series.get("cloud_frac", np.zeros_like(ta)), dtype=float)
    n_steps = ta.shape[0]

    out_top = np.zeros((n_steps, n_cells), dtype=float)
    out_bot = np.zeros((n_steps, n_cells), dtype=float)
    out_flat = np.zeros((n_steps, n_cells), dtype=float)

    top = np.asarray(initial_top_c, dtype=float).copy()
    bot = np.asarray(initial_bot_c, dtype=float).copy()
    flat = top.copy()
    ratios = np.broadcast_to(np.asarray(flat_area_ratio, dtype=float), (n_cells,))

    for k in range(n_steps):
        out_top[k] = top
        out_bot[k] = bot
        out_flat[k] = flat
        for i in range(n_cells):
            st = 0.0 if sal_top_psu is None else float(sal_top_psu[k, i] if sal_top_psu.ndim == 2 else sal_top_psu[i])
            sb = 0.0 if sal_bot_psu is None else float(sal_bot_psu[k, i] if sal_bot_psu.ndim == 2 else sal_bot_psu[i])
            top[i], bot[i], flat[i] = step_two_layer_flat_thermal(
                top[i],
                bot[i],
                flat[i],
                float(h_top_m[k, i] if h_top_m.ndim == 2 else h_top_m[i]),
                float(h_bot_m[k, i] if h_bot_m.ndim == 2 else h_bot_m[i]),
                h_flat_m=h_flat_m,
                flat_area_ratio=float(ratios[i]),
                flat_exchange_tau_s=flat_exchange_tau_s,
                sal_top_psu=st,
                sal_bot_psu=sb,
                air_temp_c=float(ta[k, i] if ta.ndim == 2 else ta[k]),
                rel_humidity_frac=float(rh[k, i] if rh.ndim == 2 else rh[k]),
                wind_10m_m_s=float(wind[k, i] if wind.ndim == 2 else wind[k]),
                shortwave_w_m2=float(sw[k, i] if sw.ndim == 2 else sw[k]),
                cloud_frac=float(cloud[k, i] if cloud.ndim == 2 else cloud[k]),
                dt_s=dt_s,
            )
    return {"t_top_c": out_top, "t_bot_c": out_bot, "t_flat_c": out_flat}
