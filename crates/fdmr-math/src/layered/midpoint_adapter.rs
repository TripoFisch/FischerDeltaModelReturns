//! Explicit research adapter: fixed-width, one-layer, homogeneous pressure only.
//! Every trial is private. The ordinary layered advance never selects this path.

use super::barotropic_midpoint::{Coefficients, Graph, Refusal, SolverOptions, State, Trial};
use super::{Block, BlockError, Boundary, End, Params, Report, Totals, TransportScheme, G, H_MIN};

const SALINITY_TOLERANCE: f64 = 1e-10;

/// Fixed horizon and physical norm; no trial-dependent normalization.
#[derive(Debug, Clone, PartialEq)]
pub struct MidpointConfig {
    pub reference_level_m: f64,
    pub horizon_s: f64,
    pub relative_tolerance: f64,
    pub absolute_tolerance: f64,
    pub initial_step_s: f64,
    pub minimum_step_s: f64,
    pub max_trials: usize,
    /// Optional declared forcing amplitude, fixed before the first advance.
    pub norm_reference_level_m: Option<f64>,
    pub solver: SolverOptions,
}

/// Last successful call only. A failed call preserves this report and all state.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct MidpointAudit {
    pub trials: usize,
    pub accepted_half_steps: usize,
    pub rejected_error: usize,
    pub rejected_depth: usize,
    pub rejected_donor: usize,
    pub linear_solves: usize,
    pub linear_iterations: usize,
    pub start_s: f64,
    pub end_s: f64,
    pub estimated_error: f64,
    pub total_estimated_error: f64,
    pub backward_error_max: f64,
    pub water_residual_max_m3: f64,
    pub momentum_residual_max_ms: f64,
    pub energy_work_residual_max: f64,
    pub energy_before: f64,
    pub energy_after: f64,
    pub work: f64,
    /// Original native face order; positive is Face.from -> Face.to.
    pub face_amount_m3: Vec<f64>,
    pub face_positive_m3: Vec<f64>,
    pub face_negative_m3: Vec<f64>,
    pub last_half_start_s: f64,
    pub last_half_duration_s: f64,
    /// Original port order; closed ports have None.
    pub last_midpoint_head_m: Vec<Option<f64>>,
}

/// Read-only configuration and index correspondence, without mutable Graph access.
#[derive(Debug, Clone)]
pub struct MidpointView {
    pub config: MidpointConfig,
    pub coefficients: Coefficients,
    pub active_faces: Vec<usize>,
    pub external_ports: Vec<usize>,
    pub uniform_salinity: f64,
    pub salinity_tolerance: f64,
    pub norm_scale: f64,
    pub total_error_budget: f64,
    pub elapsed_s: f64,
    pub estimated_error_used: f64,
    pub trials_used: usize,
}

#[derive(Debug, Clone)]
pub(super) struct Adapter {
    config: MidpointConfig,
    graph: Graph,
    params: Params,
    width: Vec<f64>,
    reference_area: Vec<f64>,
    active_faces: Vec<usize>,
    external_ports: Vec<usize>,
    closed_ports: Vec<bool>,
    salinity: f64,
    norm_scale: f64,
    budget: f64,
    elapsed: f64,
    used: f64,
    trials_used: usize,
    suggested: f64,
    audit: MidpointAudit,
}

fn error(message: impl Into<String>) -> BlockError {
    BlockError(message.into())
}

// Result::map_err hands over the owned refusal; no extra reference adapter needed.
#[allow(clippy::needless_pass_by_value)]
fn core_error(e: Refusal) -> BlockError {
    error(format!("midpoint operator refused: {e}"))
}

fn eligible_params(block: &Block) -> Result<(), BlockError> {
    let p = &block.params;
    // Params is public: changing its layer count cannot relabel arrays created
    // for a multilayer block as an eligible one-layer state.
    if [&block.area, &block.salt, &block.tracer]
        .iter()
        .any(|rows| rows.len() != block.cells.len() || rows.iter().any(|row| row.len() != 1))
        || [&block.u, &block.q]
            .iter()
            .any(|rows| rows.len() != block.faces.len() || rows.iter().any(|row| row.len() != 1))
        || block.guess.len() != block.cells.len()
        || block.guess.iter().any(|row| row.len() != 2)
    {
        return Err(error(
            "midpoint requires actual one-layer native array shapes",
        ));
    }
    if p.layers != 1
        || block.transport_scheme != TransportScheme::DonorCell
        || [
            p.manning,
            p.interfacial,
            p.entrainment,
            p.exchange,
            p.instability_exchange,
            p.dispersion,
        ]
        .iter()
        .any(|&x| x != 0.0)
        || !p.temperature.is_finite()
        || !p.courant.is_finite()
        || p.courant <= 0.0
        || p.courant > 1.0
    {
        return Err(error(
            "midpoint requires one layer, donor-cell transport and zero closures",
        ));
    }
    Ok(())
}

