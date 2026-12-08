//! Thin `PyO3` wrappers for `fdmr_math::biology` (#19, #28, #276).

use fdmr_math::biology::{
    band_scores, bed_light_fraction, bloom_class, lunar_phase_from_utc, spring_neap_index,
    step_dissolved_oxygen_column, ArchetypeKind, ArchetypeSlot, ClearingMethod, ManagementPolicy,
    NicheEnvelope, PhysicalModifiers, SideCar, SuitabilityBand, WaterEnvironment,
    DEFAULT_KD_SSC_M2_PER_KG, DEFAULT_KD_WATER_PER_M,
};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyDict;

fn parse_kind(kind: &str) -> PyResult<ArchetypeKind> {
    match kind {
        "submerged_mat" => Ok(ArchetypeKind::SubmergedMat),
        "floating_mat" => Ok(ArchetypeKind::FloatingMat),
        "bank_locker" => Ok(ArchetypeKind::BankLocker),
        "porous_dam" => Ok(ArchetypeKind::PorousDam),
        "mobile_disturber" => Ok(ArchetypeKind::MobileDisturber),
        _ => Err(PyValueError::new_err(format!(
            "unknown biology archetype {kind:?}; expected submerged_mat, floating_mat, bank_locker, porous_dam or mobile_disturber"
        ))),
    }
}

fn parse_clearing(method: &str) -> PyResult<ClearingMethod> {
    match method {
        "mechanical" => Ok(ClearingMethod::Mechanical),
        "chemical" => Ok(ClearingMethod::Chemical),
        _ => Err(PyValueError::new_err(format!(
            "unknown clearing method {method:?}; expected mechanical or chemical"
        ))),
    }
}

fn opt_f64(d: &Bound<'_, PyDict>, key: &str, default: f64) -> PyResult<f64> {
    match d.get_item(key)? {
        Some(v) if !v.is_none() => v.extract::<f64>(),
        _ => Ok(default),
    }
}

fn parse_envelope(d: &Bound<'_, PyDict>) -> PyResult<NicheEnvelope> {
    let kind_str: String = d
        .get_item("archetype")?
        .ok_or_else(|| PyValueError::new_err("slot missing `archetype`"))?
        .extract()?;
    let kind = parse_kind(&kind_str)?;
    let mut e = NicheEnvelope::default_for(kind);

    if let Some(tr) = d.get_item("temp_range")? {
        if !tr.is_none() {
            let (lo, hi): (f64, f64) = tr.extract()?;
            e.temp_min_c = lo;
            e.temp_max_c = hi;
        }
    }
    e.temp_min_c = opt_f64(d, "temp_min_c", e.temp_min_c)?;
    e.temp_max_c = opt_f64(d, "temp_max_c", e.temp_max_c)?;
    e.salinity_cap_psu = opt_f64(d, "salinity_cap", e.salinity_cap_psu)?;
    e.salinity_cap_psu = opt_f64(d, "salinity_cap_psu", e.salinity_cap_psu)?;
    e.light_min_fraction = opt_f64(d, "light_min", e.light_min_fraction)?;
    e.light_min_fraction = opt_f64(d, "light_min_fraction", e.light_min_fraction)?;
    e.max_velocity_m_s = opt_f64(d, "max_velocity", e.max_velocity_m_s)?;
    e.max_velocity_m_s = opt_f64(d, "max_velocity_m_s", e.max_velocity_m_s)?;
    e.max_depth_m = opt_f64(d, "max_depth_m", e.max_depth_m)?;
    e.frost_kill_air_temp_c = opt_f64(d, "frost_kill_air_temp_c", e.frost_kill_air_temp_c)?;
    if let Some(ah) = d.get_item("active_hours")? {
        if !ah.is_none() {
            e.active_hours = ah.extract::<(f64, f64)>()?;
        }
    }
    e.growth_rate = opt_f64(d, "growth_rate", e.growth_rate)?;
    e.senescence_rate_per_day = opt_f64(d, "senescence_rate_per_day", e.senescence_rate_per_day)?;
    e.scour_rate_per_day = opt_f64(d, "scour_rate_per_day", e.scour_rate_per_day)?;
    e.salinity_mortality_per_day = opt_f64(
        d,
        "salinity_mortality_per_day",
        e.salinity_mortality_per_day,
    )?;
    e.max_delta_manning_n = opt_f64(d, "max_delta_manning_n", e.max_delta_manning_n)?;
    e.max_blockage_fraction = opt_f64(d, "max_blockage_fraction", e.max_blockage_fraction)?;
    e.max_delta_tau_c_pa = opt_f64(d, "max_delta_tau_c_pa", e.max_delta_tau_c_pa)?;
    e.max_sediment_kick_kg_m2_s =
        opt_f64(d, "max_sediment_kick_kg_m2_s", e.max_sediment_kick_kg_m2_s)?;
    e.max_silt_trap_efficiency =
        opt_f64(d, "max_silt_trap_efficiency", e.max_silt_trap_efficiency)?;
    e.max_surface_shade_fraction = opt_f64(
        d,
        "max_surface_shade_fraction",
        e.max_surface_shade_fraction,
    )?;
    e.full_biomass_bod_g_m2 = opt_f64(d, "full_biomass_bod_g_m2", e.full_biomass_bod_g_m2)?;
    e.litter_sod_g_o2_m2_day = opt_f64(d, "litter_sod_g_o2_m2_day", e.litter_sod_g_o2_m2_day)?;
    e.stst_swim_speed_m_s = opt_f64(d, "stst_swim_speed_m_s", e.stst_swim_speed_m_s)?;
    if let Some(sm) = d.get_item("stst_months")? {
        if !sm.is_none() {
            e.stst_months = Some(sm.extract::<(u8, u8)>()?);
        }
    }
    e.stst_spring_tide_min = opt_f64(d, "stst_spring_tide_min", e.stst_spring_tide_min)?;
    Ok(e)
}

