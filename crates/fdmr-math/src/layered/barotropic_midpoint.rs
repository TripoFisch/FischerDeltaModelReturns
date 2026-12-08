//! A pure, fixed-positive-coefficient graph pressure/continuity trial.
//!
//! This research operator matches `gate_barotropic_midpoint/midpoint.py`:
//! `M eta' = B_i^T A u + source`, `u' = -g D^-1 (B_i eta + B_e head)`.
//! Each incidence row is -1 at its tail and +1 at its head. Coefficients and
//! the physical energy metric are immutable; this is not the nonlinear
//! layered momentum law. There is no advection, friction, density feedback,
//! water limiter, scalar update, clock controller or `Block` mutation here.
//!
//! The SPD midpoint system is solved by bounded Jacobi-preconditioned CG.
//! Success requires a freshly recomputed backward residual in the ORIGINAL
//! matrix, finite diagnostics, and positive endpoint depth. Exhaustion returns
//! a refusal, never a partly converged state. No factor or mutable cache is kept.

use std::fmt;

/// Hard allocation bound for internal storage owners.
pub const MAX_INTERNAL_NODES: usize = 4096;
/// Hard allocation bound for external prescribed-head owners.
pub const MAX_EXTERNAL_NODES: usize = 4096;
/// Hard allocation bound for oriented faces.
pub const MAX_FACES: usize = 32768;
/// Hard iteration bound, independent of a caller's requested accuracy.
pub const MAX_SOLVER_ITERATIONS: usize = 4096;

/// Frozen geometry and linearized pressure coefficients, all in SI units.
#[derive(Clone, Debug, PartialEq)]
pub struct Coefficients {
    /// Internal storage derivatives dV/deta, m².
    pub storage: Vec<f64>,
    /// Reference cross-sectional face areas, m²; never recomputed from state.
    pub area: Vec<f64>,
    /// Face pressure distances, m.
    pub distance: Vec<f64>,
    /// Positive reference depths at internal owners, m.
    pub depth: Vec<f64>,
    /// Tail/head node IDs; internal nodes precede the external nodes.
    pub edges: Vec<[usize; 2]>,
    /// Number of prescribed-head external nodes.
    pub external_nodes: usize,
    /// Positive gravitational acceleration, m/s².
    pub gravity: f64,
}

/// Internal level deviations and oriented face momentum velocities.
#[derive(Clone, Debug, PartialEq)]
pub struct State {
    /// Level deviations from the coefficients' fixed reference, m.
    pub eta: Vec<f64>,
    /// Tail-to-head face velocities, m/s.
    pub velocity: Vec<f64>,
}

/// Bounded solver controls; the tolerance is dimensionless backward error.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct SolverOptions {
    /// Maximum CG iterations, in 1..=`MAX_SOLVER_ITERATIONS`.
    pub max_iterations: usize,
    /// Required `||A x-b||inf / (||A||inf ||x||inf + ||b||inf)`.
    pub backward_tolerance: f64,
}

impl Default for SolverOptions {
    fn default() -> Self {
        Self {
            max_iterations: 1024,
            backward_tolerance: 1e-15,
        }
    }
}