impl Adapter {
    fn state(&self, block: &Block) -> State {
        State {
            eta: block
                .area
                .iter()
                .enumerate()
                .map(|(c, a)| (a[0] - self.reference_area[c]) / self.width[c])
                .collect(),
            velocity: self.active_faces.iter().map(|&f| block.u[f][0]).collect(),
        }
    }

    fn validate_state(&self, block: &Block) -> Result<(), BlockError> {
        eligible_params(block)?;
        if block.params != self.params {
            return Err(error("midpoint parameters changed after configuration"));
        }
        for c in 0..block.cells.len() {
            let volume = block.area[c][0] * block.cells[c].length;
            let s = block.salt[c][0] / volume;
            if !volume.is_finite()
                || block.area[c][0] / self.width[c] <= H_MIN
                || !s.is_finite()
                || block.salt[c][0] < 0.0
                || (s - self.salinity).abs() > SALINITY_TOLERANCE * self.salinity.max(1.0)
                || !block.tracer[c][0].is_finite()
                || block.tracer[c][0] < 0.0
            {
                return Err(error(
                    "midpoint requires wet finite inventories and homogeneous salt",
                ));
            }
        }
        if block
            .u
            .iter()
            .chain(&block.q)
            .flatten()
            .any(|v| !v.is_finite())
        {
            return Err(error("nonfinite native face state"));
        }
        for (p, &closed) in self.closed_ports.iter().enumerate() {
            if closed && block.u[block.port_face[p]][0] != 0.0 {
                return Err(error(
                    "a closed midpoint face must start with zero momentum",
                ));
            }
        }
        Ok(())
    }

    fn validate_boundaries(&self, block: &Block, bounds: &[Boundary]) -> Result<(), BlockError> {
        if bounds.len() != block.ports {
            return Err(error("one midpoint boundary per port required"));
        }
        for (p, b) in bounds.iter().enumerate() {
            match b {
                Boundary::Closed if self.closed_ports[p] => {}
                Boundary::Level {
                    level,
                    interfaces,
                    salinity,
                } if !self.closed_ports[p] => {
                    let face = &block.faces[block.port_face[p]];
                    let ((End::Cell(c), _) | (_, End::Cell(c))) = (face.from, face.to) else {
                        unreachable!("validated native face")
                    };
                    if !level.is_finite()
                        || level - block.cells[c].section.bed() <= H_MIN
                        || !interfaces.is_empty()
                        || salinity.len() != 1
                        || !salinity[0].is_finite()
                        || salinity[0] < 0.0
                        || (salinity[0] - self.salinity).abs()
                            > SALINITY_TOLERANCE * self.salinity.max(1.0)
                    {
                        return Err(error(
                            "midpoint level port must be wet and have the frozen homogeneous salt",
                        ));
                    }
                }
                _ => {
                    return Err(error(
                        "midpoint refuses Flow ports and boundary-kind changes",
                    ))
                }
            }
        }
        Ok(())
    }

    fn view(&self) -> MidpointView {
        MidpointView {
            config: self.config.clone(),
            coefficients: self.graph.coefficients().clone(),
            active_faces: self.active_faces.clone(),
            external_ports: self.external_ports.clone(),
            uniform_salinity: self.salinity,
            salinity_tolerance: SALINITY_TOLERANCE,
            norm_scale: self.norm_scale,
            total_error_budget: self.budget,
            elapsed_s: self.elapsed,
            estimated_error_used: self.used,
            trials_used: self.trials_used,
        }
    }
}

