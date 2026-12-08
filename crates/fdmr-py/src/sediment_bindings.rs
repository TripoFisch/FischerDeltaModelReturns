//! Python bindings for two-speed dam-removal sediment transport (`#277`).

use std::collections::BTreeMap;

use fdmr_math::sediment::{
    mpm_coarse_bedload_kg_s, reach_bed_shear_pa, ReachHydraulics, SedimentBioModifiers,
    TwoSpeedReachState, TwoSpeedSedimentChain, TwoSpeedSedimentParams, DEFAULT_CRITICAL_SHIELDS,
    WONG_PARKER_MPM_COEFF,
};
use pyo3::prelude::*;
use pyo3::types::PyDict;

fn dict_f64(d: &Bound<'_, PyDict>, key: &str, default: f64) -> PyResult<f64> {
    match d.get_item(key)? {
        Some(v) if !v.is_none() => v.extract::<f64>(),
        _ => Ok(default),
    }
}

#[pyfunction]
#[pyo3(signature = (tau_bed_pa, width_m, coarse_d50_m = 0.032, delta_tau_c_pa = 0.0, critical_shields_c0 = DEFAULT_CRITICAL_SHIELDS, mpm_alpha = WONG_PARKER_MPM_COEFF))]
pub(super) fn sediment_mpm_coarse_bedload_kg_s(
    tau_bed_pa: f64,
    width_m: f64,
    coarse_d50_m: f64,
    delta_tau_c_pa: f64,
    critical_shields_c0: f64,
    mpm_alpha: f64,
) -> f64 {
    let p = TwoSpeedSedimentParams {
        coarse_d50_m,
        critical_shields_c0,
        mpm_alpha,
        ..TwoSpeedSedimentParams::default()
    };
    mpm_coarse_bedload_kg_s(tau_bed_pa, width_m, &p, delta_tau_c_pa)
}

#[pyclass(name = "TwoSpeedSedimentChain")]
pub(super) struct PyTwoSpeedSedimentChain {
    inner: TwoSpeedSedimentChain,
}

