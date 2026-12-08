//! Thin wrappers for the explicit fixed-coefficient research operator.
use fdmr_math::layered::barotropic_midpoint::{Coefficients, Graph, SolverOptions, State};
use fdmr_math::layered::{MidpointAudit, MidpointView};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyDict;

#[pyfunction]
#[pyo3(signature = (storage_m2, area_m2, distance_m, depth_m, edges, external_nodes, gravity,
    eta_m, velocity_ms, step_s, boundary_head_m, source_m3s, solver_tolerance=1e-13, solver_iterations=512))]
#[allow(clippy::too_many_arguments)]
pub(super) fn barotropic_midpoint_trial(
    py: Python<'_>,
    storage_m2: Vec<f64>,
    area_m2: Vec<f64>,
    distance_m: Vec<f64>,
    depth_m: Vec<f64>,
    edges: Vec<[usize; 2]>,
    external_nodes: usize,
    gravity: f64,
    eta_m: Vec<f64>,
    velocity_ms: Vec<f64>,
    step_s: f64,
    boundary_head_m: Vec<f64>,
    source_m3s: Vec<f64>,
    solver_tolerance: f64,
    solver_iterations: usize,
) -> PyResult<Py<PyDict>> {
    let graph = Graph::new(Coefficients {
        storage: storage_m2,
        area: area_m2,
        distance: distance_m,
        depth: depth_m,
        edges,
        external_nodes,
        gravity,
    })
    .map_err(|e| PyValueError::new_err(e.to_string()))?;
    let trial = graph
        .midpoint(
            &State {
                eta: eta_m,
                velocity: velocity_ms,
            },
            step_s,
            &boundary_head_m,
            &source_m3s,
            SolverOptions {
                backward_tolerance: solver_tolerance,
                max_iterations: solver_iterations,
            },
        )
        .map_err(|e| PyValueError::new_err(e.to_string()))?;
    let d = PyDict::new(py);
    d.set_item("eta_m", trial.state.eta)?;
    d.set_item("velocity_ms", trial.state.velocity)?;
    d.set_item("face_amount_m3", trial.face_amount)?;
    d.set_item("source_amount_m3", trial.source_amount)?;
    d.set_item("external_amount_m3", trial.external_amount)?;
    d.set_item("midpoint_eta_m", trial.midpoint_eta)?;
    d.set_item("boundary_work", trial.boundary_work)?;
    d.set_item("source_work", trial.source_work)?;
    d.set_item("energy_before", trial.energy_before)?;
    d.set_item("energy_after", trial.energy_after)?;
    d.set_item("backward_error", trial.backward_error)?;
    d.set_item("water_residual", trial.water_residual)?;
    d.set_item("momentum_residual", trial.momentum_residual)?;
    d.set_item("iterations", trial.iterations)?;
    Ok(d.unbind())
}

pub(super) fn config_dict(py: Python<'_>, view: MidpointView) -> PyResult<Py<PyDict>> {
    let d = PyDict::new(py);
    let c = &view.config;
    let g = &view.coefficients;
    d.set_item("reference_level_m", c.reference_level_m)?;
    d.set_item("horizon_s", c.horizon_s)?;
    d.set_item("relative_tolerance", c.relative_tolerance)?;
    d.set_item("absolute_tolerance", c.absolute_tolerance)?;
    d.set_item("initial_step_s", c.initial_step_s)?;
    d.set_item("minimum_step_s", c.minimum_step_s)?;
    d.set_item("max_trials", c.max_trials)?;
    d.set_item("norm_reference_level_m", c.norm_reference_level_m)?;
    d.set_item("solver_tolerance", c.solver.backward_tolerance)?;
    d.set_item("solver_iterations", c.solver.max_iterations)?;
    d.set_item("storage_m2", &g.storage)?;
    d.set_item("area_m2", &g.area)?;
    d.set_item("distance_m", &g.distance)?;
    d.set_item("depth_m", &g.depth)?;
    d.set_item("edges", &g.edges)?;
    d.set_item("external_nodes", g.external_nodes)?;
    d.set_item("gravity", g.gravity)?;
    d.set_item("active_faces", view.active_faces)?;
    d.set_item("external_ports", view.external_ports)?;
    d.set_item("uniform_salinity", view.uniform_salinity)?;
    d.set_item("salinity_tolerance", view.salinity_tolerance)?;
    d.set_item("norm_scale", view.norm_scale)?;
    d.set_item("total_error_budget", view.total_error_budget)?;
    d.set_item("elapsed_s", view.elapsed_s)?;
    d.set_item("estimated_error_used", view.estimated_error_used)?;
    d.set_item("trials_used", view.trials_used)?;
    d.set_item(
        "scope",
        "fixed-coefficient, one-layer, homogeneous, pressure-only research",
    )?;
    Ok(d.unbind())
}

pub(super) fn audit_dict(py: Python<'_>, a: &MidpointAudit) -> PyResult<Py<PyDict>> {
    let d = PyDict::new(py);
    d.set_item("trials", a.trials)?;
    d.set_item("accepted_half_steps", a.accepted_half_steps)?;
    d.set_item("rejected_error", a.rejected_error)?;
    d.set_item("rejected_depth", a.rejected_depth)?;
    d.set_item("rejected_donor", a.rejected_donor)?;
    d.set_item("linear_solves", a.linear_solves)?;
    d.set_item("successful_linear_iterations", a.linear_iterations)?;
    d.set_item("start_s", a.start_s)?;
    d.set_item("end_s", a.end_s)?;
    d.set_item("estimated_error", a.estimated_error)?;
    d.set_item("total_estimated_error", a.total_estimated_error)?;
    d.set_item("backward_error_max", a.backward_error_max)?;
    d.set_item("water_residual_max_m3", a.water_residual_max_m3)?;
    d.set_item("momentum_residual_max_ms", a.momentum_residual_max_ms)?;
    d.set_item("energy_work_residual_max", a.energy_work_residual_max)?;
    d.set_item("energy_before", a.energy_before)?;
    d.set_item("energy_after", a.energy_after)?;
    d.set_item("work", a.work)?;
    d.set_item("face_amount_m3", &a.face_amount_m3)?;
    d.set_item("face_positive_m3", &a.face_positive_m3)?;
    d.set_item("face_negative_m3", &a.face_negative_m3)?;
    d.set_item("last_half_start_s", a.last_half_start_s)?;
    d.set_item("last_half_duration_s", a.last_half_duration_s)?;
    d.set_item("last_midpoint_head_m", &a.last_midpoint_head_m)?;
    Ok(d.unbind())
}

pub(super) fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(barotropic_midpoint_trial, m)?)
}
