//! Salinity from electrical conductivity (specification 7.5).
//!
//! Conductivity is how the Delta measures salt; the map shows salinity. This
//! is the Practical Salinity Scale of 1978 (PSS-78; UNESCO 1981, ref:unesco1981), applied to
//! specific conductance, which is conductivity already corrected to 25 °C.
//! The scale is defined for 2 to 42; below 2, as in most of the Delta, it is
//! extrapolated as it stands. Low-salinity accuracy depends on ionic composition
//! and is not established by the seawater check or conservation of EC-volume.

/// Conductivity of standard seawater (salinity 35) at 25 °C, µS/cm.
pub const SEAWATER_SC: f64 = 53_087.0;

const A: [f64; 6] = [0.0080, -0.1692, 25.3851, 14.0941, -7.0261, 2.7081];
const B: [f64; 6] = [0.0005, -0.0056, -0.0066, -0.0375, 0.0636, -0.0144];
const K: f64 = 0.0162;

/// Practical salinity (psu) from specific conductance (µS/cm at 25 °C).
///
/// Legacy scalar behavior maps nonfinite/nonpositive input to zero. Publishers
/// must preserve missingness separately; Python's `fdmr_plugins.salinity`
/// converts only finite samples. A missing EC observation is not freshwater.
#[must_use]
pub fn practical_salinity(specific_conductance: f64) -> f64 {
    if !specific_conductance.is_finite() || specific_conductance <= 0.0 {
        return 0.0;
    }
    let r = (specific_conductance / SEAWATER_SC).sqrt();
    let t = 25.0 - 15.0;
    let mut s = 0.0;
    let mut dt = 0.0;
    let mut p = 1.0; // r to the power i
    for i in 0..6 {
        s += A[i] * p;
        dt += B[i] * p;
        p *= r;
    }
    (s + t / (1.0 + K * t) * dt).max(0.0)
}

/// 1-atm Equation of State water density `rho(S, T)` (kg/m³, UNESCO 1981 `ref:unesco1981`),
/// valid from fresh river water (`S = 0`) through standard ocean (`S = 35`) to hypersaline
/// inverse-estuary brines (`S > 45`; `#278`).
#[must_use]
pub fn water_density_kg_m3(salinity_psu: f64, temp_c: f64) -> f64 {
    let t = if temp_c.is_finite() {
        temp_c.clamp(-2.0, 45.0)
    } else {
        15.0
    };
    let s = if salinity_psu.is_finite() {
        salinity_psu.max(0.0)
    } else {
        0.0
    };
    // UNESCO EOS-80 pure-water density rho_w(T)
    let rho_w = 999.842_594 + 6.793_952e-2 * t - 9.095_290e-3 * t.powi(2)
        + 1.001_685e-4 * t.powi(3)
        - 1.120_083e-6 * t.powi(4)
        + 6.536_332e-9 * t.powi(5);
    let a = 8.244_93e-1 - 4.0899e-3 * t + 7.6438e-5 * t.powi(2) - 8.2467e-7 * t.powi(3)
        + 5.3875e-9 * t.powi(4);
    let b = -5.724_66e-3 + 1.0227e-4 * t - 1.6546e-6 * t.powi(2);
    let c = 4.8314e-4;
    rho_w + a * s + b * s.powf(1.5) + c * s * s
}

/// Longitudinal estuarine buoyancy & expulsion classification (`#278`, `ref:schijf1953`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum EstuarineRegime {
    /// Positive estuary (`rho_inner < rho_ocean`) with subcritical mouth outflow (`Fr_d < 1`):
    /// salt wedge or partially mixed intrusion enters the channel.
    StandardPositive,
    /// Supercritical river discharge (`Fr_d >= 1` at the mouth, `ref:schijf1953`):
    /// expels the salinity mixing zone entirely onto the continental shelf while barotropic
    /// tides still propagate upriver ("reverse/shelf-pushed estuary", `#278`).
    ShelfExpelledPlume,
    /// Evaporation-dominated hypersaline inverse estuary (`rho_inner > rho_ocean`):
    /// dense inner brine underflows seaward beneath lighter ocean inflow (`#278`).
    HypersalineInverse,
}