impl Block {
    /// Research-only initialization, in original face orientation. No water moves.
    /// Clears any old configuration and last-flow values, but never a Python save slot.
    /// # Errors
    /// Requires one layer and one finite velocity per native face.
    pub fn set_midpoint_velocities(&mut self, velocity: &[f64]) -> Result<(), BlockError> {
        if self.params.layers != 1
            || velocity.len() != self.faces.len()
            || velocity.iter().any(|v| !v.is_finite())
            || self.u.iter().chain(&self.q).any(|row| row.len() != 1)
        {
            return Err(error(
                "one finite midpoint velocity per face in a one-layer block required",
            ));
        }
        for (f, &u) in velocity.iter().enumerate() {
            self.u[f][0] = u;
            self.q[f][0] = 0.0;
        }
        self.midpoint = None;
        Ok(())
    }

    /// Freeze a single reference geometry, salt and physical norm for a horizon.
    /// Nonlinear advection is deliberately absent from this pressure-only method.
    /// # Errors
    /// Unsupported geometry/physics, invalid settings or nonwet state; no mutation.
    #[allow(clippy::too_many_lines)]
    pub fn configure_midpoint(
        &mut self,
        config: MidpointConfig,
        boundaries: &[Boundary],
    ) -> Result<(), BlockError> {
        eligible_params(self)?;
        if self.cells.is_empty()
            || !config.reference_level_m.is_finite()
            || ![
                config.horizon_s,
                config.absolute_tolerance,
                config.initial_step_s,
                config.minimum_step_s,
            ]
            .iter()
            .all(|v| v.is_finite() && *v > 0.0)
            || !config.relative_tolerance.is_finite()
            || config.relative_tolerance < 0.0
            || config.initial_step_s < config.minimum_step_s
            || config.max_trials == 0
            || config.max_trials > 1_000_000
            || config
                .norm_reference_level_m
                .is_some_and(|v| !v.is_finite() || v <= 0.0)
            || boundaries.len() != self.ports
            || config.solver.max_iterations == 0
            || config.solver.max_iterations > 4096
            || !config.solver.backward_tolerance.is_finite()
            || config.solver.backward_tolerance <= 0.0
            || config.solver.backward_tolerance > 1e-6
        {
            return Err(error("invalid fixed midpoint settings or horizon"));
        }
        let width: Vec<f64> = self
            .cells
            .iter()
            .map(|c| {
                c.section.constant_width().ok_or_else(|| {
                    error(
                        "midpoint storage must have the same positive width at every section knot",
                    )
                })
            })
            .collect::<Result<_, _>>()?;
        let depth: Vec<f64> = self
            .cells
            .iter()
            .map(|c| config.reference_level_m - c.section.bed())
            .collect();
        if depth.iter().any(|v| !v.is_finite() || *v <= H_MIN) {
            return Err(error("midpoint reference geometry must be fully wet"));
        }
        let reference_area: Vec<f64> = width.iter().zip(&depth).map(|(w, d)| w * d).collect();
        let mut external_ports = Vec::new();
        let mut port_node = vec![None; self.ports];
        let mut closed_ports = vec![false; self.ports];
        for (p, b) in boundaries.iter().enumerate() {
            match b {
                Boundary::Closed => closed_ports[p] = true,
                Boundary::Level { .. } => {
                    port_node[p] = Some(self.cells.len() + external_ports.len());
                    external_ports.push(p);
                }
                Boundary::Flow { .. } => {
                    return Err(error("midpoint does not admit Flow boundaries"))
                }
            }
        }
        let mut active_faces = Vec::new();
        let mut edges = Vec::new();
        let mut area = Vec::new();
        let mut distance = Vec::new();
        for (f, face) in self.faces.iter().enumerate() {
            if [face.from, face.to]
                .iter()
                .any(|end| matches!(end, End::Port(p) if closed_ports[*p]))
            {
                continue;
            }
            let node = |end: End| match end {
                End::Cell(c) => Ok(c),
                End::Port(p) => {
                    port_node[p].ok_or_else(|| error("active midpoint face has no level-port node"))
                }
            };
            let a = |end: End, other: End| match end {
                End::Cell(c) => reference_area[c],
                End::Port(_) => match other {
                    End::Cell(c) => reference_area[c],
                    End::Port(_) => unreachable!("native geometry"),
                },
            };
            active_faces.push(f);
            edges.push([node(face.from)?, node(face.to)?]);
            area.push(f64::midpoint(a(face.from, face.to), a(face.to, face.from)));
            distance.push(face.dx);
        }
        let graph = Graph::new(Coefficients {
            storage: width
                .iter()
                .zip(&self.cells)
                .map(|(w, c)| w * c.length)
                .collect(),
            area,
            distance,
            depth,
            edges,
            external_nodes: external_ports.len(),
            gravity: G,
        })
        .map_err(core_error)?;
        let salinity = self.salt[0][0] / (self.area[0][0] * self.cells[0].length);
        let mut adapter = Adapter {
            suggested: config.initial_step_s,
            config,
            graph,
            params: self.params.clone(),
            width,
            reference_area,
            active_faces,
            external_ports,
            closed_ports,
            salinity,
            norm_scale: 0.0,
            budget: 0.0,
            elapsed: 0.0,
            used: 0.0,
            trials_used: 0,
            audit: MidpointAudit::default(),
        };
        adapter.validate_state(self)?;
        adapter.validate_boundaries(self, boundaries)?;
        let initial = adapter
            .graph
            .norm(&adapter.state(self))
            .map_err(core_error)?;
        let reference_scale = (G * adapter.graph.coefficients().storage.iter().sum::<f64>()).sqrt();
        adapter.norm_scale = match adapter.config.norm_reference_level_m {
            Some(amplitude) => initial.max(reference_scale * amplitude),
            None => {
                if initial > 0.0 {
                    initial
                } else {
                    reference_scale * 1e-4
                }
            }
        };
        adapter.budget = adapter.config.relative_tolerance * adapter.norm_scale
            + adapter.config.absolute_tolerance;
        if !adapter.norm_scale.is_finite() || !adapter.budget.is_finite() || adapter.budget <= 0.0 {
            return Err(error("nonfinite midpoint normalization or budget"));
        }
        self.midpoint = Some(adapter);
        Ok(())
    }