fn parse_env(d: &Bound<'_, PyDict>) -> PyResult<WaterEnvironment> {
    let def = WaterEnvironment::default();
    let hour_of_day = match d.get_item("hour_of_day")? {
        Some(v) if !v.is_none() => Some(v.extract::<f64>()?),
        _ => None,
    };
    let day_of_year = match d.get_item("day_of_year")? {
        Some(v) if !v.is_none() => v.extract::<u16>()?,
        _ => def.day_of_year,
    };
    Ok(WaterEnvironment {
        water_temp_c: opt_f64(d, "water_temp_c", def.water_temp_c)?,
        salinity_psu: opt_f64(d, "salinity_psu", def.salinity_psu)?,
        velocity_m_s: opt_f64(d, "velocity_m_s", def.velocity_m_s)?,
        depth_m: opt_f64(d, "depth_m", def.depth_m)?,
        ssc_kg_m3: opt_f64(d, "ssc_kg_m3", def.ssc_kg_m3)?,
        air_temp_min_c: opt_f64(d, "air_temp_min_c", def.air_temp_min_c)?,
        air_temp_max_c: opt_f64(d, "air_temp_max_c", def.air_temp_max_c)?,
        hour_of_day,
        day_of_year,
        nutrient_multiplier: opt_f64(d, "nutrient_multiplier", def.nutrient_multiplier)?,
        month: match d.get_item("month")? {
            Some(v) if !v.is_none() => Some(v.extract::<u8>()?),
            _ => None,
        },
        southern_hemisphere: match d.get_item("southern_hemisphere")? {
            Some(v) if !v.is_none() => v.extract::<bool>()?,
            _ => false,
        },
        lunar_phase: match d.get_item("lunar_phase")? {
            Some(v) if !v.is_none() => Some(v.extract::<f64>()?),
            _ => None,
        },
        utc_timestamp_s: match d.get_item("utc_timestamp_s")? {
            Some(v) if !v.is_none() => Some(v.extract::<f64>()?),
            _ => None,
        },
        is_flood_tide: match d.get_item("is_flood_tide")? {
            Some(v) if !v.is_none() => Some(v.extract::<bool>()?),
            _ => None,
        },
    })
}