/// Named refusals distinguish endpoint dryness from non-refinable input/solve failures.
#[derive(Clone, Debug, PartialEq)]
pub enum Refusal {
    /// Invalid or unsupported fixed geometry, including hard size limits.
    InvalidCoefficients(&'static str),
    /// Invalid state shape, forcing, duration or solver options.
    InvalidInput(&'static str),
    /// A trial cannot start from a dry or nonfinite physical depth.
    DryInitialState { cell: usize, depth: f64 },
    /// The unconstrained trial endpoint is dry; no clipping is performed.
    NonPositiveDepth { cell: usize, depth: f64 },
    /// Overflow, underflow that defeats the solve, or invalid SPD arithmetic.
    NumericalBreakdown(&'static str),
    /// Iteration allowance exhausted; no endpoint or transfers are accepted.
    SolverDidNotConverge {
        iterations: usize,
        backward_error: f64,
    },
}

impl fmt::Display for Refusal {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "midpoint trial refused: {self:?}")
    }
}
impl std::error::Error for Refusal {}

/// A successful PRIVATE trial. Its caller alone decides whether to commit it.
#[derive(Clone, Debug, PartialEq)]
pub struct Trial {
    /// Candidate endpoint; still subject to a caller's gross-donor checks.
    pub state: State,
    /// One signed integrated face water amount, positive tail to head, m³.
    pub face_amount: Vec<f64>,
    /// Prescribed source water added to each internal owner, m³.
    pub source_amount: Vec<f64>,
    /// External OWNER gain `B_e^T face_amount`, m³; opposite internal exchange.
    pub external_amount: Vec<f64>,
    /// Solved midpoint levels, m.
    pub midpoint_eta: Vec<f64>,
    /// `-g head dot external_amount`, energy divided by density, m⁵/s².
    pub boundary_work: f64,
    /// `g midpoint_eta dot source_amount`, m⁵/s².
    pub source_work: f64,
    /// Initial quadratic energy divided by density, m⁵/s².
    pub energy_before: f64,
    /// Endpoint quadratic energy divided by density, m⁵/s².
    pub energy_after: f64,
    /// True original-matrix normalized infinity backward residual.
    pub backward_error: f64,
    /// Maximum absolute owner continuity residual, m³.
    pub water_residual: f64,
    /// Maximum absolute face momentum residual, m/s.
    pub momentum_residual: f64,
    /// Performed CG iterations (zero for an already solved initial guess).
    pub iterations: usize,
}

/// Validated immutable graph, with O(nodes + faces) storage and per-iteration cost.
#[derive(Clone, Debug, PartialEq)]
pub struct Graph {
    coefficients: Coefficients,
    conductance: Vec<f64>,
}

struct System {
    weights: Vec<f64>,
    diagonal: Vec<f64>,
    rhs: Vec<f64>,
    norm: f64,
}

struct Solved {
    middle: Vec<f64>,
    iterations: usize,
    backward_error: f64,
}

fn finite_positive(values: &[f64]) -> bool {
    values.iter().all(|x| x.is_finite() && *x > 0.0)
}

fn infinity_norm(values: &[f64]) -> f64 {
    values.iter().fold(0.0_f64, |a, x| a.max(x.abs()))
}

fn finite(values: &[f64], message: &'static str) -> Result<(), Refusal> {
    if values.iter().all(|x| x.is_finite()) {
        Ok(())
    } else {
        Err(Refusal::NumericalBreakdown(message))
    }
}

fn dot(a: &[f64], b: &[f64]) -> Result<f64, Refusal> {
    let value: f64 = a.iter().zip(b).map(|(x, y)| x * y).sum();
    if value.is_finite() {
        Ok(value)
    } else {
        Err(Refusal::NumericalBreakdown("dot product"))
    }
}

impl Graph {
    /// Validate and own fixed coefficients; disconnected components are allowed.
    ///
    /// # Errors
    /// Refuses zero storage owners, invalid dimensions/endpoints, nonpositive or
    /// nonfinite coefficients, external-only faces, and bounded-size violations.
    pub fn new(coefficients: Coefficients) -> Result<Self, Refusal> {
        let c = &coefficients;
        let n = c.storage.len();
        let faces = c.area.len();
        if n == 0
            || n > MAX_INTERNAL_NODES
            || faces > MAX_FACES
            || c.external_nodes > MAX_EXTERNAL_NODES
        {
            return Err(Refusal::InvalidCoefficients("graph size"));
        }
        if c.depth.len() != n || c.distance.len() != faces || c.edges.len() != faces {
            return Err(Refusal::InvalidCoefficients("coefficient dimensions"));
        }
        if !finite_positive(&c.storage)
            || !finite_positive(&c.area)
            || !finite_positive(&c.distance)
            || !finite_positive(&c.depth)
            || !c.gravity.is_finite()
            || c.gravity <= 0.0
        {
            return Err(Refusal::InvalidCoefficients(
                "finite positive coefficients required",
            ));
        }
        if c.edges.iter().any(|[a, b]| {
            a == b
                || *a >= n + c.external_nodes
                || *b >= n + c.external_nodes
                || (*a >= n && *b >= n)
        }) {
            return Err(Refusal::InvalidCoefficients("face endpoints"));
        }
        let conductance: Vec<f64> = c.area.iter().zip(&c.distance).map(|(a, d)| a / d).collect();
        if !finite_positive(&conductance)
            || c.area
                .iter()
                .zip(&c.distance)
                .any(|(a, d)| !(a * d).is_finite() || a * d <= 0.0)
            || c.storage
                .iter()
                .any(|m| !(m * c.gravity).is_finite() || m * c.gravity <= 0.0)
        {
            return Err(Refusal::InvalidCoefficients(
                "coefficient products or ratios",
            ));
        }
        Ok(Self {
            coefficients,
            conductance,
        })
    }

