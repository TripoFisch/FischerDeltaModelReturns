//! Longitudinal dispersion in rivers, after Fischer.
//!
//! References: Fischer, List, Koh, Imberger and Brooks, *Mixing in Inland and
//! Coastal Waters* (Academic Press, 1979; ref:fischer1979), chapter 5; Fischer,
//! *Longitudinal Dispersion in Laboratory and Natural Streams* (Caltech, 1966;
//! ref:fischer1966).

use crate::G;

/// Shear velocity u* = √(g d S), m/s, for mean depth `depth` (m) and energy slope `slope`.
#[must_use]
pub fn shear_velocity(depth: f64, slope: f64) -> f64 {
    (G * depth * slope).sqrt()
}

/// Fischer's estimate of the longitudinal dispersion coefficient, m²/s:
/// K = 0.011 U² W² / (d u*).
///
/// `velocity` U (m/s), `width` W (m), `depth` d (m) and `shear_velocity` u* (m/s).
/// Good only to within a factor of several (specification section 7.1).
#[must_use]
pub fn fischer_k(velocity: f64, width: f64, depth: f64, shear_velocity: f64) -> f64 {
    debug_assert!(depth > 0.0 && shear_velocity > 0.0);
    0.011 * velocity * velocity * width * width / (depth * shear_velocity)
}

/// How far below a release Fischer's (Taylor's) one-dimensional dispersion
/// holds, m: x = U · 6T, with T = 0.30 l² / (r u*) the Lagrangian time scale
/// (Fischer 1966, ref:fischer1966, eq. 57). Taylor's theory "should be applied
/// only in the diffusive period", t/T > 6 (the same, summary item 5); nearer,
/// the cloud is still being sheared out and more lopsided than a dispersion
/// coefficient gives.
///
/// `velocity` U (m/s); `length` l (m), the surface distance from the thread of
/// maximum velocity to the furthest bank, the half width for a symmetric
/// channel; `hydraulic_radius` r (m); `shear_velocity` u* (m/s).
#[must_use]
pub fn fickian_distance(
    velocity: f64,
    length: f64,
    hydraulic_radius: f64,
    shear_velocity: f64,
) -> f64 {
    debug_assert!(hydraulic_radius > 0.0 && shear_velocity > 0.0);
    6.0 * 0.30 * velocity * length * length / (hydraulic_radius * shear_velocity)
}

/// Elder's lateral mixing coefficient as Fischer adopts it for rivers,
/// ε = 0.23 d u* (Fischer 1966, ref:fischer1966, section II-F, eq. 23).
pub const ELDER_LATERAL: f64 = 0.23;

/// Deng, Singh and Bengtsson's transverse mixing in natural rivers,
/// `ε_t = ε_t0 d u*` with `ε_t0 = 0.145 + (U/u*)(W/d)^1.38 / 3520` (Deng et al.
/// 2001, ref:deng2001, eqs. 22 and 23): a straight channel's 0.145 (near Elder's
/// 0.23 d u*) plus the mixing that a natural channel's bends and
/// irregularities add, rising with its width over its depth and its velocity
/// over its shear velocity. Judged on the Maryland and Rhine dye clouds
/// (`tools/validation/maryland_dye`, `rhine_dye`; issue #145).
pub const DENG_STRAIGHT: f64 = 0.145;
/// The divisor of Deng et al.'s irregular-channel term (ref:deng2001, eq. 22).
pub const DENG_DIVISOR: f64 = 3520.0;
/// The exponent of W/d in Deng et al.'s irregular-channel term (ref:deng2001, eq. 22).
pub const DENG_EXPONENT: f64 = 1.38;

/// Lateral mixing across a natural river, m²/s, by Deng et al.'s law
/// (`DENG_STRAIGHT`): velocity U (m/s), width W (m), depth d (m), shear
/// velocity u* (m/s).
#[must_use]
pub fn transverse_mixing(velocity: f64, width: f64, depth: f64, shear_velocity: f64) -> f64 {
    debug_assert!(depth > 0.0 && shear_velocity > 0.0);
    let eps = (DENG_STRAIGHT
        + (velocity.abs() / shear_velocity) * (width / depth).max(0.0).powf(DENG_EXPONENT)
            / DENG_DIVISOR)
        * depth
        * shear_velocity;
    eps.max(0.0)
}

