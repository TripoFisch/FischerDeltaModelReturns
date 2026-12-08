//! Python bindings for linear wave dispersion, shoaling, and depth-limited breaking (`#263`).

use std::collections::BTreeMap;

use fdmr_math::waves::{
    phase_and_group_speed, shoal_significant_height, solve_wavenumber, wave_action_current_factor,
    DEFAULT_BREAKER_GAMMA,
};
use pyo3::prelude::*;

#[pyfunction]
pub(super) fn wave_solve_wavenumber(omega_rad_s: f64, depth_m: f64) -> f64 {
    solve_wavenumber(omega_rad_s, depth_m)
}

#[pyfunction]
pub(super) fn wave_phase_and_group_speed(period_s: f64, depth_m: f64) -> (f64, f64, f64) {
    phase_and_group_speed(period_s, depth_m)
}

#[pyfunction]
#[pyo3(signature = (hs_offshore_m, tp_s, depth_offshore_m, depth_local_m, gamma_b = DEFAULT_BREAKER_GAMMA))]
pub(super) fn wave_shoal_significant_height(
    hs_offshore_m: f64,
    tp_s: f64,
    depth_offshore_m: f64,
    depth_local_m: f64,
    gamma_b: f64,
) -> (f64, f64, bool) {
    shoal_significant_height(
        hs_offshore_m,
        tp_s,
        depth_offshore_m,
        depth_local_m,
        gamma_b,
    )
}

#[pyfunction]
pub(super) fn wave_current_action_factor(
    cg_offshore_m_s: f64,
    cg_local_m_s: f64,
    current_speed_m_s: f64,
    cos_wave_current: f64,
) -> f64 {
    wave_action_current_factor(
        cg_offshore_m_s,
        cg_local_m_s,
        current_speed_m_s,
        cos_wave_current,
    )
}

#[pyfunction]
#[pyo3(signature = (hs_series, tp_series, depth_offshore_m, depth_local_series, gamma_b = DEFAULT_BREAKER_GAMMA))]
pub(super) fn wave_shoal_series(
    hs_series: Vec<f64>,
    tp_series: Vec<f64>,
    depth_offshore_m: f64,
    depth_local_series: Vec<f64>,
    gamma_b: f64,
) -> BTreeMap<String, Vec<f64>> {
    let n = hs_series
        .len()
        .min(tp_series.len())
        .min(depth_local_series.len());
    let mut hs_out = Vec::with_capacity(n);
    let mut ks_out = Vec::with_capacity(n);
    let mut brk_out = Vec::with_capacity(n);
    for i in 0..n {
        let (hs, ks, brk) = shoal_significant_height(
            hs_series[i],
            tp_series[i],
            depth_offshore_m,
            depth_local_series[i],
            gamma_b,
        );
        hs_out.push(hs);
        ks_out.push(ks);
        brk_out.push(if brk { 1.0 } else { 0.0 });
    }
    [
        ("hs_m".to_owned(), hs_out),
        ("shoaling_ks".to_owned(), ks_out),
        ("is_breaking".to_owned(), brk_out),
    ]
    .into_iter()
    .collect()
}

pub(super) fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(wave_solve_wavenumber, m)?)?;
    m.add_function(wrap_pyfunction!(wave_phase_and_group_speed, m)?)?;
    m.add_function(wrap_pyfunction!(wave_shoal_significant_height, m)?)?;
    m.add_function(wrap_pyfunction!(wave_current_action_factor, m)?)?;
    m.add_function(wrap_pyfunction!(wave_shoal_series, m)?)?;
    Ok(())
}
