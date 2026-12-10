//! Estuarine and shallow-flat air–water heat budget (`kPa` unit guardrail) and
//! Kraus–Turner wind-shear vertical thermal mixing (`#205`, `#213`, `#297`).
//!
//! Pure SI calculation (`ref:allen1998fao56`, `ref:chapra1997`, `ref:chapra2008qual2k`,
//! `ref:wu1982wind`), with zero regional or calendar literals.

use crate::G;

/// Stefan–Boltzmann constant, W/(m²·K⁴) (`ref:chapra1997`).
pub const STEFAN_BOLTZMANN: f64 = 5.670_374e-8;

/// Volumetric heat capacity of water `rho * c_p`, J/(m³·K) (`ref:chapra1997`).
pub const WATER_RHO_CP_J_M3_K: f64 = 4_186_000.0;

/// Water shortwave albedo (`ref:chapra1997`, Lecture 30).
pub const WATER_SHORTWAVE_ALBEDO: f64 = 0.06;

/// Water longwave emissivity (`ref:chapra1997`, Lecture 30).
pub const WATER_LONGWAVE_EMISSIVITY: f64 = 0.97;

/// Humid marine boundary-layer clear-sky atmospheric longwave emissivity (`#297`,
/// `ref:chapra2008qual2k`), preventing arid-sky evaporative/longwave cold bias.
pub const MARINE_AIR_EMISSIVITY: f64 = 0.935;

/// Cloud longwave enhancement coefficient (`1 + 0.17 * C^2`; `ref:chapra2008qual2k`).
pub const CLOUD_LONGWAVE_FACTOR: f64 = 0.17;

/// Longwave reflection fraction at the air–water surface (`ref:chapra1997`).
pub const LONGWAVE_SURFACE_REFLECTION: f64 = 0.03;

/// Psychrometric Bowen constant in `kPa / °C` (`0.47 mmHg/°C / 7.50062 mmHg/kPa`;
/// `ref:chapra1997`, `#297`).
pub const BOWEN_KPA_PER_C: f64 = 0.062_66;

/// Wind-evaporation base coefficient in `W / (m² · kPa)` (`19 cal/cm²/d/mmHg`
/// converted strictly to `kPa`; `ref:chapra1997`, `#297`).
pub const WIND_EVAP_BASE_W_M2_KPA: f64 = 68.98;

/// Wind-evaporation quadratic slope in `W / (m² · kPa · (m/s)²)` at 7 m height
/// (`0.95 cal/cm²/d/mmHg/(m/s)²` converted strictly to `kPa`; `ref:chapra1997`, `#297`).
pub const WIND_EVAP_QUAD_W_M2_KPA: f64 = 3.449;

/// Kraus–Turner surface wind-mixing efficiency coefficient (`ref:wu1982wind`, `#297`).
pub const KRAUS_TURNER_MIX_EFFICIENCY: f64 = 1.25;

/// Saturation vapour pressure strictly in **`kPa`** (`#297`, `ref:allen1998fao56`, eq. 11):
/// `e_sat(T) = 0.6108 * exp(17.27 * T / (T + 237.3))`.
#[must_use]
pub fn saturation_vapour_pressure_kpa(temp_c: f64) -> f64 {
    if !temp_c.is_finite() {
        return 0.6108;
    }
    let t = temp_c.clamp(-50.0, 60.0);
    0.6108 * (17.27 * t / (t + 237.3)).exp()
}

