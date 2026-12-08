//! Python bindings for floating-roof ice hydraulics and 4-state seasonal cycle (`#273`).

use std::collections::BTreeMap;

use fdmr_math::ice::{
    composite_ice_manning, effective_liquid_depth_m, exclude_dissolved_concentration,
    parcel_kinematics_under_ice, sabaneev_manning, solute_exclusion_factor,
    stamukhi_surface_barrier_exchange, step_encapsulated_inventory, step_under_ice_plume_column,
    submerged_draft_m, under_ice_vertical_diffusivity, upside_down_ekman_transport,
    wide_channel_normal_stage, FrazilEncapsulationParams, IceParams, IceParcelPhase,
    IceSeasonState, SeasonalIceTracker, UnderIcePlumeColumn, DEFAULT_CD_ICE_CEILING,
};
use pyo3::exceptions::PyValueError;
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

fn parse_ice_state(s: &str) -> PyResult<IceSeasonState> {
    match s {
        "open_summer" => Ok(IceSeasonState::OpenSummer),
        "fall_freeze_up" => Ok(IceSeasonState::FallFreezeUp),
        "winter_locked" => Ok(IceSeasonState::WinterLocked),
        "spring_breakup" => Ok(IceSeasonState::SpringBreakup),
        _ => Err(PyValueError::new_err(format!(
            "unknown ice season state {s:?}; expected open_summer, fall_freeze_up, winter_locked or spring_breakup"
        ))),
    }
}

#[pyfunction]
pub(super) fn ice_solute_exclusion(
    open_conc: f64,
    total_depth_m: f64,
    ice_cover: f64,
    ice_thickness_m: f64,
) -> BTreeMap<String, f64> {
    let factor = solute_exclusion_factor(total_depth_m, ice_cover, ice_thickness_m);
    let (c_liq, col_mass) =
        exclude_dissolved_concentration(open_conc, total_depth_m, ice_cover, ice_thickness_m);
    [
        ("exclusion_factor".to_owned(), factor),
        ("liquid_conc".to_owned(), c_liq),
        ("column_mass_per_m2".to_owned(), col_mass),
    ]
    .into_iter()
    .collect()
}

#[pyfunction]
#[allow(clippy::too_many_arguments)]
#[pyo3(signature = (
    free_mass_kg,
    encapsulated_mass_kg,
    floats,
    particulate_fraction,
    season_state,
    ice_cover,
    water_temp_c,
    dt_s,
    frazil_scavenge_rate_per_s = 1.0 / 14_400.0,
    landfast_cover_threshold = 0.95,
    breakup_release_per_day = 0.07,
))]
pub(super) fn ice_step_encapsulated_inventory(
    free_mass_kg: f64,
    encapsulated_mass_kg: f64,
    floats: bool,
    particulate_fraction: f64,
    season_state: &str,
    ice_cover: f64,
    water_temp_c: f64,
    dt_s: f64,
    frazil_scavenge_rate_per_s: f64,
    landfast_cover_threshold: f64,
    breakup_release_per_day: f64,
) -> PyResult<(f64, f64)> {
    let st = parse_ice_state(season_state)?;
    let p = FrazilEncapsulationParams {
        frazil_scavenge_rate_per_s,
        landfast_cover_threshold,
        breakup_release_per_day,
    };
    Ok(step_encapsulated_inventory(
        free_mass_kg,
        encapsulated_mass_kg,
        floats,
        particulate_fraction,
        st,
        ice_cover,
        water_temp_c,
        dt_s,
        &p,
    ))
}

#[pyfunction]
#[pyo3(signature = (encapsulated, season_state, ice_cover, water_velocity_m_s, floe_drift_m_s, dt_s, landfast_threshold = 0.95))]
pub(super) fn ice_parcel_kinematics(
    encapsulated: bool,
    season_state: &str,
    ice_cover: f64,
    water_velocity_m_s: f64,
    floe_drift_m_s: f64,
    dt_s: f64,
    landfast_threshold: f64,
) -> PyResult<(f64, f64)> {
    let st = parse_ice_state(season_state)?;
    let phase = if encapsulated {
        IceParcelPhase::Encapsulated
    } else {
        IceParcelPhase::FreeWater
    };
    Ok(parcel_kinematics_under_ice(
        phase,
        st,
        ice_cover,
        water_velocity_m_s,
        floe_drift_m_s,
        dt_s,
        landfast_threshold,
    ))
}

#[pyfunction]
#[pyo3(signature = (ice_cover, wind_speed_m_s, kz_background_m2_s = 1e-6, kz_wind_coeff = 2e-5, paddle_peak_boost = 2.4))]
pub(super) fn ice_plume_vertical_diffusivity(
    ice_cover: f64,
    wind_speed_m_s: f64,
    kz_background_m2_s: f64,
    kz_wind_coeff: f64,
    paddle_peak_boost: f64,
) -> f64 {
    under_ice_vertical_diffusivity(
        ice_cover,
        wind_speed_m_s,
        kz_background_m2_s,
        kz_wind_coeff,
        paddle_peak_boost,
    )
}