    #[must_use]
    pub fn midpoint_config(&self) -> Option<MidpointView> {
        self.midpoint.as_ref().map(Adapter::view)
    }

    #[must_use]
    pub fn midpoint_audit(&self) -> Option<&MidpointAudit> {
        self.midpoint.as_ref().map(|a| &a.audit)
    }

    /// Separate research advance. Both accepted halves use one exact face amount
    /// for water, scalars and ports. Any failure leaves the complete Block intact.
    /// # Errors
    /// Unsupported input/state, exhausted horizon/trial/solve budget, or failed
    /// positivity/energy/continuity admission. No fallback to ordinary hydraulics.
    // Exact comparisons detect clock stagnation and the selected final interval.
    #[allow(clippy::too_many_arguments, clippy::too_many_lines, clippy::float_cmp)]
    pub fn advance_midpoint_transport(
        &mut self,
        dt: f64,
        from: &[Boundary],
        to: &[Boundary],
        wind_from: (f64, f64),
        wind_to: (f64, f64),
        tracer_from: &[Vec<f64>],
        tracer_to: &[Vec<f64>],
    ) -> Result<Report, BlockError> {
        let mut adapter = self
            .midpoint
            .clone()
            .ok_or_else(|| error("configure midpoint before research advance"))?;
        adapter.validate_state(self)?;
        adapter.validate_boundaries(self, from)?;
        adapter.validate_boundaries(self, to)?;
        if !dt.is_finite()
            || dt < 0.0
            || adapter.elapsed + dt > adapter.config.horizon_s
            || [wind_from.0, wind_from.1, wind_to.0, wind_to.1]
                .iter()
                .any(|&v| v != 0.0)
        {
            return Err(error(
                "midpoint requires zero wind and a finite step within its fixed horizon",
            ));
        }
        for values in [tracer_from, tracer_to] {
            if values.len() != self.ports
                || values
                    .iter()
                    .any(|v| v.len() != 1 || !v[0].is_finite() || v[0] < 0.0)
            {
                return Err(error(
                    "one finite nonnegative midpoint boundary dye value per port required",
                ));
            }
        }
        let mut report = empty_report(self.ports);
        if dt == 0.0 {
            return Ok(report);
        }
        let mut work = self.clone();
        work.midpoint = None;
        let mut audit = MidpointAudit {
            start_s: adapter.elapsed,
            end_s: adapter.elapsed,
            energy_before: adapter
                .graph
                .energy(&adapter.state(&work))
                .map_err(core_error)?,
            face_amount_m3: vec![0.0; self.faces.len()],
            face_positive_m3: vec![0.0; self.faces.len()],
            face_negative_m3: vec![0.0; self.faces.len()],
            ..MidpointAudit::default()
        };
        let mut time = 0.0;
        while time < dt {
            if adapter.trials_used + audit.trials >= adapter.config.max_trials {
                return Err(error(
                    "midpoint horizon trial budget exhausted; entire call restored",
                ));
            }
            let remaining = dt - time;
            let h = adapter.suggested.min(remaining);
            if !h.is_finite() || h < adapter.config.minimum_step_s || time + h == time {
                return Err(error(
                    "midpoint minimum step or clock progress refusal; entire call restored",
                ));
            }
            audit.trials += 1;
            let start = adapter.state(&work);
            let result = trial_pair(
                &adapter,
                &work,
                &start,
                time,
                h,
                dt,
                from,
                to,
                tracer_from,
                tracer_to,
                &mut audit,
            );
            let (fine, fine_report, halves, difference) = match result {
                Ok(result) => result,
                Err(AttemptError::Depth) => {
                    audit.rejected_depth += 1;
                    adapter.suggested = h / 2.0;
                    continue;
                }
                Err(AttemptError::Donor) => {
                    audit.rejected_donor += 1;
                    adapter.suggested = h / 2.0;
                    continue;
                }
                Err(AttemptError::Fatal(e)) => return Err(e),
            };
            let estimate = adapter.graph.norm(&difference).map_err(core_error)? / 3.0;
            let allowance = adapter.budget * (h / adapter.config.horizon_s);
            if !estimate.is_finite() || !allowance.is_finite() || allowance <= 0.0 {
                return Err(error("invalid midpoint error estimate/allowance"));
            }
            let factor = if estimate == 0.0 {
                2.0
            } else {
                (0.9 * (allowance / estimate).sqrt()).clamp(0.2, 2.0)
            };
            adapter.suggested = h * factor;
            if estimate > allowance {
                audit.rejected_error += 1;
                continue;
            }
            work = fine;
            add_report(&mut report, &fine_report);
            audit.estimated_error += estimate;
            for half in halves {
                audit.accepted_half_steps += 1;
                audit.work += half.trial.boundary_work + half.trial.source_work;
                audit.backward_error_max = audit.backward_error_max.max(half.trial.backward_error);
                audit.water_residual_max_m3 = audit.water_residual_max_m3.max(half.water_residual);
                audit.momentum_residual_max_ms = audit
                    .momentum_residual_max_ms
                    .max(half.trial.momentum_residual);
                audit.energy_work_residual_max =
                    audit.energy_work_residual_max.max(half.energy_residual);
                for (&f, &amount) in adapter.active_faces.iter().zip(&half.trial.face_amount) {
                    audit.face_amount_m3[f] += amount;
                    audit.face_positive_m3[f] += amount.max(0.0);
                    audit.face_negative_m3[f] += (-amount).max(0.0);
                }
                audit.last_half_start_s = adapter.elapsed + half.time;
                audit.last_half_duration_s = half.duration;
                audit.last_midpoint_head_m = half.heads;
            }
            time = if h == remaining { dt } else { time + h };
        }
        adapter.elapsed += dt;
        adapter.used += audit.estimated_error;
        adapter.trials_used += audit.trials;
        if adapter.used > adapter.budget * (1.0 + 64.0 * f64::EPSILON) {
            return Err(error("midpoint cumulative estimated budget exceeded"));
        }
        audit.end_s = adapter.elapsed;
        audit.total_estimated_error = adapter.used;
        audit.energy_after = adapter
            .graph
            .energy(&adapter.state(&work))
            .map_err(core_error)?;
        if ![audit.energy_after, audit.work, adapter.used]
            .iter()
            .all(|v| v.is_finite())
        {
            return Err(error("nonfinite midpoint accepted ledger"));
        }
        adapter.audit = audit;
        work.midpoint = Some(adapter);
        *self = work;
        Ok(report)
    }
}