/// Net surface heat flux into water (`W/m²`, positive warms) using strict `kPa`
/// vapour-pressure units and marine boundary-layer sky emissivity (`#297`).
#[must_use]
pub fn net_surface_heat_flux_kpa(
    water_temp_c: f64,
    air_temp_c: f64,
    rel_humidity_frac: f64,
    wind_10m_m_s: f64,
    shortwave_w_m2: f64,
    cloud_frac: f64,
    air_emissivity: f64,
) -> f64 {
    if !water_temp_c.is_finite() || !air_temp_c.is_finite() {
        return 0.0;
    }
    let rh = if rel_humidity_frac.is_finite() {
        rel_humidity_frac.clamp(0.05, 1.0)
    } else {
        0.75
    };
    let cloud = if cloud_frac.is_finite() {
        cloud_frac.clamp(0.0, 1.0)
    } else {
        0.20
    };
    let eps_a = if air_emissivity.is_finite() {
        air_emissivity.clamp(0.70, 0.99)
    } else {
        MARINE_AIR_EMISSIVITY
    };
    let wind_clean = if wind_10m_m_s.is_finite() {
        wind_10m_m_s.abs()
    } else {
        0.0
    };
    let sw_clean = if shortwave_w_m2.is_finite() {
        shortwave_w_m2.max(0.0)
    } else {
        0.0
    };
    let e_sat_w = saturation_vapour_pressure_kpa(water_temp_c);
    let e_air = rh * saturation_vapour_pressure_kpa(air_temp_c);

    let w_7m = wind_clean * (0.7_f64).powf(1.0 / 7.0);
    let f_wind = WIND_EVAP_BASE_W_M2_KPA + WIND_EVAP_QUAD_W_M2_KPA * w_7m * w_7m;

    let q_sw = (1.0 - WATER_SHORTWAVE_ALBEDO) * sw_clean;
    let q_lw_in = STEFAN_BOLTZMANN
        * (air_temp_c + 273.15).powi(4)
        * eps_a
        * (1.0 - LONGWAVE_SURFACE_REFLECTION)
        * (1.0 + CLOUD_LONGWAVE_FACTOR * cloud * cloud).min(1.03 / eps_a);
    let q_lw_out = WATER_LONGWAVE_EMISSIVITY * STEFAN_BOLTZMANN * (water_temp_c + 273.15).powi(4);
    let q_evap = f_wind * (e_sat_w - e_air);
    let q_sens = BOWEN_KPA_PER_C * f_wind * (water_temp_c - air_temp_c);
    q_sw + q_lw_in - q_lw_out - q_evap - q_sens
}

