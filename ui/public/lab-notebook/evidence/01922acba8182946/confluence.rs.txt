//! Density-braked transverse mixing across parallel river and strait lanes (`#279`).
//!
//! Combines Hugo Fischer's transverse turbulent diffusivity `E_t = alpha * h * u_*`
//! (`ref:fischer1979`, ch. 5) with Munk and Anderson's Richardson-number stability
//! brake `E_eff = E_t * (1 + beta * Ri)^(-n)` (`ref:munk1948`) using bulk water-plus-sediment
//! density from EOS-80 (`ref:unesco1981`). When `delta_rho == 0` (`Ri == 0`), `E_eff`
//! reduces identically to `E_t`.

use crate::G;

/// Quartz-silicate sediment grain density (kg/m³).
pub const SEDIMENT_GRAIN_DENSITY_KG_M3: f64 = 2650.0;

/// Canonical Munk–Anderson Richardson-number scale factor `beta` (`ref:munk1948`).
pub const MUNK_ANDERSON_BETA: f64 = 3.33;

/// Canonical Munk–Anderson eddy-diffusivity exponent `n` (`ref:munk1948`).
pub const MUNK_ANDERSON_EXPONENT: f64 = 1.5;

/// Water density at one atmosphere (kg/m³) at practical salinity `s` (psu) and
/// temperature `t` (°C), by EOS-80 (`ref:unesco1981`).
#[must_use]
pub fn water_density(s: f64, t: f64) -> f64 {
    let s = s.max(0.0);
    let rw = 999.842_594 + 6.793_952e-2 * t - 9.095_290e-3 * t.powi(2) + 1.001_685e-4 * t.powi(3)
        - 1.120_083e-6 * t.powi(4)
        + 6.536_332e-9 * t.powi(5);
    let a = 8.244_93e-1 - 4.0899e-3 * t + 7.6438e-5 * t.powi(2) - 8.2467e-7 * t.powi(3)
        + 5.3875e-9 * t.powi(4);
    let b = -5.724_66e-3 + 1.0227e-4 * t - 1.6546e-6 * t.powi(2);
    let c = 4.8314e-4;
    rw + a * s + b * s * s.sqrt() + c * s * s
}

/// Bulk density (kg/m³) combining EOS-80 water density (`ref:unesco1981`) and
/// suspended sediment concentration `ssc_kg_m3` (kg/m³).
#[must_use]
pub fn bulk_density(salinity_psu: f64, temperature_c: f64, ssc_kg_m3: f64) -> f64 {
    let rho_w = water_density(salinity_psu, temperature_c);
    let ssc = ssc_kg_m3.max(0.0);
    rho_w + ssc * (1.0 - rho_w / SEDIMENT_GRAIN_DENSITY_KG_M3)
}

/// Reduced gravity `g' = g * |rho_a - rho_b| / ((rho_a + rho_b) / 2)` (m/s²).
#[must_use]
pub fn reduced_gravity(rho_a: f64, rho_b: f64) -> f64 {
    let rho_mean = f64::midpoint(rho_a, rho_b);
    if !rho_mean.is_finite() || rho_mean <= 0.0 {
        return 0.0;
    }
    G * (rho_a - rho_b).abs() / rho_mean
}

/// Lateral bulk Richardson number `Ri = g' * h / u_*^2` (dimensionless).
#[must_use]
pub fn bulk_richardson(g_prime_ms2: f64, depth_m: f64, shear_velocity_ms: f64) -> f64 {
    let u2 = shear_velocity_ms * shear_velocity_ms;
    if !u2.is_finite() || u2 <= 0.0 || depth_m <= 0.0 || g_prime_ms2 <= 0.0 {
        return 0.0;
    }
    (g_prime_ms2 * depth_m) / u2
}

/// Munk–Anderson density-braked transverse diffusivity (m²/s; `ref:munk1948`):
/// `E_eff = E_t * (1 + beta * Ri)^(-n_exp)`.
#[must_use]
pub fn damped_transverse_diffusivity(e_t_m2s: f64, ri: f64, beta: f64, n_exp: f64) -> f64 {
    let et = e_t_m2s.max(0.0);
    if beta <= 0.0 || ri <= 0.0 || n_exp <= 0.0 {
        return et;
    }
    et * (1.0 + beta * ri).powf(-n_exp)
}

/// Volumetric lateral exchange rate `Q_mix = E_eff * (h * dx) / (W_total / 2)` (m³/s;
/// `ref:fischer1979`) between two parallel lane blocks sharing side-port length `dx_m`.
#[must_use]
pub fn lateral_exchange_flow(
    e_eff_m2s: f64,
    interface_depth_m: f64,
    dx_m: f64,
    total_width_m: f64,
) -> f64 {
    let w_half = 0.5 * total_width_m;
    if w_half <= 0.0 || interface_depth_m <= 0.0 || dx_m <= 0.0 || e_eff_m2s <= 0.0 {
        return 0.0;
    }
    e_eff_m2s * interface_depth_m * dx_m / w_half
}

/// Characteristic complete transverse mixing distance `L_m = 0.1 * U * W^2 / E_eff` (m;
/// `ref:fischer1979`, ch. 5) for parallel lanes entering side-by-side.
#[must_use]
pub fn confluence_mixing_length(velocity_ms: f64, total_width_m: f64, e_eff_m2s: f64) -> f64 {
    if e_eff_m2s <= 0.0 || total_width_m <= 0.0 || velocity_ms <= 0.0 {
        return 0.0;
    }
    0.1 * velocity_ms.abs() * total_width_m * total_width_m / e_eff_m2s
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn zero_density_contrast_reduces_identically_to_fischer_transverse_mixing() {
        let rho_a = bulk_density(0.0, 18.0, 0.0);
        let rho_b = bulk_density(0.0, 18.0, 0.0);
        let gp = reduced_gravity(rho_a, rho_b);
        let ri = bulk_richardson(gp, 12.0, 0.06);
        assert!(gp.abs() < 1e-15);
        assert!(ri.abs() < 1e-15);
        let et = 0.45 * 12.0 * 0.06;
        let e_eff =
            damped_transverse_diffusivity(et, ri, MUNK_ANDERSON_BETA, MUNK_ANDERSON_EXPONENT);
        assert!((e_eff - et).abs() < 1e-15);
    }

    #[test]
    fn warm_clear_vs_cool_turbid_lanes_stretch_mixing_length_over_three_orders_of_magnitude() {
        let rho_warm = bulk_density(0.0, 30.0, 0.005);
        let rho_turbid = bulk_density(0.0, 22.0, 0.400);
        assert!(rho_turbid > rho_warm + 2.0);
        let gp = reduced_gravity(rho_warm, rho_turbid);
        let h = 20.0;
        let u_star = 0.089;
        let ri = bulk_richardson(gp, h, u_star);
        assert!(ri > 50.0);
        let et = 0.45 * h * u_star;
        let e_eff =
            damped_transverse_diffusivity(et, ri, MUNK_ANDERSON_BETA, MUNK_ANDERSON_EXPONENT);
        let stretch = confluence_mixing_length(1.4, 3_000.0, e_eff)
            / confluence_mixing_length(1.4, 3_000.0, et);
        assert!(stretch > 1_500.0, "expected >1500x stretch, got {stretch}");
        let q_mix = lateral_exchange_flow(e_eff, h, 1_000.0, 3_000.0);
        assert!(q_mix > 0.0 && q_mix < 1.0);
    }
}
