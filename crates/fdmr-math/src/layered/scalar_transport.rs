//! Opt-in swept-volume scalar reconstruction on an unambiguous wet channel.
//! This changes neither the accepted water nor the default donor-cell path.

use super::{Block, Column, End, H_MIN};

/// Scalar reconstruction. The limited scheme is an experimental opt-in;
/// it does not make the hydraulic or split vertical update second order.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub enum TransportScheme {
    #[default]
    DonorCell,
    LimitedLinearMinmod,
}

/// Mutually exclusive decisions per scalar donor cell-layer-step.
/// Fallback keeps the complete donor-cell partition, never just one face.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct ScalarTransportAudit {
    pub reconstructed: usize,
    pub zero_slope: usize,
    pub no_outflow: usize,
    pub dispersion_fallback: usize,
    pub port_fallback: usize,
    pub topology_fallback: usize,
    pub junction_buffer_fallback: usize,
    pub dry_fallback: usize,
    pub donor_budget_fallback: usize,
    pub invalid_partition_fallback: usize,
}

#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct TransportAudit {
    pub salt: ScalarTransportAudit,
    pub tracer: ScalarTransportAudit,
}

#[derive(Debug, Clone, Copy)]
pub(super) struct Partition {
    faces: [usize; 2],
    amounts: [f64; 2],
    pub(super) retained: f64,
}

impl Partition {
    pub(super) fn outgoing(self, face: usize) -> f64 {
        debug_assert!(self.faces.contains(&face));
        self.amounts[usize::from(face != self.faces[0])]
    }
}

pub(super) struct Reconstruction {
    pub(super) salt: Vec<Vec<Option<Partition>>>,
    pub(super) tracer: Vec<Vec<Option<Partition>>>,
}

// No global orientation is needed: swapping the two incident faces swaps
// neighbors and outgoing strips and negates the slope. Each physical face
// receives the same scalar amount. Never consult unchecked prev/next indices.
impl Block {
    fn path_ends(&self, c: usize) -> Option<[(usize, End); 2]> {
        let faces = &self.cell_faces[c];
        if faces.len() != 2 || faces[0] == faces[1] {
            return None;
        }
        let other = |fi: usize| {
            let f = &self.faces[fi];
            match (f.from == End::Cell(c), f.to == End::Cell(c)) {
                (true, false) => Some(f.to),
                (false, true) => Some(f.from),
                _ => None,
            }
        };
        let ends = [(faces[0], other(faces[0])?), (faces[1], other(faces[1])?)];
        if ends[0].1 == ends[1].1 {
            None
        } else {
            Some(ends)
        }
    }

    pub(super) fn scalar_reconstruction(
        &self,
        h: f64,
        q: &[Vec<f64>],
        cols: &[Column],
        audit: &mut TransportAudit,
    ) -> Reconstruction {
        Reconstruction {
            salt: self.reconstruct_scalar(h, q, cols, &self.salt, &mut audit.salt),
            tracer: self.reconstruct_scalar(h, q, cols, &self.tracer, &mut audit.tracer),
        }
    }

