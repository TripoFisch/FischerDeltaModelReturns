//! Two-speed river and dam-removal sediment transport (`#277`).
//!
//! Large sediment pulses (`ref:east2015`) bifurcate sharply by grain size:
//! 1. **Fast washload fines (silt & clay):** low critical shear; advected with water
//!    flow `Q` straight through reaches into estuarine/coastal plumes, driving
//!    Beer-Lambert underwater light extinction (`crate::biology::bed_light_fraction`),
//!    with cohesive bed exchange after Partheniades (1965, `ref:partheniades1965`).
//! 2. **Slow coarse bedload (sand, gravel & cobble):** marches cell-to-cell along
//!    the bed by excess Shields shear stress (`ref:meyerpeter1948`, Wong and Parker
//!    2006 coefficient `3.97`, `ref:wongparker2006`), impounded behind intact dams
//!    (`intact_fraction == 1.0 -> 0` coarse pass-through), aggrading pools and
//!    prograding mouth deltas upon dam removal.
//!
//! Pure physical mechanics with zero species, vegetation, seasonal, or place logic:
//! biological coupling enters exclusively as generic physical numbers
//! ([`SedimentBioModifiers`], `contract/x-biology.toml`).

use crate::biology::{
    bed_light_fraction, DEFAULT_KD_SSC_M2_PER_KG, DEFAULT_KD_WATER_PER_M, MAX_BIO_BLOCKAGE_FRACTION,
};
use crate::G;

/// Freshwater reference density for bed-shear and Shields calculations, kg/m³.
pub const RHO_WATER_KG_M3: f64 = 1_000.0;

/// Quartz-dominated mineral grain density, kg/m³ (`ref:wongparker2006`).
pub const RHO_SEDIMENT_KG_M3: f64 = 2_650.0;

/// Wong and Parker (2006, `ref:wongparker2006`) reanalysis coefficient in the
/// Meyer-Peter and Müller (`ref:meyerpeter1948`) bedload law `q_b* = 3.97 (tau* - tau*_c)^(3/2)`.
pub const WONG_PARKER_MPM_COEFF: f64 = 3.97;

/// Wong and Parker (2006, `ref:wongparker2006`) critical Shields stress `tau*_c` for
/// cohesionless gravel/sand mixtures prior to root-mat cohesion increment `delta_tau_c`.
pub const DEFAULT_CRITICAL_SHIELDS: f64 = 0.0495;

/// Physical grain and bed parameters for the two-speed sediment solver (`#277`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct TwoSpeedSedimentParams {
    /// Representative median grain diameter `D_50` of the coarse bedload fraction (m).
    pub coarse_d50_m: f64,
    /// Baseline critical Shields number `tau*_c0` for bare cohesionless coarse grains.
    pub critical_shields_c0: f64,
    /// Meyer-Peter-Müller dimensionless prefactor (`3.97` per `ref:wongparker2006`).
    pub mpm_alpha: f64,
    /// Fine washload settling velocity `w_s` (m/s).
    pub fines_settling_m_s: f64,
    /// Critical bed shear stress `tau_cd` below which suspended fines deposit (Pa).
    pub fines_tau_deposit_pa: f64,
    /// Critical bed shear stress `tau_ce` above which deposited fines erode (Pa, `ref:partheniades1965`).
    pub fines_tau_erode_pa: f64,
    /// Partheniades cohesive erosion rate constant `M_e` (kg/m²/s, `ref:partheniades1965`).
    pub partheniades_m_kg_m2_s: f64,
    /// Bulk bed porosity `phi_p` (`0..0.85`) used in the Exner bed-elevation equation.
    pub bed_porosity: f64,
    /// Fraction of arriving suspended washload trapped behind a fully intact dam (`0..1`).
    pub dam_fines_trap_fraction: f64,
}