#[pymethods]
impl PyTwoSpeedSedimentChain {
    #[new]
    #[allow(clippy::too_many_arguments)]
    #[pyo3(signature = (
        reaches,
        coarse_d50_m = 0.032,
        critical_shields_c0 = DEFAULT_CRITICAL_SHIELDS,
        mpm_alpha = WONG_PARKER_MPM_COEFF,
        fines_settling_m_s = 2.0e-4,
        fines_tau_deposit_pa = 0.25,
        fines_tau_erode_pa = 0.50,
        partheniades_m_kg_m2_s = 3.0e-4,
        bed_porosity = 0.35,
        dam_fines_trap_fraction = 0.20,
    ))]
    fn new(
        reaches: Vec<(f64, f64, f64, Option<f64>)>,
        coarse_d50_m: f64,
        critical_shields_c0: f64,
        mpm_alpha: f64,
        fines_settling_m_s: f64,
        fines_tau_deposit_pa: f64,
        fines_tau_erode_pa: f64,
        partheniades_m_kg_m2_s: f64,
        bed_porosity: f64,
        dam_fines_trap_fraction: f64,
    ) -> Self {
        let params = TwoSpeedSedimentParams {
            coarse_d50_m,
            critical_shields_c0,
            mpm_alpha,
            fines_settling_m_s,
            fines_tau_deposit_pa,
            fines_tau_erode_pa,
            partheniades_m_kg_m2_s,
            bed_porosity,
            dam_fines_trap_fraction,
        };
        let states = reaches
            .into_iter()
            .map(|(sf, bf, bc, dam)| TwoSpeedReachState::new(sf, bf, bc, dam))
            .collect();
        Self {
            inner: TwoSpeedSedimentChain::new(params, states),
        }
    }

    fn set_dam_intact_fraction(&mut self, idx: usize, intact_fraction: f64) {
        self.inner.set_dam_intact_fraction(idx, intact_fraction);
    }

    #[pyo3(signature = (dt_s, hydraulics, bio_modifiers = None, upstream_fines_in_kg_s = 0.0, upstream_coarse_in_kg_s = 0.0))]
    fn step(
        &mut self,
        dt_s: f64,
        hydraulics: Vec<(f64, f64, f64, f64, f64)>,
        bio_modifiers: Option<Vec<Bound<'_, PyDict>>>,
        upstream_fines_in_kg_s: f64,
        upstream_coarse_in_kg_s: f64,
    ) -> PyResult<Vec<BTreeMap<String, f64>>> {
        let hyd: Vec<ReachHydraulics> = hydraulics
            .into_iter()
            .map(
                |(length_m, width_m, depth_m, discharge_m3_s, manning_n)| ReachHydraulics {
                    length_m,
                    width_m,
                    depth_m,
                    discharge_m3_s,
                    manning_n,
                },
            )
            .collect();
        let mut bio = Vec::with_capacity(hyd.len());
        if let Some(dicts) = bio_modifiers {
            for d in dicts {
                bio.push(SedimentBioModifiers {
                    delta_manning_n: dict_f64(&d, "delta_manning_n", 0.0)?,
                    blockage_fraction: dict_f64(
                        &d,
                        "delta_area_fraction",
                        dict_f64(&d, "blockage_fraction", 0.0)?,
                    )?,
                    delta_critical_shear_pa: dict_f64(&d, "delta_critical_shear_pa", 0.0)?,
                    bioturbation_flux_kg_m2_s: dict_f64(
                        &d,
                        "sediment_kick_kg_m2_s",
                        dict_f64(&d, "bioturbation_flux_kg_m2_s", 0.0)?,
                    )?,
                    silt_trap_efficiency: dict_f64(&d, "silt_trap_efficiency", 0.0)?,
                });
            }
        }
        let diag = self.inner.step(
            dt_s,
            &hyd,
            &bio,
            upstream_fines_in_kg_s,
            upstream_coarse_in_kg_s,
        );
        Ok(diag
            .into_iter()
            .enumerate()
            .map(|(i, (ssc, light, qb))| {
                let r = &self.inner.reaches[i];
                let tau = hyd.get(i).map_or(0.0, |h| {
                    reach_bed_shear_pa(h, bio.get(i).unwrap_or(&SedimentBioModifiers::default()))
                });
                [
                    ("ssc_fines_kg_m3".to_owned(), ssc),
                    ("bed_light_fraction".to_owned(), light),
                    ("coarse_out_kg_s".to_owned(), qb),
                    ("bed_fines_kg".to_owned(), r.bed_fines_kg),
                    ("bed_coarse_kg".to_owned(), r.bed_coarse_kg),
                    ("bed_aggradation_m".to_owned(), r.bed_aggradation_m),
                    ("bed_shear_pa".to_owned(), tau),
                ]
                .into_iter()
                .collect()
            })
            .collect())
    }

    fn totals(&self) -> BTreeMap<String, f64> {
        [
            (
                "total_fines_mass_kg".to_owned(),
                self.inner.total_fines_mass_kg(),
            ),
            (
                "total_coarse_mass_kg".to_owned(),
                self.inner.total_coarse_mass_kg(),
            ),
            (
                "cumulative_fines_in_kg".to_owned(),
                self.inner.cumulative_fines_in_kg,
            ),
            (
                "cumulative_coarse_in_kg".to_owned(),
                self.inner.cumulative_coarse_in_kg,
            ),
            (
                "coastal_exported_fines_kg".to_owned(),
                self.inner.coastal_exported_fines_kg,
            ),
            (
                "coastal_exported_coarse_kg".to_owned(),
                self.inner.coastal_exported_coarse_kg,
            ),
        ]
        .into_iter()
        .collect()
    }
}

pub(super) fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(sediment_mpm_coarse_bedload_kg_s, m)?)?;
    m.add_class::<PyTwoSpeedSedimentChain>()?;
    Ok(())
}
