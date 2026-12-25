//! Opt-in local deterministic advection research. The outer stochastic step is
//! unchanged. Unsupported physical boundary/depth events remain explicit.

use super::{MeshPlace, MeshTracer, Now, MIN_DEPTH};

const MAX_LEVEL: u32 = 12;
const MAX_TRIALS: u64 = 4096;

/// Cumulative diagnostic work and fallbacks for opt-in mean-view advection.
/// Counts refer to attempted outer parcel steps, not independent observations.
#[derive(Debug, Clone, Copy, Default)]
pub struct AdvectionDiagnostics {
    pub attempted: u64,
    pub completed: u64,
    pub boundary_fallback: u64,
    pub dry_fallback: u64,
    pub missing_field_fallback: u64,
    pub exhausted_fallback: u64,
    pub trials: u64,
    pub rejected: u64,
    pub accepted_intervals: u64,
    pub time_splits: u64,
    pub triangle_changes: u64,
    pub max_accepted_error_ratio: f64,
}

#[cfg(test)]
mod tests;

#[derive(Debug, Clone, Copy)]
enum Unsupported {
    Boundary,
    Dry,
    Missing,
    Exhausted,
}

impl AdvectionDiagnostics {
    fn add(&mut self, other: Self) {
        self.attempted += other.attempted;
        self.completed += other.completed;
        self.boundary_fallback += other.boundary_fallback;
        self.dry_fallback += other.dry_fallback;
        self.missing_field_fallback += other.missing_field_fallback;
        self.exhausted_fallback += other.exhausted_fallback;
        self.trials += other.trials;
        self.rejected += other.rejected;
        self.accepted_intervals += other.accepted_intervals;
        self.time_splits += other.time_splits;
        self.triangle_changes += other.triangle_changes;
        self.max_accepted_error_ratio = self
            .max_accepted_error_ratio
            .max(other.max_accepted_error_ratio);
    }

    fn fallback(&mut self, reason: Unsupported) {
        match reason {
            Unsupported::Boundary => self.boundary_fallback += 1,
            Unsupported::Dry => self.dry_fallback += 1,
            Unsupported::Missing => self.missing_field_fallback += 1,
            Unsupported::Exhausted => self.exhausted_fallback += 1,
        }
    }
}

impl MeshTracer {
    /// Opt in to experimental forward mean-view, nonfloating advection.
    /// The positive budget is metres per 60 seconds, distributed over substeps.
    /// `None` restores the unchanged production stepping path. This is a local
    /// error estimator, not a bound on a whole trajectory's error.
    ///
    /// # Panics
    /// If a supplied tolerance is nonfinite or nonpositive.
    pub fn set_advection_tolerance(&mut self, tolerance: Option<f64>) {
        assert!(tolerance.is_none_or(|x| x.is_finite() && x > 0.0));
        self.advection_tolerance = tolerance;
    }

    #[must_use]
    pub fn advection_diagnostics(&self) -> AdvectionDiagnostics {
        self.advection_diagnostics
    }

    pub(super) fn advance_adaptive(
        &mut self,
        place: MeshPlace,
        dt: f64,
        now: &Now,
        k: f64,
        end: f64,
    ) -> MeshPlace {
        let mut stats = AdvectionDiagnostics {
            attempted: 1,
            ..AdvectionDiagnostics::default()
        };
        let tolerance = self.advection_tolerance.expect("opt-in advection");
        let displacement =
            match self.adaptive_displacement(place, end - dt, dt, tolerance, &mut stats) {
                Ok(delta) => {
                    stats.completed = 1;
                    Some(delta)
                }
                Err(reason) => {
                    stats.fallback(reason);
                    None
                }
            };
        self.advection_diagnostics.add(stats);
        // Keep the original start-position diffusion coefficients, RNG draw and
        // final combined walk. Trials above never mutate parcel state or RNG.
        self.advance_floating(place, dt, now, Some(k), end, None, &mut None, displacement)
    }