impl Default for TwoSpeedSedimentParams {
    fn default() -> Self {
        Self {
            coarse_d50_m: 0.032, // 32 mm gravel/cobble bedload fraction (ref:east2015)
            critical_shields_c0: DEFAULT_CRITICAL_SHIELDS,
            mpm_alpha: WONG_PARKER_MPM_COEFF,
            fines_settling_m_s: 2.0e-4,
            fines_tau_deposit_pa: 0.25,
            fines_tau_erode_pa: 0.50,
            partheniades_m_kg_m2_s: 3.0e-4,
            bed_porosity: 0.35,
            dam_fines_trap_fraction: 0.20,
        }
    }
}

/// Generic physical modifiers read across the `contract/x-biology.toml` boundary (`#276`, `#277`).
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct SedimentBioModifiers {
    /// Extra Manning roughness `delta n >= 0` (s/m^(1/3)).
    pub delta_manning_n: f64,
    /// Open cross-section blockage fraction `delta A / A` in `[0, MAX_BIO_BLOCKAGE_FRACTION]`.
    pub blockage_fraction: f64,
    /// Added critical bed/bank shear stress `delta tau_c >= 0` (Pa) locking coarse bars.
    pub delta_critical_shear_pa: f64,
    /// Active physical resuspension flux `>= 0` (kg/m²/s).
    pub bioturbation_flux_kg_m2_s: f64,
    /// Fine-silt canopy trapping efficiency `0..1`.
    pub silt_trap_efficiency: f64,
}

/// Instantaneous reach hydraulics supplied to one cell of the two-speed sediment chain.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ReachHydraulics {
    /// Reach length `L` (m).
    pub length_m: f64,
    /// Wetted channel width `W` (m).
    pub width_m: f64,
    /// Mean water depth `h` (m).
    pub depth_m: f64,
    /// Water discharge `Q >= 0` (m³/s).
    pub discharge_m3_s: f64,
    /// Bare-bed Manning roughness `n_bed` (s/m^(1/3)).
    pub manning_n: f64,
}

/// Optional dam at the downstream face of a reach (`#277`, `ref:east2015`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct DamGate {
    /// Dam crest closure fraction `1.0` (fully intact: zero coarse bedload pass-through)
    /// down to `0.0` (fully removed: unrestricted coarse bedload and stored deposit mobilization).
    pub intact_fraction: f64,
}

/// Conserved two-fraction sediment inventory in one reach (`#277`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct TwoSpeedReachState {
    /// Suspended washload fines currently in the water column (kg).
    pub susp_fines_kg: f64,
    /// Fine silt/clay stored on/in the reach bed or reservoir deposit (kg).
    pub bed_fines_kg: f64,
    /// Coarse sand/gravel/cobble stored on the reach bed or reservoir delta (kg).
    pub bed_coarse_kg: f64,
    /// Cumulative Exner bed-elevation change `Delta z_bed` relative to initial bed (m).
    pub bed_aggradation_m: f64,
    /// Optional dam at this reach's downstream exit (`None` for unobstructed reach).
    pub dam: Option<DamGate>,
}

impl TwoSpeedReachState {
    /// New reach with initial water-column fines, bed fines, and bed coarse inventories (kg).
    #[must_use]
    pub fn new(
        susp_fines_kg: f64,
        bed_fines_kg: f64,
        bed_coarse_kg: f64,
        dam_intact_fraction: Option<f64>,
    ) -> Self {
        Self {
            susp_fines_kg: susp_fines_kg.max(0.0),
            bed_fines_kg: bed_fines_kg.max(0.0),
            bed_coarse_kg: bed_coarse_kg.max(0.0),
            bed_aggradation_m: 0.0,
            dam: dam_intact_fraction.map(|f| DamGate {
                intact_fraction: f.clamp(0.0, 1.0),
            }),
        }
    }
}