fn empty_report(ports: usize) -> Report {
    Report {
        ports: vec![Totals::default(); ports],
        port_layers: vec![vec![Totals::default(); 1]; ports],
        ..Report::default()
    }
}

fn add_totals(a: &mut Totals, b: &Totals) {
    a.volume_in += b.volume_in;
    a.volume_out += b.volume_out;
    a.salt_in += b.salt_in;
    a.salt_out += b.salt_out;
    a.tracer_in += b.tracer_in;
    a.tracer_out += b.tracer_out;
}

fn add_report(a: &mut Report, b: &Report) {
    a.substeps += b.substeps;
    a.unstable += b.unstable;
    for p in 0..a.ports.len() {
        add_totals(&mut a.ports[p], &b.ports[p]);
        add_totals(&mut a.port_layers[p][0], &b.port_layers[p][0]);
    }
}

enum AttemptError {
    Depth,
    Donor,
    Fatal(BlockError),
}
impl From<Refusal> for AttemptError {
    fn from(e: Refusal) -> Self {
        match e {
            Refusal::NonPositiveDepth { .. } => Self::Depth,
            _ => Self::Fatal(core_error(e)),
        }
    }
}

struct Half {
    trial: Trial,
    water_residual: f64,
    energy_residual: f64,
    time: f64,
    duration: f64,
    heads: Vec<Option<f64>>,
}