impl EstuarineRegime {
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::StandardPositive => "standard_positive",
            Self::ShelfExpelledPlume => "shelf_expelled_plume",
            Self::HypersalineInverse => "hypersaline_inverse",
        }
    }
}

/// Classify estuarine density gradient and mouth densimetric Froude number `Fr_d` (`#278`, `ref:schijf1953`).
/// Returns `(regime, mouth_densimetric_froude, rho_inner_minus_ocean_kg_m3)`.
#[must_use]
pub fn classify_estuarine_regime(
    q_river_m3_s: f64,
    mouth_area_m2: f64,
    mouth_depth_m: f64,
    s_inner_psu: f64,
    t_inner_c: f64,
    s_ocean_psu: f64,
    t_ocean_c: f64,
) -> (EstuarineRegime, f64, f64) {
    let rho_in = water_density_kg_m3(s_inner_psu, t_inner_c);
    let rho_oc = water_density_kg_m3(s_ocean_psu, t_ocean_c);
    let drho = rho_in - rho_oc;
    if drho > 0.05 {
        return (EstuarineRegime::HypersalineInverse, 0.0, drho);
    }
    let g_prime = (crate::G * (-drho).max(0.0) / rho_oc.max(990.0)).max(1e-9);
    let u_mouth = q_river_m3_s.max(0.0) / mouth_area_m2.max(1.0);
    let c_int = (g_prime * mouth_depth_m.max(0.1)).sqrt();
    let fr_d = u_mouth / c_int;
    let regime = if fr_d >= 1.0 {
        EstuarineRegime::ShelfExpelledPlume
    } else {
        EstuarineRegime::StandardPositive
    };
    (regime, fr_d, drho)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn seawater_reads_35() {
        assert!((practical_salinity(SEAWATER_SC) - 35.0).abs() < 1e-3);
    }

    #[test]
    fn delta_waters_read_sensibly() {
        // Fresh river water, about 100 µS/cm: a few hundredths.
        let fresh = practical_salinity(100.0);
        assert!(fresh > 0.0 && fresh < 0.1, "{fresh}");
        // A brackish 10,000 µS/cm, roughly the western Delta at high tide: about 5.7.
        let brackish = practical_salinity(10_000.0);
        assert!((brackish - 5.7).abs() < 0.2, "{brackish}");
        // More conductive water is saltier.
        assert!(practical_salinity(20_000.0) > brackish);
        assert!(practical_salinity(f64::NAN) == 0.0 && practical_salinity(-5.0) == 0.0);
    }

    #[test]
    fn classifies_positive_shelf_expelled_and_hypersaline_inverse_estuaries() {
        // 1. Moderate river (1,000 m3/s through 20,000 m2 x 12 m mouth): subcritical positive estuary
        let (r_pos, fr_pos, drho_pos) =
            classify_estuarine_regime(1_000.0, 20_000.0, 12.0, 0.1, 18.0, 34.5, 14.0);
        assert_eq!(r_pos, EstuarineRegime::StandardPositive);
        assert!(fr_pos < 0.5 && drho_pos < -20.0);

        // 2. Giant undammed tropical flood discharge (220,000 m3/s through 100,000 m2 x 15 m mouth): Fr_d > 1 expels salt onto shelf!
        let (r_exp, fr_exp, _) =
            classify_estuarine_regime(220_000.0, 100_000.0, 15.0, 0.02, 28.0, 35.5, 27.0);
        assert_eq!(r_exp, EstuarineRegime::ShelfExpelledPlume);
        assert!(fr_exp >= 1.0);

        // 3. Arid hypersaline lagoon (S_inner = 43 psu > S_ocean = 35 psu): inverse density gradient!
        let (r_inv, _, drho_inv) =
            classify_estuarine_regime(5.0, 4_000.0, 6.0, 43.0, 26.0, 35.0, 26.0);
        assert_eq!(r_inv, EstuarineRegime::HypersalineInverse);
        assert!(drho_inv > 5.0);
    }
}
