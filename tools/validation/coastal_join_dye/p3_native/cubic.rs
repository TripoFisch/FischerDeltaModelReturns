//! Research-only cubic transport. Copied into an isolated native checkout.
//! The global layout is vertices, two canonical-edge Bernstein controls, then
//! cell B111 controls. Sampling uses quadratic curl(psi)/actual point depth.

use super::{MeshTopology, MeshTracer, MIN_DEPTH};
use crate::series::Series;
use fdmr_format::{Encoding, FieldFile, FormatError};
use std::collections::{BTreeMap, BTreeSet};

const NAMES: [&str; 4] = [
    "cubic_psi_hi",
    "cubic_psi_lo",
    "cubic_bubble_hi",
    "cubic_bubble_lo",
];
pub(super) type Snapshot = Vec<[[f64; 2]; 6]>;

pub(super) struct CubicTransport {
    values: Series,
    dofs: Vec<[usize; 10]>,
    gradient: Vec<[[f64; 2]; 3]>,
    count: usize,
}

fn invalid(message: &str) -> FormatError {
    FormatError::Invalid(message.into())
}

impl CubicTransport {
    fn new(topo: &MeshTopology) -> Self {
        let mut edges = BTreeSet::new();
        for &[a, b, c] in &topo.tri {
            for (a, b) in [(a, b), (b, c), (c, a)] {
                edges.insert((a.min(b), a.max(b)));
            }
        }
        let edges: BTreeMap<_, _> = edges.into_iter().enumerate().map(|(i, e)| (e, i)).collect();
        let n = topo.x.len();
        let count = n + 2 * edges.len() + topo.tri.len();
        let mut dofs = Vec::with_capacity(topo.tri.len());
        let mut gradient = Vec::with_capacity(topo.tri.len());
        for (cell, &[a, b, c]) in topo.tri.iter().enumerate() {
            let mut local = [a, b, c, 0, 0, 0, 0, 0, 0, n + 2 * edges.len() + cell];
            for (k, (a, b)) in [(a, b), (b, c), (c, a)].into_iter().enumerate() {
                let first = n + 2 * edges[&(a.min(b), a.max(b))];
                let pair = if a < b {
                    [first, first + 1]
                } else {
                    [first + 1, first]
                };
                local[3 + 2 * k..5 + 2 * k].copy_from_slice(&pair);
            }
            let (xb, xc) = (topo.x[b] - topo.x[a], topo.x[c] - topo.x[a]);
            let (yb, yc) = (topo.y[b] - topo.y[a], topo.y[c] - topo.y[a]);
            let determinant = xb * yc - xc * yb;
            let (g1, g2) = (
                [yc / determinant, -xc / determinant],
                [-yb / determinant, xb / determinant],
            );
            gradient.push([[-g1[0] - g2[0], -g1[1] - g2[1]], g1, g2]);
            dofs.push(local);
        }
        Self {
            values: Series::default(),
            dofs,
            gradient,
            count,
        }
    }

    fn validate(file: &FieldFile, count: usize) -> Result<(), FormatError> {
        if file.elements as usize != count
            || file.dims != 2
            || file.layers != 1
            || file.steps == 0
            || file.step_s != 3600
            || file.fields.len() != 4
        {
            return Err(invalid(
                "cubic transport arity, schema or hourly clock mismatch",
            ));
        }
        for name in NAMES {
            let field = file
                .field(name)
                .ok_or_else(|| invalid("incomplete cubic transport fields"))?;
            if field.encoding != Encoding::F32
                || field.unit != "m3/s"
                || field.values.iter().any(|x| !x.is_finite())
            {
                return Err(invalid(
                    "cubic transport requires finite unquantized m3/s values",
                ));
            }
        }
        Ok(())
    }

    fn insert(&mut self, mut file: FieldFile) -> Result<(), FormatError> {
        Self::validate(&file, self.count)?;
        self.values.check_transport_clock(&file)?;
        // The file is a separately typed companion, never a nodal carrier.
        // Rename only validated in-memory fields to reuse the strict temporal
        // interpolator; no format reader/writer or production contract changes.
        for field in &mut file.fields {
            field.name = field.name.replacen("cubic_", "transport_", 1);
        }
        self.values.insert_checked(file, &[], self.count)
    }

    /// Coefficients of q in the six quadratic Bernstein basis functions.
    fn controls(&self, triangle: usize, mut values: [f64; 10]) -> [[f64; 2]; 6] {
        let gauge = values[0];
        for value in &mut values {
            *value -= gauge;
        }
        // d/dlambda_i of a cubic Bernstein polynomial is three times the
        // degree-two polynomial with controls c_(alpha+e_i).
        let differentiated = [[0, 4, 7, 3, 9, 8], [3, 1, 6, 4, 5, 9], [8, 5, 2, 9, 6, 7]];
        let mut result = [[0.0; 2]; 6];
        for (j, q) in result.iter_mut().enumerate() {
            for (i, controls) in differentiated.iter().enumerate() {
                let value = 3.0 * values[controls[j]];
                q[0] += value * self.gradient[triangle][i][1];
                q[1] -= value * self.gradient[triangle][i][0];
            }
        }
        result
    }