fn modifiers_dict(py: Python<'_>, m: PhysicalModifiers) -> PyResult<Bound<'_, PyDict>> {
    let out = PyDict::new(py);
    out.set_item("delta_manning_n", m.delta_manning_n)?;
    out.set_item("delta_area_fraction", m.delta_area_fraction)?;
    out.set_item("delta_critical_shear_pa", m.delta_critical_shear_pa)?;
    out.set_item("sediment_kick_kg_m2_s", m.sediment_kick_kg_m2_s)?;
    out.set_item("silt_trap_efficiency", m.silt_trap_efficiency)?;
    out.set_item(
        "effective_bed_light_fraction",
        m.effective_bed_light_fraction,
    )?;
    out.set_item("bod_pulse_mg_l", m.bod_pulse_mg_l)?;
    out.set_item("cleared_this_tick", m.cleared_this_tick)?;
    out.set_item("benthic_do_demand_mg_l_day", m.benthic_do_demand_mg_l_day)?;
    out.set_item("vertical_migration_m_s", m.vertical_migration_m_s)?;
    Ok(out)
}

/// Evaluate stepped habitat suitability scores (`0..1`, `NaN` preserved) over `values`.
/// Each band tuple is `(below, score, score_in_migration)`.
#[pyfunction]
pub fn biology_band_scores(
    values: Vec<f64>,
    bands: Vec<(f64, f64, f64)>,
    migrating: bool,
) -> PyResult<Vec<f64>> {
    let parsed: Vec<SuitabilityBand> = bands
        .into_iter()
        .map(|(below, score, score_in_migration)| SuitabilityBand {
            below,
            score,
            score_in_migration,
        })
        .collect();
    band_scores(&values, &parsed, migrating).map_err(PyValueError::new_err)
}

/// Evaluate phytoplankton/cyanobacteria bloom classes (`-1`, `0`, `1`, `2`) element by element.
#[pyfunction]
pub fn biology_bloom_classes(
    temperatures_c: Vec<f64>,
    salinities_psu: Vec<f64>,
    gate_temp_c: f64,
    strong_temp_c: f64,
    salinity_below_psu: f64,
) -> PyResult<Vec<i8>> {
    if temperatures_c.len() != salinities_psu.len() {
        return Err(PyValueError::new_err(
            "temperatures_c and salinities_psu must have equal length",
        ));
    }
    Ok(temperatures_c
        .into_iter()
        .zip(salinities_psu)
        .map(|(t, s)| bloom_class(t, s, gate_temp_c, strong_temp_c, salinity_below_psu))
        .collect())
}

/// Beer-Lambert bed-light fraction `I_bed / I_0` (`0..1`).
#[pyfunction]
#[pyo3(signature = (depth_m, ssc_kg_m3, shade_fraction=0.0, kd_water_per_m=DEFAULT_KD_WATER_PER_M, kd_ssc_m2_per_kg=DEFAULT_KD_SSC_M2_PER_KG))]
pub fn biology_bed_light(
    depth_m: f64,
    ssc_kg_m3: f64,
    shade_fraction: f64,
    kd_water_per_m: f64,
    kd_ssc_m2_per_kg: f64,
) -> f64 {
    bed_light_fraction(
        depth_m,
        ssc_kg_m3,
        shade_fraction,
        kd_water_per_m,
        kd_ssc_m2_per_kg,
    )
}

/// Slow-clock biogeomorphology side-car wrapping `fdmr_math::biology::SideCar` (#276).
#[pyclass(name = "BioSideCar")]
pub struct PyBioSideCar {
    inner: SideCar,
}

#[pymethods]
impl PyBioSideCar {
    #[new]
    #[pyo3(signature = (slots, management=None, kd_water_per_m=DEFAULT_KD_WATER_PER_M, kd_ssc_m2_per_kg=DEFAULT_KD_SSC_M2_PER_KG))]
    fn new(
        slots: Vec<Bound<'_, PyDict>>,
        management: Option<Bound<'_, PyDict>>,
        kd_water_per_m: f64,
        kd_ssc_m2_per_kg: f64,
    ) -> PyResult<Self> {
        let mut parsed_slots = Vec::with_capacity(slots.len());
        for d in slots {
            let id: String = match d.get_item("id")? {
                Some(v) if !v.is_none() => v.extract()?,
                _ => "slot".to_string(),
            };
            let init = opt_f64(&d, "initial_state", 0.05)?;
            let env = parse_envelope(&d)?;
            parsed_slots.push(ArchetypeSlot::new(id, env, init));
        }

        let policy = match management {
            Some(m) => {
                let method_str: String = match m.get_item("method")? {
                    Some(v) if !v.is_none() => v.extract()?,
                    _ => "mechanical".to_string(),
                };
                let permitted = match m.get_item("permitted_days_of_year")? {
                    Some(v) if !v.is_none() => Some(v.extract::<(u16, u16)>()?),
                    _ => None,
                };
                Some(ManagementPolicy {
                    choke_threshold_fraction: opt_f64(&m, "choke_threshold_fraction", 0.35)?,
                    intervention_lag_days: opt_f64(&m, "intervention_lag_days", 14.0)?,
                    permitted_days_of_year: permitted,
                    residual_fraction: opt_f64(&m, "residual_fraction", 0.10)?,
                    method: parse_clearing(&method_str)?,
                })
            }
            None => None,
        };

        let mut inner = SideCar::new(parsed_slots, policy);
        inner.kd_water_per_m = kd_water_per_m;
        inner.kd_ssc_m2_per_kg = kd_ssc_m2_per_kg;
        Ok(Self { inner })
    }

    /// Evaluate physical modifiers for `env` without advancing slow-clock state.
    fn evaluate<'py>(
        &self,
        py: Python<'py>,
        env: &Bound<'py, PyDict>,
    ) -> PyResult<Bound<'py, PyDict>> {
        let parsed = parse_env(env)?;
        modifiers_dict(py, self.inner.evaluate(&parsed))
    }

    /// Advance cumulative biomass/dam states and management overrides by `dt_days`.
    #[pyo3(signature = (env, dt_days=1.0))]
    fn tick<'py>(
        &mut self,
        py: Python<'py>,
        env: &Bound<'py, PyDict>,
        dt_days: f64,
    ) -> PyResult<Bound<'py, PyDict>> {
        let parsed = parse_env(env)?;
        modifiers_dict(py, self.inner.tick_slow_clock(&parsed, dt_days))
    }

    /// Current `(id, state)` list across all slots.
    fn states(&self) -> Vec<(String, f64)> {
        self.inner
            .slots
            .iter()
            .map(|s| (s.id.clone(), s.state))
            .collect()
    }

    /// Consecutive choked days accumulated toward `intervention_lag_days`.
    fn choked_days(&self) -> f64 {
        self.inner.choked_days()
    }
}

#[pyfunction]
pub(super) fn bio_lunar_cycle(utc_timestamp_s: f64) -> (f64, f64) {
    let phase = lunar_phase_from_utc(utc_timestamp_s);
    (phase, spring_neap_index(phase))
}

#[pyfunction]
#[pyo3(signature = (do_mg_l, water_temp_c, velocity_m_s, depth_m, benthic_do_demand_mg_l_day, dt_s, reaeration_factor = 1.0))]
pub(super) fn bio_step_dissolved_oxygen(
    do_mg_l: f64,
    water_temp_c: f64,
    velocity_m_s: f64,
    depth_m: f64,
    benthic_do_demand_mg_l_day: f64,
    dt_s: f64,
    reaeration_factor: f64,
) -> f64 {
    step_dissolved_oxygen_column(
        do_mg_l,
        water_temp_c,
        velocity_m_s,
        depth_m,
        benthic_do_demand_mg_l_day,
        reaeration_factor,
        dt_s,
    )
}
