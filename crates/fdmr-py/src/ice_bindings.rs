//! Python bindings for floating-roof ice hydraulics and 4-state seasonal cycle (`#273`).

use std::collections::BTreeMap;

use fdmr_math::ice::{
    composite_ice_manning, effective_liquid_depth_m, sabaneev_manning, submerged_draft_m,
    wide_channel_normal_stage, IceParams, SeasonalIceTracker,
};
use pyo3::prelude::*;

#[pyfunction]
pub(super) fn ice_sabaneev_manning(n_bed: f64, n_ice: f64) -> f64 {
    sabaneev_manning(n_bed, n_ice)
}

#[pyfunction]
pub(super) fn ice_composite_manning(
    perim_bed_m: f64,
    width_top_m: f64,
    ice_cover: f64,
    n_bed: f64,
    n_ice: f64,
) -> f64 {
    composite_ice_manning(perim_bed_m, width_top_m, ice_cover, n_bed, n_ice)
}

#[pyfunction]
#[pyo3(signature = (discharge_m3s, width_m, slope, n_bed, ice_cover, ice_thickness_m, n_ice))]
pub(super) fn ice_wide_normal_stage(
    discharge_m3s: f64,
    width_m: f64,
    slope: f64,
    n_bed: f64,
    ice_cover: f64,
    ice_thickness_m: f64,
    n_ice: f64,
) -> BTreeMap<String, f64> {
    let (h_liq, h_tot) = wide_channel_normal_stage(
        discharge_m3s,
        width_m,
        slope,
        n_bed,
        ice_cover,
        ice_thickness_m,
        n_ice,
    );
    [
        ("liquid_depth_m".to_owned(), h_liq),
        ("total_stage_m".to_owned(), h_tot),
        (
            "submerged_draft_m".to_owned(),
            submerged_draft_m(ice_cover, ice_thickness_m),
        ),
        (
            "effective_from_stage_m".to_owned(),
            effective_liquid_depth_m(h_tot, ice_cover, ice_thickness_m),
        ),
    ]
    .into_iter()
    .collect()
}

/// Stateful 4-state seasonal river/estuary ice tracker (`#273`).
#[pyclass(name = "SeasonalIceTracker")]
pub(super) struct PySeasonalIceTracker {
    inner: SeasonalIceTracker,
}

#[pymethods]
impl PySeasonalIceTracker {
    #[new]
    #[allow(clippy::too_many_arguments)]
    #[pyo3(signature = (
        freeze_water_temp_c = 0.2,
        lock_afdd_c_days = 25.0,
        stefan_alpha_m_per_sqrt_cdd = 0.022,
        max_thickness_m = 1.50,
        n_frazil_slush = 0.055,
        n_winter_smooth = 0.014,
        n_breakup_jam = 0.068,
        polish_tau_days = 20.0,
        thermal_breakup_atdd_c_days = 35.0,
        mechanical_breakup_q_ratio = 2.2,
        breakup_melt_m_per_cdd = 0.018,
        breakup_jam_constriction = 0.35,
        breakup_scour_multiplier = 2.8,
    ))]
    fn new(
        freeze_water_temp_c: f64,
        lock_afdd_c_days: f64,
        stefan_alpha_m_per_sqrt_cdd: f64,
        max_thickness_m: f64,
        n_frazil_slush: f64,
        n_winter_smooth: f64,
        n_breakup_jam: f64,
        polish_tau_days: f64,
        thermal_breakup_atdd_c_days: f64,
        mechanical_breakup_q_ratio: f64,
        breakup_melt_m_per_cdd: f64,
        breakup_jam_constriction: f64,
        breakup_scour_multiplier: f64,
    ) -> Self {
        Self {
            inner: SeasonalIceTracker::new(IceParams {
                freeze_water_temp_c,
                lock_afdd_c_days,
                stefan_alpha_m_per_sqrt_cdd,
                max_thickness_m,
                n_frazil_slush,
                n_winter_smooth,
                n_breakup_jam,
                polish_tau_days,
                thermal_breakup_atdd_c_days,
                mechanical_breakup_q_ratio,
                breakup_melt_m_per_cdd,
                breakup_jam_constriction,
                breakup_scour_multiplier,
            }),
        }
    }

    #[getter]
    fn state(&self) -> &'static str {
        self.inner.state.as_str()
    }

    fn modifiers(&self) -> (String, BTreeMap<String, f64>) {
        let m = self.inner.modifiers();
        (
            m.state.as_str().to_owned(),
            [
                ("ice_cover".to_owned(), m.ice_cover),
                ("ice_thickness_m".to_owned(), m.ice_thickness_m),
                ("n_ice".to_owned(), m.n_ice),
                ("surface_wind_factor".to_owned(), m.surface_wind_factor),
                ("reaeration_factor".to_owned(), m.reaeration_factor),
                ("port_constriction".to_owned(), m.port_constriction),
                ("bed_scour_multiplier".to_owned(), m.bed_scour_multiplier),
            ]
            .into_iter()
            .collect(),
        )
    }

    fn step(
        &mut self,
        dt_s: f64,
        air_temp_c: f64,
        water_temp_c: f64,
        discharge_m3s: f64,
    ) -> (String, BTreeMap<String, f64>) {
        let _ = self
            .inner
            .step(dt_s, air_temp_c, water_temp_c, discharge_m3s);
        self.modifiers()
    }
}

pub(super) fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(ice_sabaneev_manning, m)?)?;
    m.add_function(wrap_pyfunction!(ice_composite_manning, m)?)?;
    m.add_function(wrap_pyfunction!(ice_wide_normal_stage, m)?)?;
    m.add_class::<PySeasonalIceTracker>()?;
    Ok(())
}
