//! Opt-in swept-volume scalar reconstruction on an unambiguous wet channel.
//! This changes neither the accepted water nor the default donor-cell path.

use super::{Block, Column, End, H_MIN};

/// Scalar reconstruction. Limited schemes are opt-in; they do not make the
/// hydraulic or split vertical update second order.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub enum TransportScheme {
    #[default]
    DonorCell,
    LimitedLinearMinmod,
    /// Research candidate (#261): reserves symmetric diffusive exchange volumes
    /// `V_adv = V - (e_L + e_R)` before advective minmod reconstruction (keeping
    /// reconstruction active at `dispersion > 0`), and extends upwind-bounded
    /// interior minmod to outflow port-adjacent cells.
    PortSplitMinmod,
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
        exchange: &[Vec<f64>],
        cols: &[Column],
        audit: &mut TransportAudit,
    ) -> Reconstruction {
        let split_ports = self.transport_scheme == TransportScheme::PortSplitMinmod;
        Reconstruction {
            salt: self.reconstruct_scalar(
                h,
                q,
                exchange,
                cols,
                &self.salt,
                split_ports,
                &mut audit.salt,
            ),
            tracer: self.reconstruct_scalar(
                h,
                q,
                exchange,
                cols,
                &self.tracer,
                split_ports,
                &mut audit.tracer,
            ),
        }
    }

    #[allow(clippy::too_many_arguments, clippy::too_many_lines)]
    fn reconstruct_scalar(
        &self,
        h: f64,
        q: &[Vec<f64>],
        exchange: &[Vec<f64>],
        cols: &[Column],
        mass: &[Vec<f64>],
        split_ports: bool,
        audit: &mut ScalarTransportAudit,
    ) -> Vec<Vec<Option<Partition>>> {
        let mut result = vec![vec![None; self.params.layers]; self.cells.len()];
        let is_wet = |i: usize, k: usize| -> Option<f64> {
            let v = self.area[i][k] * self.cells[i].length;
            if !v.is_finite()
                || v <= 0.0
                || !cols[i].width[k].is_finite()
                || self.area[i][k] < H_MIN * cols[i].width[k].max(1e-6)
            {
                None
            } else {
                Some(v)
            }
        };
        let out_vol = |c: usize, fi: usize, k: usize| -> f64 {
            let sign = if self.faces[fi].from == End::Cell(c) {
                1.0
            } else {
                -1.0
            };
            (sign * (q[fi][k] * h)).max(0.0)
        };

        for (c, row) in result.iter_mut().enumerate() {
            for (k, item) in row.iter_mut().enumerate() {
                if !split_ports && self.params.dispersion > 0.0 {
                    audit.dispersion_fallback += 1;
                    continue;
                }
                let has_port = self.cell_faces[c].iter().any(|&fi| {
                    matches!(self.faces[fi].from, End::Port(_))
                        || matches!(self.faces[fi].to, End::Port(_))
                });
                if !split_ports && has_port {
                    audit.port_fallback += 1;
                    continue;
                }
                let Some([(lf, end_l), (rf, end_r)]) = self.path_ends(c) else {
                    audit.topology_fallback += 1;
                    continue;
                };

                match (end_l, end_r) {
                    (End::Cell(l), End::Cell(r)) => {
                        if self.path_ends(l).is_none() || self.path_ends(r).is_none() {
                            audit.junction_buffer_fallback += 1;
                            continue;
                        }
                        let (Some(vl), Some(vc), Some(vr)) =
                            (is_wet(l, k), is_wet(c, k), is_wet(r, k))
                        else {
                            audit.dry_fallback += 1;
                            continue;
                        };
                        let e_sum = if split_ports {
                            exchange[lf][k] + exchange[rf][k]
                        } else {
                            0.0
                        };
                        let outgoing = [out_vol(c, lf, k), out_vol(c, rf, k)];
                        let inventory = [mass[l][k], mass[c][k], mass[r][k]];
                        *item = partition_interior(
                            [vl, vc, vr],
                            inventory,
                            outgoing,
                            e_sum,
                            [lf, rf],
                            audit,
                        );
                    }
                    (End::Port(_), End::Cell(nbr)) | (End::Cell(nbr), End::Port(_))
                        if split_ports =>
                    {
                        let port_on_left = matches!(end_l, End::Port(_));
                        let (pf, _nf) = if port_on_left { (lf, rf) } else { (rf, lf) };
                        let out_port = out_vol(c, pf, k);
                        if out_port <= 0.0 {
                            audit.port_fallback += 1;
                            continue;
                        }
                        let Some(nbr_ends) = self.path_ends(nbr) else {
                            audit.junction_buffer_fallback += 1;
                            continue;
                        };
                        let other_nbr = if nbr_ends[0].1 == End::Cell(c) {
                            nbr_ends[1].1
                        } else {
                            nbr_ends[0].1
                        };
                        let End::Cell(nbr2) = other_nbr else {
                            audit.port_fallback += 1;
                            continue;
                        };
                        if self.path_ends(nbr2).is_none() {
                            audit.junction_buffer_fallback += 1;
                            continue;
                        }
                        let (Some(vc), Some(v1), Some(v2)) =
                            (is_wet(c, k), is_wet(nbr, k), is_wet(nbr2, k))
                        else {
                            audit.dry_fallback += 1;
                            continue;
                        };
                        let e_sum = exchange[lf][k] + exchange[rf][k];
                        let outgoing = [out_vol(c, lf, k), out_vol(c, rf, k)];
                        *item = partition_outflow_port(
                            [vc, v1, v2],
                            [mass[c][k], mass[nbr][k], mass[nbr2][k]],
                            outgoing,
                            e_sum,
                            [lf, rf],
                            port_on_left,
                            audit,
                        );
                    }
                    _ => {
                        audit.port_fallback += 1;
                    }
                }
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

#[allow(clippy::too_many_arguments)]
fn build_partition(
    v_adv: f64,
    e_sum: f64,
    mass_c: f64,
    ci: f64,
    slope: f64,
    outgoing: [f64; 2],
    faces: [usize; 2],
    lo: f64,
    hi: f64,
    audit: &mut ScalarTransportAudit,
) -> Option<Partition> {
    let [left, right] = outgoing;
    let out = left + right;
    let endpoints = [ci - slope * v_adv / 2.0, ci + slope * v_adv / 2.0];
    let amounts = [
        left * (ci - slope * (v_adv - left) / 2.0),
        right * (ci + slope * (v_adv - right) / 2.0),
    ];
    let retained = (v_adv - out) * (ci + slope * (left - right) / 2.0);
    let discrepancy = if e_sum == 0.0 {
        ((amounts[0] + amounts[1]) + retained - mass_c).abs()
    } else {
        ((amounts[0] + amounts[1]) + retained + e_sum * ci - mass_c).abs()
    };
    if endpoints
        .iter()
        .any(|x| !x.is_finite() || *x < lo || *x > hi)
        || [amounts[0], amounts[1], retained]
            .iter()
            .any(|x| !x.is_finite() || *x < 0.0)
        || discrepancy > 64.0 * f64::EPSILON * mass_c.max(1.0)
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

fn partition_interior(
    volume: [f64; 3],
    mass: [f64; 3],
    outgoing: [f64; 2],
    e_sum: f64,
    faces: [usize; 2],
    audit: &mut ScalarTransportAudit,
) -> Option<Partition> {
    let v = volume[1];
    let v_adv = v - e_sum;
    let [left, right] = outgoing;
    let out = left + right;
    if !v_adv.is_finite()
        || v_adv <= 0.0
        || !out.is_finite()
        || left < 0.0
        || right < 0.0
        || out > v_adv
    {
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
        return None;
    }
    let lo = cl.min(ci).min(cr);
    let hi = cl.max(ci).max(cr);
    build_partition(
        v_adv, e_sum, mass[1], ci, slope, outgoing, faces, lo, hi, audit,
    )
}

fn partition_outflow_port(
    volume: [f64; 3],
    mass: [f64; 3],
    outgoing: [f64; 2],
    e_sum: f64,
    faces: [usize; 2],
    port_on_left: bool,
    audit: &mut ScalarTransportAudit,
) -> Option<Partition> {
    let [vc, v1, v2] = volume;
    let v_adv = vc - e_sum;
    let [left, right] = outgoing;
    let out = left + right;
    if !v_adv.is_finite()
        || v_adv <= 0.0
        || !out.is_finite()
        || left < 0.0
        || right < 0.0
        || out > v_adv
    {
        audit.donor_budget_fallback += 1;
        return None;
    }
    if out == 0.0 {
        audit.no_outflow += 1;
        return None;
    }
    let ci = mass[0] / vc;
    let c1 = mass[1] / v1;
    let c2 = mass[2] / v2;
    if [ci, c1, c2].iter().any(|c| !c.is_finite() || *c < 0.0) {
        audit.invalid_partition_fallback += 1;
        return None;
    }
    let (s1, s2) = if port_on_left {
        (
            (c1 - ci) / f64::midpoint(vc, v1),
            (c2 - c1) / f64::midpoint(v1, v2),
        )
    } else {
        (
            (ci - c1) / f64::midpoint(v1, vc),
            (c1 - c2) / f64::midpoint(v2, v1),
        )
    };
    if !s1.is_finite() || !s2.is_finite() {
        audit.invalid_partition_fallback += 1;
        return None;
    }
    let raw_slope = minmod(s1, s2);
    if raw_slope == 0.0 || ci == 0.0 {
        audit.zero_slope += 1;
        return None;
    }
    let margin = 1.0 - 128.0 * f64::EPSILON;
    let max_half = ci.min((c1 - ci).abs()) * margin;
    if max_half <= 0.0 {
        audit.zero_slope += 1;
        return None;
    }
    let half_step = (raw_slope * (0.5 * v_adv)).clamp(-max_half, max_half);
    let slope = (2.0 * half_step) / v_adv;
    if slope == 0.0 {
        audit.zero_slope += 1;
        return None;
    }
    let lo = 0.0;
    let hi = ci + (c1 - ci).abs();
    build_partition(
        v_adv, e_sum, mass[0], ci, slope, outgoing, faces, lo, hi, audit,
    )
}
