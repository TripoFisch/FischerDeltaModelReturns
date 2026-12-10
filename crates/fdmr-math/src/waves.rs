//! Linear gravity-wave dispersion, energy-flux shoaling, and depth-limited breaking (`#263`).
//!
//! Pure reduced-order 1D/2D coastal bar wave mechanics (`ref:battjes1978`), with zero
//! place names. Solves linear dispersion `omega^2 = g k tanh(k h)`, propagates wave
//! energy flux `E c_g = const` onto shallow bars and shoals, caps significant height
//! by depth-limited breaking `H_s <= gamma_b h`, and provides an explicitly directional
//! wave-action current-refraction factor when relative wave-current angle is known.

use std::f64::consts::TAU;

use crate::G;

/// Verified estuarine/coastal bar depth-limited significant-wave breaker index `gamma_b`
/// (`H_s <= gamma_b * h`; `#263`, `ref:battjes1978`).
pub const DEFAULT_BREAKER_GAMMA: f64 = 0.55;

/// Solve linear gravity-wave dispersion `omega^2 = g k tanh(k h)` for wavenumber `k` (rad/m)
/// given angular frequency `omega_rad_s` (rad/s) and water depth `depth_m` (m).
#[must_use]
pub fn solve_wavenumber(omega_rad_s: f64, depth_m: f64) -> f64 {
    if !omega_rad_s.is_finite() || !depth_m.is_finite() || omega_rad_s <= 0.0 || depth_m <= 1e-4 {
        return 0.0;
    }
    let k_deep = omega_rad_s * omega_rad_s / G;
    let kh_deep = k_deep * depth_m;
    // Asymptotic deep water: tanh(kh) == 1 to machine precision
    if kh_deep > 20.0 {
        return k_deep;
    }
    // Eckart (1952) initial guess accurate to <5% everywhere
    let mut kh = kh_deep / (kh_deep.tanh()).sqrt().max(1e-6);
    for _ in 0..16 {
        let th = kh.tanh();
        let sech2 = 1.0 - th * th;
        let f = kh * th - kh_deep;
        let df = th + kh * sech2;
        if df <= 1e-15 {
            break;
        }
        let step = f / df;
        kh = (kh - step).max(1e-9);
        if step.abs() <= 1e-13 * kh {
            break;
        }
    }
    kh / depth_m
}

/// Linear wave wavenumber `k` (rad/m), phase celerity `c` (m/s), and group speed `c_g` (m/s)
/// for peak/energy period `period_s` (s) and local depth `depth_m` (m).
#[must_use]
pub fn phase_and_group_speed(period_s: f64, depth_m: f64) -> (f64, f64, f64) {
    if !period_s.is_finite() || !depth_m.is_finite() || period_s <= 0.05 || depth_m <= 1e-4 {
        return (0.0, 0.0, 0.0);
    }
    let omega = TAU / period_s;
    let k = solve_wavenumber(omega, depth_m);
    if k <= 0.0 {
        return (0.0, 0.0, 0.0);
    }
    let c = omega / k;
    let two_kh = 2.0 * k * depth_m;
    let n_factor = if two_kh > 50.0 {
        0.5
    } else {
        f64::midpoint(1.0, two_kh / two_kh.sinh())
    };
    (k, c, c * n_factor)
}

/// Propagate offshore significant wave height `hs_offshore_m` (m) with peak period `tp_s` (s)
/// from `depth_offshore_m` (m) onto local bar/shoal depth `depth_local_m` (m) by linear
/// energy-flux conservation (`E c_g = const`, `K_s = sqrt(c_{g,0} / c_g)`) capped by
/// Battjes-Janssen depth-limited breaking `H_s <= gamma_b * depth_local_m` (`#263`, `ref:battjes1978`).
///
/// Returns `(hs_local_m, shoaling_coeff_ks, is_breaking)`.
#[must_use]
pub fn shoal_significant_height(
    hs_offshore_m: f64,
    tp_s: f64,
    depth_offshore_m: f64,
    depth_local_m: f64,
    gamma_b: f64,
) -> (f64, f64, bool) {
    if !hs_offshore_m.is_finite()
        || !tp_s.is_finite()
        || !depth_offshore_m.is_finite()
        || !depth_local_m.is_finite()
        || !gamma_b.is_finite()
    {
        return (0.0, 1.0, false);
    }
    let hs0 = hs_offshore_m.max(0.0);
    let h_loc = depth_local_m.max(0.0);
    if hs0 <= 0.0 || h_loc <= 1e-3 {
        return (0.0, 0.0, h_loc <= 1e-3 && hs0 > 0.0);
    }
    let (_, _, cg0) = phase_and_group_speed(tp_s, depth_offshore_m.max(h_loc));
    let (_, _, cg_loc) = phase_and_group_speed(tp_s, h_loc);
    if cg0 <= 0.0 || cg_loc <= 0.0 {
        return (hs0, 1.0, false);
    }
    let ks = (cg0 / cg_loc).sqrt();
    let hs_unbroken = hs0 * ks;
    let h_max = gamma_b.max(0.05) * h_loc;
    if hs_unbroken > h_max {
        (h_max, ks, true)
    } else {
        (hs_unbroken, ks, false)
    }
}