    fn local_velocity(&self, place: MeshPlace, time: f64) -> Result<(f64, f64), Unsupported> {
        let MeshPlace::In(t, x, y) = place else {
            return Err(Unsupported::Boundary);
        };
        if !self.fields.covered(time) {
            return Err(Unsupported::Missing);
        }
        let nodes = self.topo.tri[t];
        let weights = self.bary(t, x, y);
        let [us, vs, levels] = self
            .fields
            .values_at_nodes(time, ["u", "v", "level"], nodes)
            .ok_or(Unsupported::Missing)?;
        let mut u = 0.0;
        let mut v = 0.0;
        let mut h = 0.0;
        for j in 0..3 {
            let n = nodes[j];
            if !us[j].is_finite() || !vs[j].is_finite() || !levels[j].is_finite() {
                return Err(Unsupported::Missing);
            }
            u += weights[j] * us[j];
            v += weights[j] * vs[j];
            h += weights[j] * (self.topo.depth[n] + levels[j]);
        }
        if !h.is_finite() {
            return Err(Unsupported::Missing);
        }
        if h < MIN_DEPTH {
            return Err(Unsupported::Dry);
        }
        if self.fields.has("transport_psi_hi") {
            let psi = self
                .fields
                .transport_at_nodes(time, nodes)
                .ok_or(Unsupported::Missing)?;
            let (pb, pc) = (psi[1] - psi[0], psi[2] - psi[0]);
            let (xb, xc) = (
                self.topo.x[nodes[1]] - self.topo.x[nodes[0]],
                self.topo.x[nodes[2]] - self.topo.x[nodes[0]],
            );
            let (yb, yc) = (
                self.topo.y[nodes[1]] - self.topo.y[nodes[0]],
                self.topo.y[nodes[2]] - self.topo.y[nodes[0]],
            );
            u += (xb * pc - xc * pb) / self.area2[t] / h;
            v += (yb * pc - yc * pb) / self.area2[t] / h;
        }
        if u.is_finite() && v.is_finite() {
            Ok((u, v))
        } else {
            Err(Unsupported::Missing)
        }
    }

    fn supported_triangle(&self, triangle: usize, start: f64, end: f64) -> Result<(), Unsupported> {
        for time in [start, end] {
            if !self.fields.covered(time) {
                return Err(Unsupported::Missing);
            }
            let nodes = self.topo.tri[triangle];
            let [u, v, level] = self
                .fields
                .values_at_nodes(time, ["u", "v", "level"], nodes)
                .ok_or(Unsupported::Missing)?;
            for (j, node) in nodes.into_iter().enumerate() {
                if !u[j].is_finite() || !v[j].is_finite() || !level[j].is_finite() {
                    return Err(Unsupported::Missing);
                }
                let depth = self.topo.depth[node] + level[j];
                if !depth.is_finite() {
                    return Err(Unsupported::Missing);
                }
                // Linear nodal depth at both time endpoints certifies wetness
                // over the whole crossed cell/time interval, conservatively.
                if depth < MIN_DEPTH {
                    return Err(Unsupported::Dry);
                }
            }
        }
        if self.fields.has("transport_psi_hi") {
            for time in [start, f64::midpoint(start, end), end] {
                let psi = self
                    .fields
                    .transport_at_nodes(time, self.topo.tri[triangle])
                    .ok_or(Unsupported::Missing)?;
                if psi.iter().any(|v| !v.is_finite()) {
                    return Err(Unsupported::Missing);
                }
            }
        }
        Ok(())
    }

    fn interior_walk(
        &self,
        place: MeshPlace,
        dx: f64,
        dy: f64,
        start: f64,
        end: f64,
    ) -> Result<MeshPlace, Unsupported> {
        let MeshPlace::In(t, x, y) = place else {
            return Err(Unsupported::Boundary);
        };
        let mut hit = None;
        let mut unsupported = None;
        let next = self
            .walk_hit_checked(t, x, y, dx, dy, end, &mut hit, |triangle| {
                if let Err(reason) = self.supported_triangle(triangle, start, end) {
                    unsupported = Some(reason);
                    false
                } else {
                    true
                }
            })
            .map_err(|()| unsupported.expect("checked triangle rejection"))?;
        if hit.is_some() || !matches!(next, MeshPlace::In(..)) {
            Err(Unsupported::Boundary)
        } else {
            let MeshPlace::In(_, nx, ny) = next else {
                unreachable!()
            };
            let roundoff = 64.0 * f64::EPSILON * (x.abs() + y.abs() + dx.abs() + dy.abs()).max(1.0);
            if (nx - (x + dx)).hypot(ny - (y + dy)) > roundoff {
                return Err(Unsupported::Exhausted);
            }
            Ok(next)
        }
    }