    /// Immutable coefficients, including the fixed norm weights.
    #[must_use]
    pub fn coefficients(&self) -> &Coefficients {
        &self.coefficients
    }

    fn state_shape(&self, state: &State) -> Result<(), Refusal> {
        if state.eta.len() != self.coefficients.storage.len()
            || state.velocity.len() != self.coefficients.area.len()
            || state
                .eta
                .iter()
                .chain(&state.velocity)
                .any(|x| !x.is_finite())
        {
            return Err(Refusal::InvalidInput("state dimensions or finiteness"));
        }
        Ok(())
    }

    /// Fixed quadratic energy divided by density; accepts error/difference states.
    ///
    /// # Errors
    /// Refuses wrong shapes, nonfinite states, or overflowing energy arithmetic.
    pub fn energy(&self, state: &State) -> Result<f64, Refusal> {
        self.state_shape(state)?;
        let c = &self.coefficients;
        let potential: f64 = c
            .storage
            .iter()
            .zip(&state.eta)
            .map(|(m, e)| c.gravity * m * e * e)
            .sum();
        let kinetic: f64 = c
            .area
            .iter()
            .zip(&c.distance)
            .zip(&state.velocity)
            .map(|((a, d), u)| a * d * u * u)
            .sum();
        // Keep the declared energy arithmetic and its overflow refusal. This
        // is a quadratic-energy sum, not an overflow-avoiding midpoint.
        #[allow(clippy::manual_midpoint)]
        let value = 0.5 * (potential + kinetic);
        if value.is_finite() {
            Ok(value)
        } else {
            Err(Refusal::NumericalBreakdown("energy"))
        }
    }

    /// `sqrt(g sum(M eta²) + sum(A D u²))` in the frozen physical metric.
    ///
    /// # Errors
    /// Uses the same shape, finiteness and arithmetic checks as [`Self::energy`].
    pub fn norm(&self, state: &State) -> Result<f64, Refusal> {
        Ok(self.energy(state)?.sqrt() * 2.0_f64.sqrt())
    }

    /// Solve one fixed-coefficient midpoint trial without mutating any input.
    ///
    /// `boundary` holds external node heads AT THIS STEP'S MIDPOINT, measured
    /// from the same reference as eta. `source` is the internal midpoint water
    /// source in m³/s (positive into storage), not a velocity or level tendency.
    /// A positive final depth does not certify gross outgoing donor feasibility;
    /// the adapter must check that separately before any scalar/water commit.
    ///
    /// # Errors
    /// Refuses invalid input, dry initial/endpoint depth, solver exhaustion or
    /// arithmetic breakdown. Refusal returns no accepted water/work/state.
    pub fn midpoint(
        &self,
        state: &State,
        h: f64,
        boundary: &[f64],
        source: &[f64],
        options: SolverOptions,
    ) -> Result<Trial, Refusal> {
        self.state_shape(state)?;
        let c = &self.coefficients;
        if !h.is_finite()
            || h <= 0.0
            || boundary.len() != c.external_nodes
            || source.len() != c.storage.len()
            || boundary.iter().chain(source).any(|x| !x.is_finite())
        {
            return Err(Refusal::InvalidInput("duration or midpoint forcing"));
        }
        if options.max_iterations == 0
            || options.max_iterations > MAX_SOLVER_ITERATIONS
            || !options.backward_tolerance.is_finite()
            || options.backward_tolerance <= 0.0
            || options.backward_tolerance > 1e-6
        {
            return Err(Refusal::InvalidInput("solver options"));
        }
        for (cell, (depth, eta)) in c.depth.iter().zip(&state.eta).enumerate() {
            let depth = depth + eta;
            if !depth.is_finite() || depth <= 0.0 {
                return Err(Refusal::DryInitialState { cell, depth });
            }
        }
        let system = self.system(state, h, boundary, source)?;
        let solved = self.solve(&system, &state.eta, options)?;
        self.finish(state, h, boundary, source, solved)
    }