    fn reconstruct_scalar(
        &self,
        h: f64,
        q: &[Vec<f64>],
        cols: &[Column],
        mass: &[Vec<f64>],
        audit: &mut ScalarTransportAudit,
    ) -> Vec<Vec<Option<Partition>>> {
        let mut result = vec![vec![None; self.params.layers]; self.cells.len()];
        for (c, row) in result.iter_mut().enumerate() {
            for (k, item) in row.iter_mut().enumerate() {
                // Conservative first scope: a configured dispersion closure
                // selects the entire old horizontal update, even when q=0.
                if self.params.dispersion > 0.0 {
                    audit.dispersion_fallback += 1;
                    continue;
                }
                if self.cell_faces[c].iter().any(|&fi| {
                    matches!(self.faces[fi].from, End::Port(_))
                        || matches!(self.faces[fi].to, End::Port(_))
                }) {
                    audit.port_fallback += 1;
                    continue;
                }
                let Some([(lf, End::Cell(l)), (rf, End::Cell(r))]) = self.path_ends(c) else {
                    audit.topology_fallback += 1;
                    continue;
                };
                // Do not claim a 1D stencil through a neighboring junction's
                // mixed volume. Port-adjacent path neighbors remain allowed.
                if self.path_ends(l).is_none() || self.path_ends(r).is_none() {
                    audit.junction_buffer_fallback += 1;
                    continue;
                }
                let ids = [l, c, r];
                let volumes = ids.map(|i| self.area[i][k] * self.cells[i].length);
                if ids.iter().zip(volumes).any(|(&i, v)| {
                    !v.is_finite()
                        || v <= 0.0
                        || !cols[i].width[k].is_finite()
                        || self.area[i][k] < H_MIN * cols[i].width[k].max(1e-6)
                }) {
                    audit.dry_fallback += 1;
                    continue;
                }
                let outgoing = [lf, rf].map(|fi| {
                    let sign = if self.faces[fi].from == End::Cell(c) {
                        1.0
                    } else {
                        -1.0
                    };
                    (sign * (q[fi][k] * h)).max(0.0)
                });
                let inventory = ids.map(|i| mass[i][k]);
                *item = partition(volumes, inventory, outgoing, [lf, rf], audit);
            }
        }
        result
    }
}

fn minmod(a: f64, b: f64) -> f64 {
    if a > 0.0 && b > 0.0 {
        a.min(b)
    } else if a < 0.0 && b < 0.0 {
        a.max(b)
    } else {
        0.0
    }
}

fn partition(
    volume: [f64; 3],
    mass: [f64; 3],
    outgoing: [f64; 2],
    faces: [usize; 2],
    audit: &mut ScalarTransportAudit,
) -> Option<Partition> {
    let v = volume[1];
    let [left, right] = outgoing;
    let out = left + right;
    // Do not rescale accepted water or clip a scalar. Even a roundoff-only
    // overdraw selects the recorded complete low-order fallback before booking.
    if !out.is_finite() || left < 0.0 || right < 0.0 || out > v {
        audit.donor_budget_fallback += 1;
        return None;
    }
    if out == 0.0 {
        audit.no_outflow += 1;
        return None;
    }
    let concentration = [mass[0] / volume[0], mass[1] / v, mass[2] / volume[2]];
    if concentration.iter().any(|c| !c.is_finite() || *c < 0.0) {
        audit.invalid_partition_fallback += 1;
        return None;
    }
    let [cl, ci, cr] = concentration;
    let dl = (ci - cl) / f64::midpoint(volume[0], v);
    let dr = (cr - ci) / f64::midpoint(v, volume[2]);
    if !dl.is_finite() || !dr.is_finite() {
        audit.invalid_partition_fallback += 1;
        return None;
    }
    let slope = minmod(dl, dr);
    if slope == 0.0 {
        audit.zero_slope += 1;
        return None; // exact original operations, including extrema/constants
    }
    let endpoints = [ci - slope * v / 2.0, ci + slope * v / 2.0];
    let lo = cl.min(ci).min(cr);
    let hi = cl.max(ci).max(cr);
    let amounts = [
        left * (ci - slope * (v - left) / 2.0),
        right * (ci + slope * (v - right) / 2.0),
    ];
    let retained = (v - out) * (ci + slope * (left - right) / 2.0);
    // Only a partition whose positive pieces close at the existing machine
    // roundoff scale is accepted. This check never adjusts an accepted mass.
    let discrepancy = ((amounts[0] + amounts[1]) + retained - mass[1]).abs();
    if endpoints
        .iter()
        .any(|x| !x.is_finite() || *x < lo || *x > hi)
        || [amounts[0], amounts[1], retained]
            .iter()
            .any(|x| !x.is_finite() || *x < 0.0)
        || discrepancy > 64.0 * f64::EPSILON * mass[1].max(1.0)
    {
        audit.invalid_partition_fallback += 1;
        return None;
    }
    audit.reconstructed += 1;
    Some(Partition {
        faces,
        amounts,
        retained,
    })
}