/// Directional wave-action height factor `sqrt(c_{g,0} / max(c_g + u * cos_theta, 0.20 * c_g))`
/// (`#263`), requiring explicit `cos_wave_current = cos(theta_wave - theta_current)` in `[-1, 1]`
/// so opposing ebb jets steepen waves (`cos_wave_current < 0`) and following flood currents
/// flatten waves (`cos_wave_current > 0`) without assuming 1D collinearity when angle is unknown.
#[must_use]
pub fn wave_action_current_factor(
    cg_offshore_m_s: f64,
    cg_local_m_s: f64,
    current_speed_m_s: f64,
    cos_wave_current: f64,
) -> f64 {
    if !cg_offshore_m_s.is_finite()
        || !cg_local_m_s.is_finite()
        || !current_speed_m_s.is_finite()
        || !cos_wave_current.is_finite()
        || cg_offshore_m_s <= 0.0
        || cg_local_m_s <= 0.0
    {
        return 1.0;
    }
    let u_par = current_speed_m_s * cos_wave_current.clamp(-1.0, 1.0);
    let denom = (cg_local_m_s + u_par).max(0.20 * cg_local_m_s);
    (cg_offshore_m_s / denom).sqrt()
}

/// Solve the 1D Doppler-shifted linear dispersion relation
/// `sqrt(g k tanh(k h)) + k u_parallel = omega` on the physically connected incoming
/// lower-`k` branch (`#263`, `#298`).
///
/// Returns `Some((k, sigma, cg_intrinsic))` when waves propagate (`cg_intrinsic + u_parallel > 0`),
/// or `None` when opposing current blocks the wave (`omega` exceeds the branch maximum).
#[must_use]
#[allow(clippy::too_many_lines)]
pub fn solve_doppler_wavenumber(
    omega_rad_s: f64,
    depth_m: f64,
    u_parallel_m_s: f64,
) -> Option<(f64, f64, f64)> {
    if !omega_rad_s.is_finite()
        || !depth_m.is_finite()
        || !u_parallel_m_s.is_finite()
        || omega_rad_s <= 0.0
        || depth_m <= 1e-4
    {
        return None;
    }
    let intrinsic_and_cg = |k: f64| -> (f64, f64) {
        let kh = k * depth_m;
        let th = if kh > 20.0 { 1.0 } else { kh.tanh() };
        let sigma = (G * k * th).max(0.0).sqrt();
        if sigma <= 0.0 || k <= 0.0 {
            return (0.0, 0.0);
        }
        let c = sigma / k;
        let two_kh = 2.0 * kh;
        let n_fac = if two_kh > 50.0 {
            0.5
        } else {
            f64::midpoint(1.0, two_kh / two_kh.sinh())
        };
        (sigma, c * n_fac)
    };

    let k0 = solve_wavenumber(omega_rad_s, depth_m);
    if k0 <= 0.0 {
        return None;
    }
    if u_parallel_m_s.abs() <= 1e-9 {
        let (sig, cg) = intrinsic_and_cg(k0);
        return Some((k0, sig, cg));
    }

    // For opposing current (u_parallel < 0), omega(k) = sigma(k) + k * u_parallel reaches a unique
    // maximum at k_block where cg(k_block) + u_parallel = 0 (in deep water, k_block = g / (4 u^2),
    // omega_max = g / (4 |u|)). Locate a bracket [lo, hi] strictly on the incoming branch cg + u > 0.
    if u_parallel_m_s < 0.0 {
        // Deep-water upper bound on k_block is g / (4 u^2); shallow water blocks at even smaller/finite k
        // if sqrt(g h) <= |u|.
        if (G * depth_m).sqrt() <= -u_parallel_m_s {
            return None;
        }
        // Find k_peak where d(sigma + k u)/dk = cg + u = 0 by bisection on [0, k_hi_search].
        let mut a = 1e-9_f64;
        let mut b = (G / (4.0 * u_parallel_m_s * u_parallel_m_s)).max(4.0 * k0);
        while intrinsic_and_cg(b).1 + u_parallel_m_s > 0.0 && b < 1e4 {
            b *= 2.0;
        }
        for _ in 0..40 {
            let mid = f64::midpoint(a, b);
            if intrinsic_and_cg(mid).1 + u_parallel_m_s > 0.0 {
                a = mid;
            } else {
                b = mid;
            }
        }
        let k_block = a;
        let (sig_b, _) = intrinsic_and_cg(k_block);
        if sig_b + k_block * u_parallel_m_s <= omega_rad_s {
            return None; // Wave blocked!
        }
        let mut lo = 0.0_f64;
        let mut hi = k_block;
        let mut k = k0.min(0.95 * k_block).max(1e-8);
        for _ in 0..20 {
            let (sig, cg) = intrinsic_and_cg(k);
            let f = sig + k * u_parallel_m_s - omega_rad_s;
            if f.abs() <= 1e-13 * omega_rad_s {
                return Some((k, sig, cg));
            }
            if f < 0.0 {
                lo = k;
            } else {
                hi = k;
            }
            let df = (cg + u_parallel_m_s).max(1e-9);
            let cand = k - f / df;
            k = if cand > lo && cand < hi {
                cand
            } else {
                f64::midpoint(lo, hi)
            };
        }
        let (sig, cg) = intrinsic_and_cg(k);
        Some((k, sig, cg))
    } else {
        // Following current (u_parallel > 0): sigma(k) + k u is strictly increasing with k < k0.
        let mut lo = 0.0_f64;
        let mut hi = k0;
        let mut k = (omega_rad_s / (omega_rad_s / k0 + u_parallel_m_s)).clamp(1e-9, k0);
        for _ in 0..20 {
            let (sig, cg) = intrinsic_and_cg(k);
            let f = sig + k * u_parallel_m_s - omega_rad_s;
            if f.abs() <= 1e-13 * omega_rad_s {
                return Some((k, sig, cg));
            }
            if f < 0.0 {
                lo = k;
            } else {
                hi = k;
            }
            let cand = k - f / (cg + u_parallel_m_s).max(1e-9);
            k = if cand > lo && cand < hi {
                cand
            } else {
                f64::midpoint(lo, hi)
            };
        }
        let (sig, cg) = intrinsic_and_cg(k);
        Some((k, sig, cg))
    }
}