    pub(super) fn snapshot(&self, time: f64) -> Option<Snapshot> {
        let values = self.values.transport_at(time)?;
        Some(
            self.dofs
                .iter()
                .enumerate()
                .map(|(cell, nodes)| self.controls(cell, nodes.map(|n| values[n])))
                .collect(),
        )
    }

    pub(super) fn sample(&self, time: f64, triangle: usize, weights: [f64; 3]) -> Option<[f64; 2]> {
        let nodes = *self.dofs.get(triangle)?;
        let values = self.values.transport_at_indices(time, nodes)?;
        Some(at(&self.controls(triangle, values), weights))
    }

    pub(super) fn supported(&self, triangle: usize, time: f64) -> bool {
        self.dofs.get(triangle).is_some_and(|&nodes| {
            self.values
                .transport_at_indices(time, nodes)
                .is_some_and(|v| v.iter().all(|x| x.is_finite()))
        })
    }

    pub(super) fn forget_before(&mut self, time: f64) {
        self.values.forget_before(time);
    }
}

pub(super) fn at(q: &[[f64; 2]; 6], [a, b, c]: [f64; 3]) -> [f64; 2] {
    let basis = [a * a, b * b, c * c, 2.0 * a * b, 2.0 * b * c, 2.0 * c * a];
    let mut value = [0.0; 2];
    for (q, weight) in q.iter().zip(basis) {
        value[0] += weight * q[0];
        value[1] += weight * q[1];
    }
    value
}

impl MeshTracer {
    /// Read-only research queries through exactly the particle point sampler.
    /// Preparing one condition snapshot avoids a full-mesh allocation per point.
    pub fn research_sample_batch(
        &self,
        time: f64,
        view: super::View,
        points: &[(usize, [f64; 3])],
    ) -> Vec<Option<[f64; 3]>> {
        let now = self.conditions_for(time, view);
        points
            .iter()
            .map(|&(triangle, weights)| {
                if triangle >= self.topo.tri.len()
                    || weights.iter().any(|w| !w.is_finite() || *w < 0. || *w > 1.)
                    || (weights.iter().sum::<f64>() - 1.).abs() > 1e-10
                {
                    return None;
                }
                let sample = self.sample_at(now.as_ref()?, triangle, weights);
                Some([sample.u, sample.v, sample.h])
            })
            .collect()
    }

    /// Research-only companion field on cubic Bernstein DOFs, not mesh nodes.
    /// Load all base/view days first. No fallback, mixed correction or net mode.
    ///
    /// # Errors
    /// Rejects malformed coefficients, unsupported base/view fields, changing
    /// topology or clock, and a duplicate or overlapping coefficient interval.
    pub fn load_cubic_transport(&mut self, bytes: &[u8]) -> Result<(), FormatError> {
        if self.fields.is_empty() || self.fields.has("transport_psi_hi") || self.net.is_on() {
            return Err(invalid(
                "cubic transport requires uncorrected base fields and instantaneous mode",
            ));
        }
        let file = FieldFile::read_from(&mut &bytes[..])?;
        let count = self
            .cubic
            .as_ref()
            .map_or_else(|| CubicTransport::new(&self.topo).count, |c| c.count);
        CubicTransport::validate(&file, count)?;
        for row in 0..file.steps {
            let time = file.t0 as f64 + f64::from(row) * f64::from(file.step_s);
            if !self.fields.covered(time)
                || (row + 1 < file.steps
                    && !self.fields.covered(time + f64::from(file.step_s) / 2.0))
            {
                return Err(invalid("cubic transport has no supported base clock"));
            }
            for name in ["u", "v", "level"] {
                let values = self
                    .fields
                    .at(time, name)
                    .ok_or_else(|| invalid("cubic transport missing base field"))?;
                if values.iter().any(|x| !x.is_finite())
                    || (name == "level"
                        && values
                            .iter()
                            .zip(&self.topo.depth)
                            .any(|(level, depth)| depth + level < MIN_DEPTH))
                {
                    return Err(invalid(
                        "cubic transport requires finite fully wet base fields",
                    ));
                }
            }
            if !self.views.is_empty() {
                if !self.views.covered(time) {
                    return Err(invalid("cubic transport has incomplete depth views"));
                }
                for layer in 0..2 {
                    for field in ["u", "v"] {
                        let name = crate::series::layer_name(field, layer);
                        if self
                            .views
                            .at(time, &name)
                            .is_none_or(|v| v.iter().any(|x| !x.is_finite()))
                        {
                            return Err(invalid("cubic transport has missing depth-view values"));
                        }
                    }
                }
            }
        }
        if let Some(cubic) = self.cubic.as_mut() {
            cubic.insert(file)
        } else {
            let mut cubic = CubicTransport::new(&self.topo);
            cubic.insert(file)?;
            self.cubic = Some(cubic);
            Ok(())
        }
    }
}

#[cfg(test)]
mod tests;