/// The strength c of the cross-channel velocity profile
/// u = U (1 + c (1/3 − η²)), η from −1 at one bank to 1 at the other (its
/// mean is U, its mean square deviation c² 4/45 U²).
///
/// With lateral mixing ε, Taylor's long-time dispersion for this profile is
/// K = (1/(W ε)) ∫ q² dy, q(y) = ∫₀ʸ u′ dy′, which comes to
/// K = c² U² W² / (472.5 ε). c is chosen so that K is Fischer's
/// 0.011 U² W² / (d u*) when ε = 0.23 d u*: c² = 0.011 × 472.5 × 0.23, so
/// c ≈ 1.093. Water at the banks then moves at 0.27 U and mid-channel at
/// 1.36 U, and near a release the cloud is as skewed as that shear makes it,
/// the same mechanism (Fischer 1966, eqs. 40 and 57) at every distance.
#[must_use]
pub fn shear_profile_c() -> f64 {
    (0.011 * 472.5 * ELDER_LATERAL).sqrt()
}

/// The rate, per second, at which a parcel in the flow is taken into
/// dead-zone storage (groyne fields) where the reach publishes a storage
/// ratio β; a stored parcel leaves at rate `DEAD_ZONE_EXCHANGE / β`, so in the
/// long run a share β/(1 + β) is stored and a cloud travels at U/(1 + β): its
/// lag coefficient is β, as van Mazijk's dead-zone model has it (1996,
/// ref:vanmazijk1996, section 4.4). The rate sets only the cloud's shape (how
/// long its tail is), not its lag. Empirical (FDMR): fitted on one measured
/// cloud and judged on another branch's, held out
/// (`tools/validation/rhine_dye/simulate.py`).
pub const DEAD_ZONE_EXCHANGE: f64 = 1.0e-5;

/// Dispersion coefficient from the change of temporal moments of a tracer
/// passing two stations (Fischer's change-of-moment method), m²/s:
///
/// K = U²/2 · (σ²₂ − σ²₁) / (t̄₂ − t̄₁)
///
/// `velocity` U (m/s); `mean_*` the centroid times (s) and `var_*` the temporal
/// variances (s²) of the passing signal at the upstream (1) and downstream (2) stations.
#[must_use]
pub fn change_of_moment_k(velocity: f64, mean_1: f64, var_1: f64, mean_2: f64, var_2: f64) -> f64 {
    debug_assert!(mean_2 > mean_1);
    0.5 * velocity * velocity * (var_2 - var_1) / (mean_2 - mean_1)
}

/// Baroclinic longitudinal dispersion multiplier `1 + gamma * (S_excess / S_ref)^p`
/// (`#289`, `ref:fischer1972`, `ref:fischer1979`, ch. 7): captures enhanced
/// gravitational-circulation spreading in the stratified core while collapsing
/// cleanly to `1.0` (`L_eff -> L_bg`) at the freshwater toe so low-level salt
/// does not over-spread upriver.
#[must_use]
pub fn baroclinic_dispersion_scale(
    salinity_excess: f64,
    reference_salinity: f64,
    gamma: f64,
    exponent: f64,
) -> f64 {
    if !salinity_excess.is_finite()
        || !reference_salinity.is_finite()
        || salinity_excess <= 0.0
        || reference_salinity <= 0.0
        || gamma <= 0.0
        || exponent <= 0.0
    {
        return 1.0;
    }
    1.0 + gamma * (salinity_excess / reference_salinity).powf(exponent)
}

/// Shallow-channel cubic depth attenuation `(depth_m / ref_strait_depth_m)^3` (`<= 1.0`)
/// for gravitational exchange dispersion (`#289`, `ref:fischer1972`, `ref:fischer1979`, ch. 7):
/// two-layer estuarine gravitational circulation scales strongly with depth (`K_g ~ h^3`),
/// collapsing naturally as deep coastal straits transition into shallow river channels.
#[must_use]
pub fn baroclinic_depth_attenuation(depth_m: f64, ref_strait_depth_m: f64) -> f64 {
    if !depth_m.is_finite()
        || !ref_strait_depth_m.is_finite()
        || ref_strait_depth_m <= 0.0
    {
        return 1.0;
    }
    if depth_m <= 0.0 {
        return 0.0;
    }
    (depth_m / ref_strait_depth_m).clamp(0.0, 1.0).powi(3)
}