/// Advance coupled 2-layer channel + shallow lateral mudflat water temperatures
/// (`(t_top_c, t_bot_c, t_flat_c)`) over `dt_s` under surface heat flux, differential
/// shallow-flat warming/exchange, and Kraus–Turner `u_*^3` wind-shear + convective
/// overturn mixing (`#297`).
#[must_use]
#[allow(clippy::too_many_arguments)]
pub fn step_two_layer_flat_thermal(
    t_top_c: f64,
    t_bot_c: f64,
    t_flat_c: f64,
    h_top_m: f64,
    h_bot_m: f64,
    h_flat_m: f64,
    flat_area_ratio: f64,
    flat_exchange_tau_s: f64,
    sal_top_psu: f64,
    sal_bot_psu: f64,
    air_temp_c: f64,
    rel_humidity_frac: f64,
    wind_10m_m_s: f64,
    shortwave_w_m2: f64,
    cloud_frac: f64,
    dt_s: f64,
) -> (f64, f64, f64) {
    if !dt_s.is_finite()
        || dt_s <= 0.0
        || !t_top_c.is_finite()
        || !t_bot_c.is_finite()
        || !t_flat_c.is_finite()
    {
        return (
            if t_top_c.is_finite() { t_top_c } else { 15.0 },
            if t_bot_c.is_finite() { t_bot_c } else { 15.0 },
            if t_flat_c.is_finite() { t_flat_c } else { 15.0 },
        );
    }
    let h1 = if h_top_m.is_finite() {
        h_top_m.max(0.25)
    } else {
        1.0
    };
    let h2 = if h_bot_m.is_finite() {
        h_bot_m.max(0.25)
    } else {
        1.0
    };
    let hf = if h_flat_m.is_finite() {
        h_flat_m.clamp(0.15, 4.0)
    } else {
        1.0
    };

    // 1. Air-water heat flux on channel upper layer and shallow mudflat film.
    let q_top = net_surface_heat_flux_kpa(
        t_top_c,
        air_temp_c,
        rel_humidity_frac,
        wind_10m_m_s,
        shortwave_w_m2,
        cloud_frac,
        MARINE_AIR_EMISSIVITY,
    );
    let q_flat = net_surface_heat_flux_kpa(
        t_flat_c,
        air_temp_c,
        rel_humidity_frac,
        wind_10m_m_s,
        shortwave_w_m2,
        cloud_frac,
        MARINE_AIR_EMISSIVITY,
    );

    let mut top = (t_top_c + dt_s * q_top / (WATER_RHO_CP_J_M3_K * h1)).clamp(-2.0, 45.0);
    let mut bot = t_bot_c.clamp(-2.0, 45.0);
    let mut flat = (t_flat_c + dt_s * q_flat / (WATER_RHO_CP_J_M3_K * hf)).clamp(-2.0, 45.0);

    // 2. Lateral tidal/wind exchange between shallow mudflat water and upper channel layer.
    let a_ratio = if flat_area_ratio.is_finite() {
        flat_area_ratio.clamp(0.0, 5.0)
    } else {
        0.0
    };
    if a_ratio > 0.0 && flat_exchange_tau_s.is_finite() && flat_exchange_tau_s > 0.0 {
        let v_ratio = a_ratio * (hf / h1);
        let alpha = (dt_s / flat_exchange_tau_s).min(0.45);
        let d_flat = alpha * (top - flat);
        // Conserve heat across channel upper volume V_top and flat volume V_flat = v_ratio * V_top.
        let t_eq = (top + v_ratio * flat) / (1.0 + v_ratio);
        flat += d_flat;
        top = (t_eq * (1.0 + v_ratio) - v_ratio * flat).clamp(-2.0, 45.0);
    }

    // 3. Kraus-Turner u_*^3 wind-shear mixing + convective overturn across top/bottom layers.
    let w = if wind_10m_m_s.is_finite() {
        wind_10m_m_s.abs()
    } else {
        0.0
    };
    let s_top = if sal_top_psu.is_finite() {
        sal_top_psu.max(0.0)
    } else {
        0.0
    };
    let s_bot = if sal_bot_psu.is_finite() {
        sal_bot_psu.max(0.0)
    } else {
        0.0
    };
    let cd = (0.8 + 0.065 * w) * 1e-3;
    let tau_wind = 1.2 * cd * w * w;
    let rho_top = crate::confluence::water_density(s_top, top);
    let rho_bot = crate::confluence::water_density(s_bot, bot);
    let u_star = (tau_wind / rho_top.max(990.0)).sqrt();

    if rho_top >= rho_bot {
        // Unstable density column (surface cooling): rapid convective homogenization.
        let t_mix = (h1 * top + h2 * bot) / (h1 + h2);
        top = t_mix;
        bot = t_mix;
    } else if u_star > 0.0 {
        let gp = G * (rho_bot - rho_top) / rho_bot;
        let denom = (gp * h1).max(4.0 * u_star * u_star);
        let w_kt = KRAUS_TURNER_MIX_EFFICIENCY * u_star.powi(3) / denom;
        let exch_m = (w_kt * dt_s).min(0.5 * h1.min(h2));
        let dt_top = (exch_m / h1) * (bot - top);
        let dt_bot = (exch_m / h2) * (top - bot);
        top += dt_top;
        bot += dt_bot;
    }

    (top, bot, flat)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn kpa_saturation_vapour_pressure_matches_fao56_at_20c() {
        // At 20 C, e_sat = 2.338 kPa (NOT 17.54 mmHg).
        let e20 = saturation_vapour_pressure_kpa(20.0);
        assert!((e20 - 2.338).abs() < 0.005, "got {e20}");
    }

    #[test]
    fn shallow_flat_boosts_diurnal_swing_and_wind_collapses_stratification() {
        // Calm sunny midday heating: shallow 0.8 m flat warms much faster than 6 m channel
        // and feeds diurnal warmth into the upper layer.
        let (top_no_flat, _, _) = step_two_layer_flat_thermal(
            15.0, 14.5, 15.0, 4.0, 5.0, 0.8, 0.0, 7200.0, 10.0, 12.0, 22.0, 0.75, 2.0, 750.0, 0.1,
            3600.0,
        );
        let (top_with_flat, bot_calm, flat_warm) = step_two_layer_flat_thermal(
            15.0, 14.5, 15.0, 4.0, 5.0, 0.8, 1.5, 5400.0, 10.0, 12.0, 22.0, 0.75, 2.0, 750.0, 0.1,
            3600.0,
        );
        assert!(flat_warm > top_with_flat);
        assert!(top_with_flat > top_no_flat + 0.03);
        assert!(top_with_flat - bot_calm > 0.4);

        // Strong 14 m/s wind with weak salinity gradient mixes upper and lower layers together.
        let (top_windy, bot_windy, _) = step_two_layer_flat_thermal(
            17.0, 14.5, 17.0, 3.0, 3.0, 1.0, 0.0, 7200.0, 10.0, 10.1, 16.0, 0.80, 14.0, 100.0, 0.5,
            3600.0,
        );
        assert!((top_windy - bot_windy).abs() < (17.0 - 14.5) * 0.65);

        // Missing/NaN weather observations never poison water or mudflat state to NaN.
        let (t1, t2, tf) = step_two_layer_flat_thermal(
            15.0,
            14.5,
            15.2,
            4.0,
            5.0,
            0.8,
            1.2,
            5400.0,
            10.0,
            12.0,
            f64::NAN,
            f64::NAN,
            f64::NAN,
            f64::NAN,
            f64::NAN,
            900.0,
        );
        assert!(t1.is_finite() && t2.is_finite() && tf.is_finite());
    }
}