    fn local_midpoint(
        &self,
        place: MeshPlace,
        start: f64,
        dt: f64,
    ) -> Result<MeshPlace, Unsupported> {
        let (u, v) = self.local_velocity(place, start)?;
        let half =
            self.interior_walk(place, u * dt / 2.0, v * dt / 2.0, start, start + dt / 2.0)?;
        let (u, v) = self.local_velocity(half, start + dt / 2.0)?;
        let next = self.interior_walk(place, u * dt, v * dt, start, start + dt)?;
        self.local_velocity(next, start + dt)?; // expose dry endpoints as unsupported
        Ok(next)
    }

    #[allow(clippy::too_many_arguments)]
    fn refine_advection(
        &self,
        place: MeshPlace,
        start: f64,
        dt: f64,
        tolerance: f64,
        level: u32,
        stats: &mut AdvectionDiagnostics,
    ) -> Result<MeshPlace, Unsupported> {
        if stats.trials >= MAX_TRIALS || start + dt / 2.0 <= start {
            return Err(Unsupported::Exhausted);
        }
        stats.trials += 1;
        let coarse = self.local_midpoint(place, start, dt)?;
        let half = self.local_midpoint(place, start, dt / 2.0)?;
        let fine = self.local_midpoint(half, start + dt / 2.0, dt / 2.0)?;
        let (MeshPlace::In(_, cx, cy), MeshPlace::In(ft, fx, fy)) = (coarse, fine) else {
            unreachable!()
        };
        let error = (fx - cx).hypot(fy - cy) / 3.0;
        let budget = tolerance * dt / 60.0;
        if error <= budget {
            stats.accepted_intervals += 1;
            stats.max_accepted_error_ratio = stats.max_accepted_error_ratio.max(error / budget);
            if let MeshPlace::In(t, _, _) = place {
                stats.triangle_changes += u64::from(t != ft);
            }
            return Ok(fine);
        }
        stats.rejected += 1;
        if level >= MAX_LEVEL {
            return Err(Unsupported::Exhausted);
        }
        let half = self.refine_advection(place, start, dt / 2.0, tolerance, level + 1, stats)?;
        self.refine_advection(
            half,
            start + dt / 2.0,
            dt / 2.0,
            tolerance,
            level + 1,
            stats,
        )
    }

    fn adaptive_displacement(
        &self,
        place: MeshPlace,
        start: f64,
        dt: f64,
        tolerance: f64,
        stats: &mut AdvectionDiagnostics,
    ) -> Result<(f64, f64), Unsupported> {
        let MeshPlace::In(_, x, y) = place else {
            return Err(Unsupported::Boundary);
        };
        if dt <= 0.0 {
            return Ok((0.0, 0.0));
        }
        let mut now = start;
        let end = start + dt;
        let mut position = place;
        while now < end {
            let next = self.fields.next_knot(now).unwrap_or(end).min(end);
            if next <= now {
                return Err(Unsupported::Exhausted);
            }
            position = self.refine_advection(position, now, next - now, tolerance, 0, stats)?;
            if next < end {
                stats.time_splits += 1;
            }
            now = next;
        }
        let MeshPlace::In(_, nx, ny) = position else {
            unreachable!()
        };
        let delta = (nx - x, ny - y);
        // The final original diffusion+advection chord must not replace a curved
        // interior path with an unsupported deterministic shoreline crossing.
        // The net chord may cross cells that the curved path did not. Check its
        // depth support at every forcing knot, not just its endpoint times.
        let mut interval = start;
        while interval < end {
            let next = self.fields.next_knot(interval).unwrap_or(end).min(end);
            self.interior_walk(place, delta.0, delta.1, interval, next)?;
            interval = next;
        }
        Ok(delta)
    }
}