/// Integrate the Richardson-braked baroclinic salinity decay profile over
/// distance `dx_m` upstream from `s_seaward` toward freshwater background
/// `s_fresh`, scaling `gamma` by shallow-channel cubic depth attenuation when
/// `ref_strait_depth_m > 0` (`#289`, `ref:fischer1972`, `ref:munk1948`).
#[must_use]
#[allow(clippy::too_many_arguments)]
pub fn step_ri_braked_profile_depth_gated(
    s_seaward: f64,
    s_fresh: f64,
    dx_m: f64,
    l_bg_m: f64,
    gamma: f64,
    s_ref: f64,
    substeps: usize,
    depth_m: f64,
    ref_strait_depth_m: f64,
) -> f64 {
    let gamma_eff = gamma * baroclinic_depth_attenuation(depth_m, ref_strait_depth_m);
    step_ri_braked_profile(s_seaward, s_fresh, dx_m, l_bg_m, gamma_eff, s_ref, substeps)
}

/// Integrate the Richardson-braked baroclinic salinity decay profile over
/// distance `dx_m` upstream from `s_seaward` toward freshwater background
/// `s_fresh` (`#289`, `ref:fischer1972`, `ref:munk1948`) using its exact
/// closed-form implicit integral (`q + (A/p)(1 - e^{-pq}) = dx / L_bg`,
/// `p = 3/2`, `q = ln(E_0 / E)`), eliminating substep discretization bias.
#[must_use]
pub fn step_ri_braked_profile(
    s_seaward: f64,
    s_fresh: f64,
    dx_m: f64,
    l_bg_m: f64,
    gamma: f64,
    s_ref: f64,
    _substeps: usize,
) -> f64 {
    if !s_seaward.is_finite() || !s_fresh.is_finite() {
        return 0.0;
    }
    if !dx_m.is_finite() || dx_m <= 0.0 || !l_bg_m.is_finite() || l_bg_m <= 0.0 {
        return s_seaward;
    }
    let excess = (s_seaward - s_fresh).max(0.0);
    if excess == 0.0 {
        return s_fresh;
    }
    let d = dx_m / l_bg_m;
    if !gamma.is_finite() || !s_ref.is_finite() || gamma <= 0.0 || s_ref <= 0.0 {
        return s_fresh + excess * (-d).exp();
    }
    let p = 1.5_f64;
    let a = gamma * (excess / s_ref).powf(p);
    if !a.is_finite() || a <= 0.0 {
        return s_fresh + excess * (-d).exp();
    }
    // Exact implicit equation on q in [0, d]:
    //   f(q) = q - (a / p) * expm1(-p * q) - d = 0,  f'(q) = 1 + a * exp(-p * q) >= 1.
    let mut lo = 0.0_f64;
    let mut hi = d;
    let mut q = (d / (1.0 + a)).clamp(0.0, d);
    for _ in 0..12 {
        let ep = (-p * q).exp();
        let f = q - (a / p) * (-p * q).exp_m1() - d;
        if f.abs() <= 1e-14 * d.max(1.0) {
            break;
        }
        if f < 0.0 {
            lo = q;
        } else {
            hi = q;
        }
        let fp = 1.0 + a * ep;
        let cand = q - f / fp;
        q = if cand > lo && cand < hi {
            cand
        } else {
            0.5 * (lo + hi)
        };
    }
    s_fresh + excess * (-q).exp()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shear_velocity_textbook() {
        // d = 2 m, S = 1e-4: u* = sqrt(9.81 * 2 * 1e-4) = 0.04429 m/s
        assert!((shear_velocity(2.0, 1e-4) - 0.044_294).abs() < 1e-5);
    }

    #[test]
    fn fischer_k_textbook() {
        // U = 0.5 m/s, W = 50 m, d = 2 m, u* = 0.05 m/s:
        // K = 0.011 * 0.25 * 2500 / (2 * 0.05) = 68.75 m²/s
        assert!((fischer_k(0.5, 50.0, 2.0, 0.05) - 68.75).abs() < 1e-9);
    }

    #[test]
    fn transverse_mixing_is_dengs() {
        // U = 0.5 m/s, W = 50 m, d = 1 m, u* = 0.05 m/s: U/u* = 10, W/d = 50,
        // 50^1.38 = 221.09, ε_t0 = 0.145 + 10 × 221.09 / 3520 = 0.7731,
        // ε_t = 0.7731 × 1 × 0.05 = 0.03866 m²/s.
        assert!((transverse_mixing(0.5, 50.0, 1.0, 0.05) - 0.038_66).abs() < 1e-5);
        // A narrow, slow channel is near the straight channel's 0.145 d u*.
        let eps = transverse_mixing(0.1, 5.0, 1.0, 0.05);
        assert!((eps / 0.05 - DENG_STRAIGHT).abs() < 0.01);
    }

    #[test]
    fn fischer_k_scales_as_u_squared_w_squared() {
        let k = fischer_k(0.5, 50.0, 2.0, 0.05);
        assert!((fischer_k(1.0, 50.0, 2.0, 0.05) / k - 4.0).abs() < 1e-12);
        assert!((fischer_k(0.5, 100.0, 2.0, 0.05) / k - 4.0).abs() < 1e-12);
    }

    #[test]
    fn fickian_distance_fischer_example() {
        // Fischer 1966 p. 215: a river a mile wide and 25 ft deep, u* = 0.1 ft/s,
        // has a convective period of "the first 1200 hours". With l the half
        // width, 6T = 1.8 * 2640^2 / (25 * 0.1) s = 1394 h, as approximate as his.
        let ft = 0.3048;
        let six_t = fickian_distance(1.0, 2640.0 * ft, 25.0 * ft, 0.1 * ft) / 3600.0;
        assert!((six_t - 1393.9).abs() < 0.1);
        assert!((six_t / 1200.0 - 1.0).abs() < 0.2);
    }

    #[test]
    fn the_shear_profile_gives_fischers_k_by_taylors_integral() {
        // K = (1/(W ε)) ∫ q² dy by quadrature, for the profile at c, against
        // Fischer's 0.011 U² W² / (d u*) with ε = 0.23 d u*.
        let (u, w, d, ustar) = (0.8_f64, 60.0_f64, 2.5_f64, 0.07_f64);
        let eps = ELDER_LATERAL * d * ustar;
        let c = shear_profile_c();
        let n = 20_000;
        let dy = w / f64::from(n);
        let (mut q, mut integral) = (0.0, 0.0);
        for i in 0..n {
            let eta = 2.0 * (f64::from(i) + 0.5) * dy / w - 1.0;
            q += u * c * (1.0 / 3.0 - eta * eta) * dy;
            integral += q * q * dy;
        }
        let k = integral / (w * eps);
        let fischer = fischer_k(u, w, d, ustar);
        assert!((k / fischer - 1.0).abs() < 1e-3, "{k} against {fischer}");
        // the banks still move downstream
        assert!(1.0 - c * 2.0 / 3.0 > 0.2);
    }

    #[test]
    fn change_of_moment_recovers_known_k() {
        // A slug in uniform flow: in time, the variance at distance x is 2Kx/U³,
        // and the centroid is at x/U. Between x1 and x2 the method gives K back.
        let (u, k) = (0.6_f64, 40.0_f64);
        let (x1, x2) = (5_000.0, 25_000.0);
        let var = |x: f64| 2.0 * k * x / u.powi(3);
        let got = change_of_moment_k(u, x1 / u, var(x1), x2 / u, var(x2));
        assert!((got - k).abs() < 1e-9);
    }

    #[test]
    fn exact_implicit_ri_profile_matches_closed_form_integral() {
        // Independent exact benchmark: E0 = 9820, S_fresh = 180 (S0 = 10000),
        // dx = 28000, L_bg = 3500 (d = 8), gamma = 2, S_ref = 8000 => 200.19253253779698.
        let s_out = step_ri_braked_profile(10_000.0, 180.0, 28_000.0, 3_500.0, 2.0, 8_000.0, 25);
        assert!((s_out - 200.192_532_537_797).abs() < 1e-9, "got {s_out}");
    }

    #[test]
    fn ri_braked_profile_matches_exponential_when_gamma_zero_and_curbs_toe_tail() {
        let s_const = step_ri_braked_profile(10_000.0, 180.0, 12_000.0, 6_000.0, 0.0, 8_000.0, 25);
        let exact = 180.0 + (10_000.0 - 180.0) * (-2.0_f64).exp();
        assert!((s_const - exact).abs() < 1e-9);

        // With gamma > 0 and shorter background L_bg, seaward high-S spreads while freshwater toe cuts off sharply.
        let s_near = step_ri_braked_profile(10_000.0, 180.0, 6_000.0, 3_500.0, 2.0, 8_000.0, 25);
        let s_far = step_ri_braked_profile(10_000.0, 180.0, 28_000.0, 3_500.0, 2.0, 8_000.0, 25);
        assert!(s_near > 3_500.0);
        assert!(s_far < 220.0);
    }
}