    fn boundary_gradient(&self, edge: [usize; 2], boundary: &[f64]) -> f64 {
        let n = self.coefficients.storage.len();
        let at = |node| if node < n { 0.0 } else { boundary[node - n] };
        at(edge[1]) - at(edge[0])
    }

    fn system(
        &self,
        state: &State,
        h: f64,
        boundary: &[f64],
        source: &[f64],
    ) -> Result<System, Refusal> {
        let c = &self.coefficients;
        let n = c.storage.len();
        let alpha = (h * 0.5) * (h * 0.5) * c.gravity;
        if !alpha.is_finite() {
            return Err(Refusal::NumericalBreakdown("step coefficient"));
        }
        let weights: Vec<f64> = self.conductance.iter().map(|k| alpha * k).collect();
        let mut diagonal = c.storage.clone();
        let mut row_norm = c.storage.clone();
        let mut rhs: Vec<f64> = c
            .storage
            .iter()
            .zip(&state.eta)
            .zip(source)
            .map(|((m, eta), s)| m * eta + h * 0.5 * s)
            .collect();
        for (face, &[tail, head]) in c.edges.iter().enumerate() {
            let k = weights[face];
            let value = h * 0.5 * c.area[face] * state.velocity[face]
                - k * self.boundary_gradient([tail, head], boundary);
            for (node, sign) in [(tail, -1.0), (head, 1.0)] {
                if node < n {
                    diagonal[node] += k;
                    row_norm[node] += k * if tail < n && head < n { 2.0 } else { 1.0 };
                    rhs[node] += sign * value;
                }
            }
        }
        finite(&weights, "system weights")?;
        finite(&diagonal, "system diagonal")?;
        finite(&row_norm, "system norm")?;
        finite(&rhs, "system right hand side")?;
        Ok(System {
            weights,
            diagonal,
            rhs,
            norm: infinity_norm(&row_norm),
        })
    }

    fn apply(&self, system: &System, x: &[f64]) -> Result<Vec<f64>, Refusal> {
        let n = x.len();
        let mut result: Vec<f64> = self
            .coefficients
            .storage
            .iter()
            .zip(x)
            .map(|(m, v)| m * v)
            .collect();
        for (face, &[tail, head]) in self.coefficients.edges.iter().enumerate() {
            let at = |node| if node < n { x[node] } else { 0.0 };
            let value = system.weights[face] * (at(head) - at(tail));
            if tail < n {
                result[tail] -= value;
            }
            if head < n {
                result[head] += value;
            }
        }
        finite(&result, "matrix application")?;
        Ok(result)
    }

    fn residual(&self, system: &System, x: &[f64]) -> Result<(Vec<f64>, f64), Refusal> {
        let ax = self.apply(system, x)?;
        let r: Vec<f64> = system.rhs.iter().zip(ax).map(|(b, a)| b - a).collect();
        finite(&r, "true residual")?;
        let denominator = system.norm * infinity_norm(x) + infinity_norm(&system.rhs);
        if !denominator.is_finite() {
            return Err(Refusal::NumericalBreakdown("backward residual scale"));
        }
        let backward = infinity_norm(&r) / denominator.max(f64::MIN_POSITIVE);
        Ok((r, backward))
    }

    fn solve(
        &self,
        system: &System,
        initial: &[f64],
        options: SolverOptions,
    ) -> Result<Solved, Refusal> {
        let mut x = initial.to_vec();
        let (mut r, mut backward_error) = self.residual(system, &x)?;
        if backward_error <= options.backward_tolerance {
            return Ok(Solved {
                middle: x,
                iterations: 0,
                backward_error,
            });
        }
        let mut z: Vec<f64> = r.iter().zip(&system.diagonal).map(|(r, d)| r / d).collect();
        finite(&z, "preconditioned residual")?;
        let mut p = z.clone();
        let mut rz = dot(&r, &z)?;
        for iterations in 1..=options.max_iterations {
            if rz <= 0.0 {
                return Err(Refusal::NumericalBreakdown("nonpositive residual product"));
            }
            let ap = self.apply(system, &p)?;
            let curvature = dot(&p, &ap)?;
            if curvature <= 0.0 {
                return Err(Refusal::NumericalBreakdown("nonpositive CG curvature"));
            }
            let step = rz / curvature;
            if !step.is_finite() {
                return Err(Refusal::NumericalBreakdown("CG step"));
            }
            for (value, direction) in x.iter_mut().zip(&p) {
                *value += step * direction;
            }
            finite(&x, "CG iterate")?;
            // Never trust a recursively accumulated residual for acceptance.
            (r, backward_error) = self.residual(system, &x)?;
            if backward_error <= options.backward_tolerance {
                return Ok(Solved {
                    middle: x,
                    iterations,
                    backward_error,
                });
            }
            for ((value, residual), diagonal) in z.iter_mut().zip(&r).zip(&system.diagonal) {
                *value = residual / diagonal;
            }
            finite(&z, "preconditioned residual")?;
            let next_rz = dot(&r, &z)?;
            let beta = next_rz / rz;
            if !beta.is_finite() {
                return Err(Refusal::NumericalBreakdown("CG direction coefficient"));
            }
            for (direction, value) in p.iter_mut().zip(&z) {
                *direction = value + beta * *direction;
            }
            finite(&p, "CG direction")?;
            rz = next_rz;
        }
        Err(Refusal::SolverDidNotConverge {
            iterations: options.max_iterations,
            backward_error,
        })
    }