/// Complete Bretherton–Garrett steady wave-action height ratio `H_1 / H_0` from reference state
/// `(depth_ref_m, u_ref_parallel_m_s)` to local state `(depth_local_m, u_local_parallel_m_s)`
/// at absolute period `period_s` (`#263`, `#298`):
/// `H_1 / H_0 = sqrt((sigma_1 / sigma_0) * (cg_0 + U_0) / (cg_1 + U_1))`.
///
/// Includes both bathymetric shoaling and current refraction/Doppler shift in a single
/// self-consistent transformation (never double-counting shoaling). Returns `(ratio, is_blocked)`;
/// when blocked (`cg_1 + U_1 <= 0`), caps ratio cleanly at `2.5` and sets `is_blocked = true`.
#[must_use]
pub fn wave_action_doppler_factor(
    period_s: f64,
    depth_ref_m: f64,
    u_ref_parallel_m_s: f64,
    depth_local_m: f64,
    u_local_parallel_m_s: f64,
) -> (f64, bool) {
    if !period_s.is_finite()
        || !depth_ref_m.is_finite()
        || !depth_local_m.is_finite()
        || period_s <= 0.05
        || depth_ref_m <= 1e-3
        || depth_local_m <= 1e-3
    {
        return (1.0, false);
    }
    let u0 = if u_ref_parallel_m_s.is_finite() {
        u_ref_parallel_m_s
    } else {
        0.0
    };
    let u1 = if u_local_parallel_m_s.is_finite() {
        u_local_parallel_m_s
    } else {
        0.0
    };
    let omega = TAU / period_s;
    let Some((_, sig0, cg0)) = solve_doppler_wavenumber(omega, depth_ref_m, u0) else {
        return (1.0, false);
    };
    let Some((_, sig1, cg1)) = solve_doppler_wavenumber(omega, depth_local_m, u1) else {
        return (2.5, true);
    };
    let num = sig1 * (cg0 + u0);
    let den = sig0 * (cg1 + u1);
    if den <= 1e-6 * num.max(1.0) {
        return (2.5, true);
    }
    ((num / den).max(0.0).sqrt().min(2.5), false)
}