#[pyfunction]
#[pyo3(signature = (u_plume_m_s, v_plume_m_s, coriolis_f_per_s, cd_ice = DEFAULT_CD_ICE_CEILING))]
pub(super) fn ice_upside_down_ekman(
    u_plume_m_s: f64,
    v_plume_m_s: f64,
    coriolis_f_per_s: f64,
    cd_ice: f64,
) -> (f64, f64) {
    upside_down_ekman_transport(u_plume_m_s, v_plume_m_s, cd_ice, coriolis_f_per_s)
}

#[pyfunction]
#[pyo3(signature = (h_plume_inshore_m, h_keel_m, width_m, rho_plume_kg_m3 = 1001.0, rho_ambient_kg_m3 = 1025.0, cd_orifice = 0.62))]
pub(super) fn ice_stamukhi_barrier_exchange(
    h_plume_inshore_m: f64,
    h_keel_m: f64,
    width_m: f64,
    rho_plume_kg_m3: f64,
    rho_ambient_kg_m3: f64,
    cd_orifice: f64,
) -> (f64, f64) {
    stamukhi_surface_barrier_exchange(
        h_plume_inshore_m,
        h_keel_m,
        width_m,
        rho_plume_kg_m3,
        rho_ambient_kg_m3,
        cd_orifice,
    )
}

#[pyfunction]
#[allow(clippy::too_many_arguments)]
#[pyo3(signature = (
    area_m2,
    h_upper_m,
    h_lower_m,
    u_upper_m_s,
    s_upper_psu,
    s_lower_psu,
    dt_s,
    ice_cover,
    wind_speed_m_s,
    q_river_in_m3_s,
    s_river_psu = 0.0,
    h_keel_m = 15.0,
    barrier_width_m = 1000.0,
    cd_ice = DEFAULT_CD_ICE_CEILING,
    cd_interface = 0.001,
    kz_background_m2_s = 1e-6,
    kz_wind_coeff = 2e-5,
    paddle_peak_boost = 2.4,
))]
pub(super) fn ice_step_plume_column(
    area_m2: f64,
    h_upper_m: f64,
    h_lower_m: f64,
    u_upper_m_s: f64,
    s_upper_psu: f64,
    s_lower_psu: f64,
    dt_s: f64,
    ice_cover: f64,
    wind_speed_m_s: f64,
    q_river_in_m3_s: f64,
    s_river_psu: f64,
    h_keel_m: f64,
    barrier_width_m: f64,
    cd_ice: f64,
    cd_interface: f64,
    kz_background_m2_s: f64,
    kz_wind_coeff: f64,
    paddle_peak_boost: f64,
) -> BTreeMap<String, f64> {
    let col = UnderIcePlumeColumn {
        area_m2,
        h_upper_m,
        h_lower_m,
        u_upper_m_s,
        s_upper_psu,
        s_lower_psu,
    };
    let (nxt, q_out, kz) = step_under_ice_plume_column(
        col,
        dt_s,
        ice_cover,
        wind_speed_m_s,
        q_river_in_m3_s,
        s_river_psu,
        h_keel_m,
        barrier_width_m,
        cd_ice,
        cd_interface,
        kz_background_m2_s,
        kz_wind_coeff,
        paddle_peak_boost,
    );
    [
        ("h_upper_m".to_owned(), nxt.h_upper_m),
        ("h_lower_m".to_owned(), nxt.h_lower_m),
        ("u_upper_m_s".to_owned(), nxt.u_upper_m_s),
        ("s_upper_psu".to_owned(), nxt.s_upper_psu),
        ("s_lower_psu".to_owned(), nxt.s_lower_psu),
        ("stamukhi_underflow_m3_s".to_owned(), q_out),
        ("kz_m2_s".to_owned(), kz),
    ]
    .into_iter()
    .collect()
}

pub(super) fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(ice_sabaneev_manning, m)?)?;
    m.add_function(wrap_pyfunction!(ice_composite_manning, m)?)?;
    m.add_function(wrap_pyfunction!(ice_wide_normal_stage, m)?)?;
    m.add_function(wrap_pyfunction!(ice_solute_exclusion, m)?)?;
    m.add_function(wrap_pyfunction!(ice_step_encapsulated_inventory, m)?)?;
    m.add_function(wrap_pyfunction!(ice_parcel_kinematics, m)?)?;
    m.add_function(wrap_pyfunction!(ice_plume_vertical_diffusivity, m)?)?;
    m.add_function(wrap_pyfunction!(ice_upside_down_ekman, m)?)?;
    m.add_function(wrap_pyfunction!(ice_stamukhi_barrier_exchange, m)?)?;
    m.add_function(wrap_pyfunction!(ice_step_plume_column, m)?)?;
    m.add_class::<PySeasonalIceTracker>()?;
    Ok(())
}