/// Bed shear stress `tau_b` (Pa) from Manning's equation with effective roughness and
/// unobstructed flow area: `tau_b = rho_w * g * n_eff^2 * U_eff^2 / R_h^(1/3)`.
#[must_use]
pub fn reach_bed_shear_pa(hyd: &ReachHydraulics, bio: &SedimentBioModifiers) -> f64 {
    let w = hyd.width_m.max(0.1);
    let h = hyd.depth_m.max(0.05);
    let block = bio.blockage_fraction.clamp(0.0, MAX_BIO_BLOCKAGE_FRACTION);
    let area_eff = (w * h * (1.0 - block)).max(0.05);
    let u_eff = hyd.discharge_m3_s.max(0.0) / area_eff;
    let rh = (w * h) / (w + 2.0 * h);
    let n_eff = (hyd.manning_n.max(0.005) + bio.delta_manning_n.max(0.0)).max(0.005);
    RHO_WATER_KG_M3 * G * n_eff * n_eff * u_eff * u_eff / rh.powf(1.0 / 3.0)
}

/// Meyer-Peter and Müller (`ref:meyerpeter1948`, Wong and Parker 2006 `ref:wongparker2006`)
/// coarse bedload mass transport capacity (kg/s) across channel width `width_m` at bed shear
/// `tau_bed_pa` (Pa) and root-augmented critical shear increment `delta_tau_c_pa` (Pa).
#[must_use]
pub fn mpm_coarse_bedload_kg_s(
    tau_bed_pa: f64,
    width_m: f64,
    params: &TwoSpeedSedimentParams,
    delta_tau_c_pa: f64,
) -> f64 {
    let d50 = params.coarse_d50_m.max(1e-4);
    let drho_g_d = (RHO_SEDIMENT_KG_M3 - RHO_WATER_KG_M3) * G * d50;
    let tau_c0_pa = params.critical_shields_c0.max(0.0) * drho_g_d;
    let tau_c_eff_pa = tau_c0_pa + delta_tau_c_pa.max(0.0);
    if tau_bed_pa <= tau_c_eff_pa || width_m <= 0.0 {
        return 0.0;
    }
    let excess_shields = (tau_bed_pa - tau_c_eff_pa) / drho_g_d;
    let qb_star = params.mpm_alpha.max(0.0) * excess_shields.powf(1.5);
    let scale = ((RHO_SEDIMENT_KG_M3 - RHO_WATER_KG_M3) / RHO_WATER_KG_M3 * G * d50.powi(3)).sqrt();
    RHO_SEDIMENT_KG_M3 * width_m * qb_star * scale
}

/// Coupled 1D chain of [`TwoSpeedReachState`] cells discharging to an estuary/coastal mouth (`#277`).
#[derive(Debug, Clone, PartialEq)]
pub struct TwoSpeedSedimentChain {
    pub params: TwoSpeedSedimentParams,
    pub reaches: Vec<TwoSpeedReachState>,
    pub cumulative_fines_in_kg: f64,
    pub cumulative_coarse_in_kg: f64,
    pub coastal_exported_fines_kg: f64,
    pub coastal_exported_coarse_kg: f64,
}

impl TwoSpeedSedimentChain {
    /// Construct a new chain of reaches.
    #[must_use]
    pub fn new(params: TwoSpeedSedimentParams, reaches: Vec<TwoSpeedReachState>) -> Self {
        Self {
            params,
            reaches,
            cumulative_fines_in_kg: 0.0,
            cumulative_coarse_in_kg: 0.0,
            coastal_exported_fines_kg: 0.0,
            coastal_exported_coarse_kg: 0.0,
        }
    }

    /// Total fine sediment mass currently inside the river chain + exported to coast (kg).
    #[must_use]
    pub fn total_fines_mass_kg(&self) -> f64 {
        let in_chain: f64 = self
            .reaches
            .iter()
            .map(|r| r.susp_fines_kg + r.bed_fines_kg)
            .sum();
        in_chain + self.coastal_exported_fines_kg
    }

    /// Total coarse sediment mass currently inside the river chain + exported to coast (kg).
    #[must_use]
    pub fn total_coarse_mass_kg(&self) -> f64 {
        let in_chain: f64 = self.reaches.iter().map(|r| r.bed_coarse_kg).sum();
        in_chain + self.coastal_exported_coarse_kg
    }