    fn finish(
        &self,
        old: &State,
        h: f64,
        boundary: &[f64],
        source: &[f64],
        solved: Solved,
    ) -> Result<Trial, Refusal> {
        let c = &self.coefficients;
        let n = c.storage.len();
        let eta: Vec<f64> = solved
            .middle
            .iter()
            .zip(&old.eta)
            .map(|(mid, eta)| 2.0 * mid - eta)
            .collect();
        finite(&eta, "endpoint level")?;
        for (cell, (d, eta)) in c.depth.iter().zip(&eta).enumerate() {
            let depth = d + eta;
            if !depth.is_finite() {
                return Err(Refusal::NumericalBreakdown("endpoint depth"));
            }
            if depth <= 0.0 {
                return Err(Refusal::NonPositiveDepth { cell, depth });
            }
        }
        let source_amount: Vec<f64> = source.iter().map(|s| h * s).collect();
        let mut continuity = source_amount.clone();
        let mut external_amount = vec![0.0; c.external_nodes];
        let mut velocity = Vec::with_capacity(c.area.len());
        let mut face_amount = Vec::with_capacity(c.area.len());
        let mut momentum_residual = 0.0_f64;
        for (face, &[tail, head]) in c.edges.iter().enumerate() {
            let level = |node| {
                if node < n {
                    solved.middle[node]
                } else {
                    boundary[node - n]
                }
            };
            let pressure = h * c.gravity / c.distance[face] * (level(head) - level(tail));
            let u = old.velocity[face] - pressure;
            let amount = h * c.area[face] * (old.velocity[face] + u) * 0.5;
            if !pressure.is_finite() || !u.is_finite() || !amount.is_finite() {
                return Err(Refusal::NumericalBreakdown("face momentum or amount"));
            }
            momentum_residual = momentum_residual.max((u - old.velocity[face] + pressure).abs());
            velocity.push(u);
            face_amount.push(amount);
            for (node, sign) in [(tail, -1.0), (head, 1.0)] {
                if node < n {
                    continuity[node] += sign * amount;
                } else {
                    external_amount[node - n] += sign * amount;
                }
            }
        }
        finite(&source_amount, "source water")?;
        finite(&continuity, "owner water")?;
        finite(&external_amount, "external owner water")?;
        let residuals: Vec<f64> = c
            .storage
            .iter()
            .zip(eta.iter().zip(&old.eta))
            .zip(continuity)
            .map(|((m, (new, old)), amount)| m * (new - old) - amount)
            .collect();
        finite(&residuals, "water residual")?;
        let boundary_work = -c.gravity * dot(boundary, &external_amount)?;
        let source_work = c.gravity * dot(&solved.middle, &source_amount)?;
        finite(
            &[boundary_work, source_work, momentum_residual],
            "work or momentum residual",
        )?;
        let state = State { eta, velocity };
        Ok(Trial {
            energy_before: self.energy(old)?,
            energy_after: self.energy(&state)?,
            state,
            face_amount,
            source_amount,
            external_amount,
            midpoint_eta: solved.middle,
            boundary_work,
            source_work,
            backward_error: solved.backward_error,
            water_residual: infinity_norm(&residuals),
            momentum_residual,
            iterations: solved.iterations,
        })
    }
}

#[cfg(test)]
#[path = "barotropic_midpoint_tests.rs"]
mod tests;