fn boundary_at(a: &[Boundary], b: &[Boundary], fraction: f64) -> Vec<Boundary> {
    a.iter()
        .zip(b)
        .map(|(x, y)| super::between(x, y, fraction))
        .collect()
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn trial_pair(
    adapter: &Adapter,
    block: &Block,
    start: &State,
    time: f64,
    h: f64,
    dt: f64,
    from: &[Boundary],
    to: &[Boundary],
    dye_from: &[Vec<f64>],
    dye_to: &[Vec<f64>],
    audit: &mut MidpointAudit,
) -> Result<(Block, Report, [Half; 2], State), AttemptError> {
    let middle = boundary_at(from, to, (time + h / 2.0) / dt);
    let heads = external_heads(adapter, &middle);
    audit.linear_solves += 1;
    let full = adapter.graph.midpoint(
        start,
        h,
        &heads,
        &vec![0.0; block.cells.len()],
        adapter.config.solver,
    )?;
    audit.linear_iterations += full.iterations;
    let mut fine = block.clone();
    let mut report = empty_report(block.ports);
    let first = half_step(
        adapter,
        &mut fine,
        time,
        h / 2.0,
        dt,
        from,
        to,
        dye_from,
        dye_to,
        &mut report,
        audit,
    )?;
    let second = half_step(
        adapter,
        &mut fine,
        time + h / 2.0,
        h / 2.0,
        dt,
        from,
        to,
        dye_from,
        dye_to,
        &mut report,
        audit,
    )?;
    let state = adapter.state(&fine);
    let difference = State {
        eta: state
            .eta
            .iter()
            .zip(&full.state.eta)
            .map(|(a, b)| a - b)
            .collect(),
        velocity: state
            .velocity
            .iter()
            .zip(&full.state.velocity)
            .map(|(a, b)| a - b)
            .collect(),
    };
    Ok((fine, report, [first, second], difference))
}

fn external_heads(adapter: &Adapter, bounds: &[Boundary]) -> Vec<f64> {
    adapter
        .external_ports
        .iter()
        .map(|&p| match bounds[p] {
            Boundary::Level { level, .. } => level - adapter.config.reference_level_m,
            _ => unreachable!("frozen level boundary"),
        })
        .collect()
}

#[allow(clippy::too_many_arguments, clippy::too_many_lines)]
fn half_step(
    adapter: &Adapter,
    block: &mut Block,
    time: f64,
    h: f64,
    dt: f64,
    from: &[Boundary],
    to: &[Boundary],
    dye_from: &[Vec<f64>],
    dye_to: &[Vec<f64>],
    report: &mut Report,
    audit: &mut MidpointAudit,
) -> Result<Half, AttemptError> {
    let fraction = (time + h / 2.0) / dt;
    let bounds = boundary_at(from, to, fraction);
    let heads = external_heads(adapter, &bounds);
    let start = adapter.state(block);
    audit.linear_solves += 1;
    let trial = adapter.graph.midpoint(
        &start,
        h,
        &heads,
        &vec![0.0; block.cells.len()],
        adapter.config.solver,
    )?;
    audit.linear_iterations += trial.iterations;
    if trial
        .state
        .eta
        .iter()
        .zip(&adapter.graph.coefficients().depth)
        .any(|(e, d)| e + d <= H_MIN)
    {
        return Err(AttemptError::Depth);
    }
    let mut amounts = vec![vec![0.0; 1]; block.faces.len()];
    let mut q = amounts.clone();
    let mut outward = vec![0.0; block.cells.len()];
    let mut change = outward.clone();
    for (&f, &amount) in adapter.active_faces.iter().zip(&trial.face_amount) {
        amounts[f][0] = amount;
        q[f][0] = amount / h;
        if !q[f][0].is_finite() || (amount != 0.0 && q[f][0] == 0.0) {
            return Err(AttemptError::Fatal(error(
                "unrepresentable midpoint mean face rate",
            )));
        }
        let face = &block.faces[f];
        if let End::Cell(c) = face.from {
            change[c] -= amount;
            outward[c] += amount.max(0.0);
        }
        if let End::Cell(c) = face.to {
            change[c] += amount;
            outward[c] += (-amount).max(0.0);
        }
    }
    for c in 0..block.cells.len() {
        let volume = block.area[c][0] * block.cells[c].length;
        if !outward[c].is_finite() || outward[c] > volume {
            return Err(AttemptError::Donor);
        }
        if volume + change[c] <= adapter.width[c] * H_MIN * block.cells[c].length {
            return Err(AttemptError::Depth);
        }
    }
    let dye: Vec<Vec<f64>> = dye_from
        .iter()
        .zip(dye_to)
        .map(|(a, b)| vec![a[0] + fraction * (b[0] - a[0])])
        .collect();
    let cols: Vec<_> = (0..block.cells.len())
        .map(|c| block.cell_column(c))
        .collect();
    let pcols: Vec<_> = bounds
        .iter()
        .enumerate()
        .map(|(p, b)| {
            let face = &block.faces[block.port_face[p]];
            let ((End::Cell(c), _) | (_, End::Cell(c))) = (face.from, face.to) else {
                unreachable!("native geometry")
            };
            block.port_column(b, &block.cells[c].section)
        })
        .collect();
    let before: Vec<_> = block
        .area
        .iter()
        .zip(&block.cells)
        .map(|(a, c)| a[0] * c.length)
        .collect();
    block.transport_amounts(
        h,
        &bounds,
        &dye,
        &cols,
        &pcols,
        q.clone(),
        report,
        Some(&amounts),
    );
    if block.q != q {
        return Err(AttemptError::Fatal(error(
            "midpoint water was rescaled after acceptance",
        )));
    }
    for (&f, &u) in adapter.active_faces.iter().zip(&trial.state.velocity) {
        block.u[f][0] = u;
    }
    adapter.validate_state(block).map_err(AttemptError::Fatal)?;
    let actual = adapter.state(block);
    let mut water_residual = trial.water_residual;
    for c in 0..block.cells.len() {
        let after = block.area[c][0] * block.cells[c].length;
        let predicted = adapter.graph.coefficients().storage[c]
            * (adapter.graph.coefficients().depth[c] + trial.state.eta[c]);
        let residual = (after - before[c] - change[c])
            .abs()
            .max((after - predicted).abs());
        water_residual = water_residual.max(residual);
        if residual > 1e-7 + 1e-12 * before[c].abs().max(after.abs()).max(outward[c]) {
            return Err(AttemptError::Fatal(error(
                "midpoint native volume differs from shared face amounts",
            )));
        }
    }
    let after_energy = adapter.graph.energy(&actual)?;
    let work = trial.boundary_work + trial.source_work;
    let energy_residual = (after_energy - trial.energy_before - work).abs();
    if energy_residual
        > 1e-12
            + 5e-10
                * trial
                    .energy_before
                    .abs()
                    .max(after_energy.abs())
                    .max(work.abs())
    {
        return Err(AttemptError::Fatal(error(
            "midpoint committed energy/work residual exceeded",
        )));
    }
    report.substeps += 1;
    let port_heads = bounds
        .iter()
        .map(|b| match b {
            Boundary::Level { level, .. } => Some(*level),
            _ => None,
        })
        .collect();
    Ok(Half {
        trial,
        water_residual,
        energy_residual,
        time,
        duration: h,
        heads: port_heads,
    })
}