    /// Update dam intact fraction (`1.0` intact -> `0.0` removed) on reach `idx`.
    pub fn set_dam_intact_fraction(&mut self, idx: usize, intact_fraction: f64) {
        if let Some(r) = self.reaches.get_mut(idx) {
            r.dam = Some(DamGate {
                intact_fraction: intact_fraction.clamp(0.0, 1.0),
            });
        }
    }

    /// Advance both fast washload fines and slow coarse bedload over `dt_s` seconds,
    /// returning per-reach `(suspended_fines_kg_m3, bed_light_fraction, coarse_out_kg_s)`.
    #[allow(clippy::too_many_lines)]
    pub fn step(
        &mut self,
        dt_s: f64,
        hydraulics: &[ReachHydraulics],
        bio_modifiers: &[SedimentBioModifiers],
        upstream_fines_in_kg_s: f64,
        upstream_coarse_in_kg_s: f64,
    ) -> Vec<(f64, f64, f64)> {
        let n = self.reaches.len();
        if !dt_s.is_finite() || dt_s <= 0.0 || n == 0 {
            return Vec::new();
        }
        let mut incoming_coarse_kg = upstream_coarse_in_kg_s.max(0.0) * dt_s;
        let upstream_fines_rate_kg_s = upstream_fines_in_kg_s.max(0.0);
        self.cumulative_fines_in_kg += upstream_fines_rate_kg_s * dt_s;
        self.cumulative_coarse_in_kg += incoming_coarse_kg;

        let solid_density_bulk =
            RHO_SEDIMENT_KG_M3 * (1.0 - self.params.bed_porosity.clamp(0.0, 0.85));
        let mut bed_mass_before = vec![0.0_f64; n];
        let mut area_beds = vec![1.0_f64; n];
        let mut vol_waters = vec![1.0_f64; n];
        let mut depths = vec![2.0_f64; n];
        let mut flush_rates = vec![0.0_f64; n];
        let mut dam_fines_passes = vec![1.0_f64; n];
        let mut exported_coarses = vec![0.0_f64; n];

        // Phase 1: Local bed erosion/deposition and cell-to-cell coarse bedload (CFL-limited).
        for i in 0..n {
            let hyd = hydraulics.get(i).copied().unwrap_or(ReachHydraulics {
                length_m: 1_000.0,
                width_m: 50.0,
                depth_m: 2.0,
                discharge_m3_s: 100.0,
                manning_n: 0.030,
            });
            let bio = bio_modifiers.get(i).copied().unwrap_or_default();
            let area_bed = (hyd.length_m.max(1.0) * hyd.width_m.max(0.1)).max(1.0);
            let vol_water = (area_bed * hyd.depth_m.max(0.05)).max(1.0);
            let tau_b = reach_bed_shear_pa(&hyd, &bio);
            area_beds[i] = area_bed;
            vol_waters[i] = vol_water;
            depths[i] = hyd.depth_m;

            let r = &mut self.reaches[i];
            bed_mass_before[i] = r.bed_fines_kg + r.bed_coarse_kg;
            r.bed_coarse_kg += incoming_coarse_kg;

            // Cohesive fine bed erosion / resuspension + deposition (Partheniades 1965)
            let tau_ce_eff =
                self.params.fines_tau_erode_pa + 0.25 * bio.delta_critical_shear_pa.max(0.0);
            let erode_flux = if tau_b > tau_ce_eff && tau_ce_eff > 0.0 {
                self.params.partheniades_m_kg_m2_s * (tau_b / tau_ce_eff - 1.0)
            } else {
                0.0
            } + bio.bioturbation_flux_kg_m2_s.max(0.0);
            let eroded_fines = (erode_flux * area_bed * dt_s).min(r.bed_fines_kg);
            r.bed_fines_kg -= eroded_fines;
            r.susp_fines_kg += eroded_fines;

            let c_mid = r.susp_fines_kg / vol_water;
            let calm_dep = if self.params.fines_tau_deposit_pa > 0.0
                && tau_b < self.params.fines_tau_deposit_pa
            {
                1.0 - tau_b / self.params.fines_tau_deposit_pa
            } else {
                0.0
            };
            let trap_boost = bio.silt_trap_efficiency.clamp(0.0, 0.95);
            let dep_rate_m_s =
                self.params.fines_settling_m_s.max(0.0) * (calm_dep + trap_boost).min(1.5);
            let deposited_fines =
                (c_mid * dep_rate_m_s * area_bed * dt_s).min(0.95 * r.susp_fines_kg);
            r.susp_fines_kg -= deposited_fines;
            r.bed_fines_kg += deposited_fines;

            let intact = r.dam.map_or(0.0, |d| d.intact_fraction.clamp(0.0, 1.0));
            flush_rates[i] = hyd.discharge_m3_s.max(0.0) / vol_water;
            dam_fines_passes[i] =
                1.0 - self.params.dam_fines_trap_fraction.clamp(0.0, 1.0) * intact;

            // Slow coarse bedload wave (Meyer-Peter-Muller, blocked 100% when dam intact_fraction == 1.0)
            let coarse_pass = (1.0 - intact).clamp(0.0, 1.0);
            let qb_kg_s = mpm_coarse_bedload_kg_s(
                tau_b,
                hyd.width_m,
                &self.params,
                bio.delta_critical_shear_pa,
            ) * coarse_pass;
            let exported_coarse = (qb_kg_s * dt_s).min(0.50 * r.bed_coarse_kg);
            r.bed_coarse_kg -= exported_coarse;
            exported_coarses[i] = exported_coarse;
            incoming_coarse_kg = exported_coarse;
        }
        self.coastal_exported_coarse_kg += incoming_coarse_kg;

        // Phase 2: Simultaneous coupled N-reach washload advection ODE
        //   dM_0/dt = q_up - k_0 M_0,   dM_i/dt = p_{i-1} k_{i-1} M_{i-1} - k_i M_i
        // Avoids sequential same-step cascade over-export ((1 - e^{-x})^2 vs exact 1 - (1 + x)e^{-x})
        // while conserving fine mass to machine precision via pairwise conservative RK4 flux transfers.
        let max_k_dt = flush_rates
            .iter()
            .fold(0.0_f64, |acc, &k| acc.max(k * dt_s));
        let n_sub = ((max_k_dt / 0.05).ceil() as usize).clamp(1, 4096);
        let h_sub = dt_s / (n_sub as f64);
        let mut m_susp: Vec<f64> = self.reaches.iter().map(|r| r.susp_fines_kg).collect();
        let mut dam_settled = vec![0.0_f64; n];
        let mut s1 = vec![0.0_f64; n];
        let mut s2 = vec![0.0_f64; n];
        let mut s3 = vec![0.0_f64; n];
        let mut k1 = vec![0.0_f64; n];
        let mut k2 = vec![0.0_f64; n];
        let mut k3 = vec![0.0_f64; n];
        let mut k4 = vec![0.0_f64; n];
        let mut coastal_fines_step = 0.0_f64;

        let eval_stage = |m_vec: &[f64], dm_dt: &mut [f64]| {
            let mut in_rate = upstream_fines_rate_kg_s;
            for i in 0..n {
                let out_rate = flush_rates[i] * m_vec[i].max(0.0);
                dm_dt[i] = in_rate - out_rate;
                in_rate = dam_fines_passes[i] * out_rate;
            }
        };

        for _ in 0..n_sub {
            eval_stage(&m_susp, &mut k1);
            for i in 0..n {
                s1[i] = (m_susp[i] + 0.5 * h_sub * k1[i]).max(0.0);
            }
            eval_stage(&s1, &mut k2);
            for i in 0..n {
                s2[i] = (m_susp[i] + 0.5 * h_sub * k2[i]).max(0.0);
            }
            eval_stage(&s2, &mut k3);
            for i in 0..n {
                s3[i] = (m_susp[i] + h_sub * k3[i]).max(0.0);
            }
            eval_stage(&s3, &mut k4);

            // Pairwise conservative flux integration over h_sub:
            let mut incoming_sub = upstream_fines_rate_kg_s * h_sub;
            for i in 0..n {
                let avail = (m_susp[i] + incoming_sub).max(0.0);
                let out_avg = (flush_rates[i] * h_sub / 6.0)
                    * (m_susp[i].max(0.0) + 2.0 * s1[i] + 2.0 * s2[i] + s3[i]);
                let out_mass = out_avg.clamp(0.0, avail);
                m_susp[i] = avail - out_mass;
                let pass_mass = dam_fines_passes[i] * out_mass;
                dam_settled[i] += out_mass - pass_mass;
                incoming_sub = pass_mass;
            }
            coastal_fines_step += incoming_sub;
        }
        self.coastal_exported_fines_kg += coastal_fines_step;

        // Phase 3: Commit suspended & dam-settled fines, Exner bed elevation, and diagnostics.
        let mut diagnostics = Vec::with_capacity(n);
        for i in 0..n {
            let r = &mut self.reaches[i];
            r.susp_fines_kg = m_susp[i];
            r.bed_fines_kg += dam_settled[i];
            let bed_mass_after = r.bed_fines_kg + r.bed_coarse_kg;
            r.bed_aggradation_m +=
                (bed_mass_after - bed_mass_before[i]) / (solid_density_bulk * area_beds[i]);
            let ssc_after = r.susp_fines_kg / vol_waters[i];
            let light_bed = bed_light_fraction(
                depths[i],
                ssc_after,
                0.0,
                DEFAULT_KD_WATER_PER_M,
                DEFAULT_KD_SSC_M2_PER_KG,
            );
            diagnostics.push((ssc_after, light_bed, exported_coarses[i] / dt_s));
        }
        diagnostics
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dam_removal_produces_two_speed_fines_vs_coarse_wave_with_exact_mass_conservation() {
        let params = TwoSpeedSedimentParams::default();
        // Reach 0 holds a 20-million-kg reservoir deposit behind an intact dam; reaches 1..4 span 16 km to the coast.
        let reaches = vec![
            TwoSpeedReachState::new(0.0, 8.0e6, 12.0e6, Some(1.0)),
            TwoSpeedReachState::new(0.0, 0.0, 5.0e4, None),
            TwoSpeedReachState::new(0.0, 0.0, 5.0e4, None),
            TwoSpeedReachState::new(0.0, 0.0, 5.0e4, None),
            TwoSpeedReachState::new(0.0, 0.0, 5.0e4, None),
        ];
        let mut chain = TwoSpeedSedimentChain::new(params, reaches);
        let f0 = chain.total_fines_mass_kg();
        let c0 = chain.total_coarse_mass_kg();

        let mut hyd = vec![
            ReachHydraulics {
                length_m: 4_000.0,
                width_m: 75.0,
                depth_m: 1.9,
                discharge_m3_s: 260.0,
                manning_n: 0.033,
            };
            5
        ];
        // Steeper/narrower notched reservoir canyon in Reach 0 feeds wider alluvial valley Reaches 1..4 (Exner -dq_b/dx > 0)
        hyd[0] = ReachHydraulics {
            length_m: 4_000.0,
            width_m: 42.0,
            depth_m: 2.4,
            discharge_m3_s: 260.0,
            manning_n: 0.038,
        };
        let bio = vec![SedimentBioModifiers::default(); 5];

        // While dam is 100% intact, Reach 0 exports ZERO coarse bedload!
        for _ in 0..6 {
            let diag = chain.step(3_600.0, &hyd, &bio, 0.0, 50.0);
            assert!(diag[0].2.abs() < 1e-15);
        }

        // Remove dam (`intact_fraction = 0.0`): within 24 hours, suspended washload fines surge
        // straight down the 20 km valley to the coastal mouth (shading bed light!), whereas coarse
        // gravel marches cell-to-cell and aggrades Reach 1 below the former dam first!
        chain.set_dam_intact_fraction(0, 0.0);
        let clear_light = bed_light_fraction(
            2.2,
            0.0,
            0.0,
            DEFAULT_KD_WATER_PER_M,
            DEFAULT_KD_SSC_M2_PER_KG,
        );
        let mut min_mouth_light = clear_light;
        for _ in 0..96 {
            let diag = chain.step(900.0, &hyd, &bio, 0.0, 0.0);
            min_mouth_light = min_mouth_light.min(diag[4].1);
        }
        assert!(chain.coastal_exported_fines_kg > 4.0e6);
        assert!(min_mouth_light < 0.5 * clear_light); // turbid fine plume cuts coastal/mouth bed light sharply
                                                      // Coarse gravel wave has aggraded Reach 1 (`bed_aggradation_m > 0`) while very little has reached the coast yet
        assert!(chain.reaches[1].bed_aggradation_m > 0.0);
        assert!(
            chain.coastal_exported_fines_kg / f0 > 10.0 * (chain.coastal_exported_coarse_kg / c0),
            "washload fines must reach the coast much faster than the coarse bedload wave"
        );

        // Root-mat cohesion (`delta_critical_shear_pa = 120 Pa`, BankLocker) locks gravel terraces in place
        let locked_qb = mpm_coarse_bedload_kg_s(40.0, 60.0, &params, 120.0);
        let bare_qb = mpm_coarse_bedload_kg_s(40.0, 60.0, &params, 0.0);
        assert!(bare_qb > 10.0 && locked_qb.abs() < 1e-15);

        // Exact per-fraction mass conservation
        let f_expect = f0 + chain.cumulative_fines_in_kg;
        let c_expect = c0 + chain.cumulative_coarse_in_kg;
        assert!((chain.total_fines_mass_kg() - f_expect).abs() / f_expect < 1e-12);
        assert!((chain.total_coarse_mass_kg() - c_expect).abs() / c_expect < 1e-12);
    }

    #[test]
    fn two_tank_impulse_matches_exact_analytical_cascade() {
        // Two identical pure-advection tanks (zero settling/erosion) with V = 1000 m^3, Q = 1000 m^3/s, dt = 1 s (x = k * dt = 1.0):
        // Exact analytical ODE dM_0/dt = -k M_0, dM_1/dt = k M_0 - k M_1 gives:
        //   M_0(1) = e^{-1},  M_1(1) = 1 * e^{-1},  Export(1) = 1 - 2 e^{-1} = 0.2642411176571153.
        let params = TwoSpeedSedimentParams {
            fines_settling_m_s: 0.0,
            partheniades_m_kg_m2_s: 0.0,
            ..Default::default()
        };
        let reaches = vec![
            TwoSpeedReachState::new(1.0, 0.0, 0.0, None),
            TwoSpeedReachState::new(0.0, 0.0, 0.0, None),
        ];
        let mut chain = TwoSpeedSedimentChain::new(params, reaches);
        let hyd = vec![
            ReachHydraulics {
                length_m: 100.0,
                width_m: 5.0,
                depth_m: 2.0,
                discharge_m3_s: 1_000.0,
                manning_n: 0.0,
            };
            2
        ];
        let bio = vec![SedimentBioModifiers::default(); 2];
        chain.step(1.0, &hyd, &bio, 0.0, 0.0);

        let e_inv = (-1.0_f64).exp();
        let exact_export = 1.0 - 2.0 * e_inv;
        assert!(
            (chain.reaches[0].susp_fines_kg - e_inv).abs() < 1e-7,
            "reach 0 expected {}, got {}",
            e_inv,
            chain.reaches[0].susp_fines_kg
        );
        assert!(
            (chain.reaches[1].susp_fines_kg - e_inv).abs() < 1e-7,
            "reach 1 expected {}, got {}",
            e_inv,
            chain.reaches[1].susp_fines_kg
        );
        assert!(
            (chain.coastal_exported_fines_kg - exact_export).abs() < 1e-7,
            "coastal export expected {}, got {}",
            exact_export,
            chain.coastal_exported_fines_kg
        );
        assert!((chain.total_fines_mass_kg() - 1.0).abs() < 1e-14);
    }
}