/// Centerline ebb-jet speed `u(x)` (m/s) at offshore distance `dist_offshore_m` (m)
/// seaward of an inlet throat of width `width_throat_m` (m) over bar depth `depth_bar_m` (m)
/// with quadratic bed friction coefficient `cf_bed` (`#263`, `#298`).
///
/// Combines 2D turbulent plane-jet lateral spreading `sqrt(2.4 * W_throat / x)` past the
/// potential core (`x > 2.4 * W_throat`) with shallow-shelf frictional momentum decay
/// `exp(-cf_bed * x / (2 * h_bar))`. Non-finite inputs safely return `0.0`.
#[must_use]
pub fn albertson_ebb_jet_decay(
    u_throat_m_s: f64,
    dist_offshore_m: f64,
    width_throat_m: f64,
    depth_bar_m: f64,
    cf_bed: f64,
) -> f64 {
    if !u_throat_m_s.is_finite()
        || !dist_offshore_m.is_finite()
        || !width_throat_m.is_finite()
        || !depth_bar_m.is_finite()
        || !cf_bed.is_finite()
        || width_throat_m <= 0.0
        || depth_bar_m <= 0.0
    {
        return 0.0;
    }
    let x = dist_offshore_m.max(0.0);
    let core_len = 2.4 * width_throat_m;
    let spread = if x <= core_len {
        1.0
    } else {
        (core_len / x).sqrt()
    };
    let fric = (-cf_bed.max(0.0) * x / (2.0 * depth_bar_m.max(0.25))).exp();
    u_throat_m_s * spread * fric
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dispersion_recovers_deep_and_shallow_asymptotes_to_high_precision() {
        // Deep water: T = 8 s in h = 300 m -> kh ~ 18.9, tanh(kh) = 1 - 7.7e-17 -> k = omega^2 / g, cg = c / 2
        let t_deep = 8.0;
        let omega = TAU / t_deep;
        let (k_d, c_d, cg_d) = phase_and_group_speed(t_deep, 300.0);
        let k_exact = omega * omega / G;
        assert!((k_d - k_exact).abs() / k_exact < 1e-13);
        assert!((cg_d / c_d - 0.5).abs() < 1e-12);
        // Intermediate water (h = 18 m): verify dispersion residual omega^2 = g k tanh(k h) to machine precision!
        let (k_m, _, _) = phase_and_group_speed(11.0, 18.0);
        let om_m = TAU / 11.0;
        assert!((G * k_m * (k_m * 18.0).tanh() - om_m * om_m).abs() < 1e-13);

        // Very shallow water: T = 16 s in h = 0.1 m -> c -> sqrt(g h), cg -> c
        let (_, c_s, cg_s) = phase_and_group_speed(16.0, 0.1);
        let c_shallow = (G * 0.1).sqrt();
        assert!((c_s - c_shallow).abs() / c_shallow < 1e-3);
        assert!((cg_s / c_s - 1.0).abs() < 1e-3);
    }

    #[test]
    fn shoaling_amplifies_long_swell_and_caps_storm_waves_on_shallow_bar() {
        // Moderate 1.2 m, 14 s swell shoaling from 128 m shelf onto 10 m bar: unbroken shoaling Ks > 1.1
        let (hs_mod, ks, brk_mod) =
            shoal_significant_height(1.2, 14.0, 128.0, 10.0, DEFAULT_BREAKER_GAMMA);
        assert!(ks > 1.10);
        assert!(!brk_mod);
        assert!(hs_mod > 1.32);

        // Severe 6.5 m, 15 s storm swell onto 8.0 m outer bar: breaks cleanly at gamma_b * h = 4.40 m
        let (hs_storm, _, brk_storm) =
            shoal_significant_height(6.5, 15.0, 128.0, 8.0, DEFAULT_BREAKER_GAMMA);
        assert!(brk_storm);
        assert!((hs_storm - 0.55 * 8.0).abs() < 1e-12);

        // Opposing ebb current (cos = -1) steepens waves relative to slack (cos = 0) and flood (cos = +1)
        let f_ebb = wave_action_current_factor(11.0, 7.5, 1.8, -1.0);
        let f_slack = wave_action_current_factor(11.0, 7.5, 1.8, 0.0);
        let f_flood = wave_action_current_factor(11.0, 7.5, 1.8, 1.0);
        assert!(f_ebb > f_slack && f_slack > f_flood);

        // #298: NaN current speed or cosine safely returns neutral 1.0 (never 2.236x amplification)
        assert_eq!(wave_action_current_factor(11.0, 7.5, f64::NAN, -1.0), 1.0);
        assert_eq!(wave_action_current_factor(11.0, 7.5, 1.8, f64::NAN), 1.0);

        // #298: Albertson plane-jet + bed-friction decay spreads 1.35 m/s throat jet at 10.2 km offshore
        let u_bar = albertson_ebb_jet_decay(1.35, 10_200.0, 1600.0, 10.5, 0.003);
        assert!(u_bar > 0.15 && u_bar < 0.85, "got {u_bar}");
        assert_eq!(
            albertson_ebb_jet_decay(f64::NAN, 10_200.0, 1600.0, 10.5, 0.003),
            0.0
        );

        // Exact Doppler Bretherton-Garrett deep-water probe: T = 10 s, U = -1 m/s => 1.1563323125
        let (f_dop, blocked) = wave_action_doppler_factor(10.0, 500.0, 0.0, 500.0, -1.0);
        assert!(!blocked);
        assert!((f_dop - 1.156_332_312_5).abs() < 1e-5, "got {f_dop}");
    }
}
