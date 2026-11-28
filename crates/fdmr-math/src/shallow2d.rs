//! Shallow water in two dimensions: depth-averaged flow over a basin, for a
//! flooded area (a flooded island, a marsh, a forebay) where water spreads,
//! circulates and is stirred by the wind rather than running down a channel.
//!
//! The depth-averaged shallow-water equations (Vreugdenhil 1994,
//! ref:vreugdenhil1994), for the water level `eta` and velocity `(u, v)` over
//! a bed at `zb`, depth `h = eta - zb`:
//!
//! ```text
//! ∂eta/∂t + ∂(h u)/∂x + ∂(h v)/∂y = 0
//! ∂u/∂t + u ∂u/∂x + v ∂u/∂y = -g ∂eta/∂x - g n² |U| u / h^(4/3) - a |U| u + tau_x / (rho h)
//! ```
//!
//! and the same for `v`:
//! - `n` is Manning's n;
//! - `a` is the drag of vegetation per unit depth (1/m), from each cell's
//!   vegetation type and cover;
//! - `tau` is the wind's stress on the surface, `rho_air C_D |W| W` with the
//!   drag coefficient of Wu (1982, ref:wu1982wind).
//!
//! On a square grid the levels sit at cell centres and the velocities on the
//! faces between cells (Arakawa's C grid, ref:arakawa1977), stepped
//! explicitly, momentum first, then the levels with the new velocities.
//! Momentum is carried by first-order upwind differences. Friction and drag
//! are taken implicitly. A face carries flow only where water stands above
//! both its cells' beds. A cell never gives more water than it holds: its
//! outflows are scaled down to what is there, so water is conserved exactly
//! and depths never go below zero. The step is held to a Courant number of
//! 0.5 by the fastest wave.
//!
//! Water enters and leaves through breaches: faces on the basin's edge,
//! each either given a level outside (a node's level) or given its share of
//! a breach's flow.

use crate::G;

/// Air density, kg/m³, and water's, for the wind's stress.
const RHO_AIR: f64 = 1.2;
const RHO_WATER: f64 = 1000.0;
/// The least depth, m, at which a face carries flow.
const H_MIN: f64 = 0.01;
const COURANT: f64 = 0.5;

/// Which side of a cell a breach face is on.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    West,
    East,
    South,
    North,
}

/// A basin on a square grid: cell `(i, j)` is `j * nx + i`, x eastward, y
/// northward. A cell without a bed (`None`) is land.
#[derive(Debug, Clone)]
pub struct Grid {
    pub nx: usize,
    pub ny: usize,
    /// Cell size, m.
    pub dx: f64,
    pub bed: Vec<Option<f64>>,
    /// Manning's n per cell.
    pub manning: Vec<f64>,
    /// Each cell's vegetation: its type (an index into `vegetation`), if any.
    pub kind: Vec<Option<usize>>,
    /// Each cell's vegetation cover, 0 to 1.
    pub cover: Vec<f64>,
    /// The vegetation types present. A type's properties are its own; what it
    /// takes up of each substance belongs with it too, in the block's
    /// descriptor (docs/contract.md, flooded areas), for the uptake laws to come.
    pub vegetation: Vec<Vegetation>,
}

/// A vegetation type, such as a submerged weed or a tule marsh.
#[derive(Debug, Clone, PartialEq)]
pub struct Vegetation {
    pub name: String,
    /// Drag per unit depth at full cover, 1/m: the flow loses `drag cover |U| U`.
    pub drag: f64,
}

/// A breach: its node, and its faces (each a cell on the edge and the side
/// that opens to the outside).
#[derive(Debug, Clone, PartialEq)]
pub struct Breach {
    pub node: usize,
    pub faces: Vec<(usize, Side)>,
}

/// What a breach is given for a stretch of time.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Inflow {
    /// The level outside, m, going linearly from the first value to the second.
    Level(f64, f64),
    /// Its total flow into the basin, m³/s.
    Flux(f64),
}

/// Each breach's flow into the basin over an `advance`, m³/s: its mean, and at the end.
#[derive(Debug, Clone, PartialEq)]
pub struct Flows {
    pub mean: Vec<f64>,
    pub end: Vec<f64>,
}

/// The water: levels at cells, velocities on x faces (`(nx + 1) * ny`) and y faces (`nx * (ny + 1)`).
#[derive(Debug, Clone, PartialEq)]
pub struct Water {
    pub eta: Vec<f64>,
    pub u: Vec<f64>,
    pub v: Vec<f64>,
}

impl Grid {
    fn wet(&self, c: usize) -> bool {
        self.bed[c].is_some()
    }

    fn cell(&self, i: usize, j: usize) -> usize {
        j * self.nx + i
    }

    /// Still water at `level` (cells whose bed is higher stand dry).
    #[must_use]
    pub fn at_rest(&self, level: f64) -> Water {
        Water {
            eta: self
                .bed
                .iter()
                .map(|b| b.map_or(level, |b| level.max(b)))
                .collect(),
            u: vec![0.0; (self.nx + 1) * self.ny],
            v: vec![0.0; self.nx * (self.ny + 1)],
        }
    }

    fn depth(&self, w: &Water, c: usize) -> f64 {
        self.bed[c].map_or(0.0, |b| (w.eta[c] - b).max(0.0))
    }

    /// Water held, m³.
    #[must_use]
    pub fn volume(&self, w: &Water) -> f64 {
        (0..self.bed.len()).map(|c| self.depth(w, c)).sum::<f64>() * self.dx * self.dx
    }

    /// The faces' total width of a breach, and the depth-weighted share of
    /// its flow each face takes.
    fn shares(&self, w: &Water, b: &Breach) -> Vec<f64> {
        let hs: Vec<f64> = b.faces.iter().map(|&(c, _)| self.depth(w, c)).collect();
        let total: f64 = hs.iter().sum();
        if total > 0.0 {
            hs.iter().map(|h| h / total).collect()
        } else {
            vec![1.0 / hs.len().max(1) as f64; hs.len()]
        }
    }

    /// The flow a breach passes for a unit rise of the level outside,
    /// m²/s: its faces' width times the long wave's speed, `sqrt(g h)`.
    #[must_use]
    pub fn conductance(&self, w: &Water, b: &Breach) -> f64 {
        b.faces
            .iter()
            .map(|&(c, _)| self.dx * (G * self.depth(w, c).max(H_MIN)).sqrt())
            .sum()
    }

    /// Advance the water by `dt` s with each breach given `inflows` and a
    /// wind of `wind` (east and north at 10 m, m/s); the mean flow into the
    /// basin through each breach over the time, and at its end, m³/s.
    #[allow(clippy::too_many_lines, clippy::needless_range_loop)]
    pub fn advance(
        &self,
        w: &mut Water,
        dt: f64,
        breaches: &[Breach],
        inflows: &[Inflow],
        wind: (f64, f64),
    ) -> Flows {
        let (nx, ny, dx) = (self.nx, self.ny, self.dx);
        let mut through = vec![0.0; breaches.len()];
        let mut last = vec![0.0; breaches.len()];
        let mut t = 0.0;
        // A breach face's index on its own grid, and its sign into the basin.
        let face = |c: usize, s: Side| -> (bool, usize, f64) {
            let (i, j) = (c % nx, c / nx);
            match s {
                Side::West => (true, j * (nx + 1) + i, 1.0),
                Side::East => (true, j * (nx + 1) + i + 1, -1.0),
                Side::South => (false, j * nx + i, 1.0),
                Side::North => (false, (j + 1) * nx + i, -1.0),
            }
        };
        let speed = (wind.0 * wind.0 + wind.1 * wind.1).sqrt();
        let cd = (0.8 + 0.065 * speed) * 1e-3; // Wu (1982)
        let tau = (RHO_AIR * cd * speed * wind.0, RHO_AIR * cd * speed * wind.1);
        while t < dt - 1e-9 {
            let hmax = (0..self.bed.len())
                .map(|c| self.depth(w, c))
                .fold(H_MIN, f64::max);
            let umax = w.u.iter().chain(&w.v).fold(0.0_f64, |m, x| m.max(x.abs()));
            let step = (COURANT * dx / ((G * hmax).sqrt() + umax)).min(dt - t);
            let frac = (t + 0.5 * step) / dt;
            // 1. Momentum on interior faces.
            let (u_old, v_old) = (w.u.clone(), w.v.clone());
            for j in 0..ny {
                for i in 1..nx {
                    let (l, r) = (self.cell(i - 1, j), self.cell(i, j));
                    let k = j * (nx + 1) + i;
                    w.u[k] = self.momentum(w, &u_old, &v_old, l, r, k, true, step, tau);
                }
            }
            for j in 1..ny {
                for i in 0..nx {
                    let (l, r) = (self.cell(i, j - 1), self.cell(i, j));
                    let k = j * nx + i;
                    w.v[k] = self.momentum(w, &u_old, &v_old, l, r, k, false, step, tau);
                }
            }
            // 2. Breach faces: a level outside drives its face as an interior
            // face would; a flux is shared by depth.
            for (b, inflow) in breaches.iter().zip(inflows) {
                let shares = self.shares(w, b);
                for (&(c, s), share) in b.faces.iter().zip(&shares) {
                    let (is_u, k, into) = face(c, s);
                    let h = self.depth(w, c);
                    let vel = match *inflow {
                        Inflow::Level(a, z) => {
                            let outside = a + (z - a) * frac;
                            let hf =
                                (outside.max(w.eta[c]) - self.bed[c].unwrap_or(outside)).max(0.0);
                            if hf < H_MIN {
                                0.0
                            } else {
                                let prev = if is_u { u_old[k] } else { v_old[k] } * into;
                                let n = self.manning[c];
                                let fric = G * n * n * prev.abs() / hf.powf(4.0 / 3.0);
                                (prev + step * G * (outside - w.eta[c]) / dx) / (1.0 + step * fric)
                            }
                        }
                        Inflow::Flux(q) => {
                            if h < H_MIN {
                                0.0
                            } else {
                                q * share / (h * dx)
                            }
                        }
                    };
                    let vel = vel * into;
                    if is_u {
                        w.u[k] = vel;
                    } else {
                        w.v[k] = vel;
                    }
                }
            }
            // 3. Fluxes through every face (m³/s), upwind depth; a breach's
            // inflow takes the outside's depth.
            let mut fu = vec![0.0; w.u.len()];
            let mut fv = vec![0.0; w.v.len()];
            let mut outside_h: Vec<(bool, usize, f64)> = Vec::new();
            for (b, inflow) in breaches.iter().zip(inflows) {
                for &(c, s) in &b.faces {
                    let (is_u, k, into) = face(c, s);
                    let vel = if is_u { w.u[k] } else { w.v[k] } * into;
                    let h_in = self.depth(w, c);
                    let h_face = match *inflow {
                        Inflow::Level(a, z) if vel > 0.0 => {
                            (a + (z - a) * frac - self.bed[c].unwrap_or(0.0)).max(h_in)
                        }
                        _ => h_in,
                    };
                    outside_h.push((is_u, k, h_face));
                }
            }
            for j in 0..ny {
                for i in 0..=nx {
                    let k = j * (nx + 1) + i;
                    if i > 0 && i < nx {
                        let (l, r) = (self.cell(i - 1, j), self.cell(i, j));
                        let h = if w.u[k] > 0.0 {
                            self.depth(w, l)
                        } else {
                            self.depth(w, r)
                        };
                        fu[k] = w.u[k] * h * dx;
                    }
                }
            }
            for j in 0..=ny {
                for i in 0..nx {
                    let k = j * nx + i;
                    if j > 0 && j < ny {
                        let (l, r) = (self.cell(i, j - 1), self.cell(i, j));
                        let h = if w.v[k] > 0.0 {
                            self.depth(w, l)
                        } else {
                            self.depth(w, r)
                        };
                        fv[k] = w.v[k] * h * dx;
                    }
                }
            }
            for &(is_u, k, h) in &outside_h {
                if is_u {
                    fu[k] = w.u[k] * h * dx;
                } else {
                    fv[k] = w.v[k] * h * dx;
                }
            }
            // 4. No cell gives more than it holds: scale its outflows down.
            let mut scale = vec![1.0; self.bed.len()];
            for c in 0..self.bed.len() {
                if !self.wet(c) {
                    continue;
                }
                let (i, j) = (c % nx, c / nx);
                let out = fu[j * (nx + 1) + i].min(0.0).abs()
                    + fu[j * (nx + 1) + i + 1].max(0.0)
                    + fv[j * nx + i].min(0.0).abs()
                    + fv[(j + 1) * nx + i].max(0.0);
                let held = self.depth(w, c) * dx * dx;
                if out * step > held && out > 0.0 {
                    scale[c] = held / (out * step);
                }
            }
            for j in 0..ny {
                for i in 0..=nx {
                    let k = j * (nx + 1) + i;
                    let from = if fu[k] > 0.0 {
                        i.checked_sub(1)
                    } else {
                        (i < nx).then_some(i)
                    };
                    if let Some(fi) = from {
                        fu[k] *= scale[self.cell(fi, j)];
                    }
                }
            }
            for j in 0..=ny {
                for i in 0..nx {
                    let k = j * nx + i;
                    let from = if fv[k] > 0.0 {
                        j.checked_sub(1)
                    } else {
                        (j < ny).then_some(j)
                    };
                    if let Some(fj) = from {
                        fv[k] *= scale[self.cell(i, fj)];
                    }
                }
            }
            // 5. Levels.
            for c in 0..self.bed.len() {
                if !self.wet(c) {
                    continue;
                }
                let (i, j) = (c % nx, c / nx);
                let net = fu[j * (nx + 1) + i] - fu[j * (nx + 1) + i + 1] + fv[j * nx + i]
                    - fv[(j + 1) * nx + i];
                w.eta[c] += step * net / (dx * dx);
            }
            last.fill(0.0);
            for (bi, b) in breaches.iter().enumerate() {
                for &(c, s) in &b.faces {
                    let (is_u, k, into) = face(c, s);
                    let f = into * if is_u { fu[k] } else { fv[k] };
                    through[bi] += step * f;
                    last[bi] += f;
                }
            }
            t += step;
        }
        Flows {
            mean: through.iter().map(|v| v / dt).collect(),
            end: last,
        }
    }

    /// The new velocity on one interior face between cells `l` and `r`.
    #[allow(clippy::too_many_arguments)]
    fn momentum(
        &self,
        w: &Water,
        u: &[f64],
        v: &[f64],
        l: usize,
        r: usize,
        k: usize,
        is_u: bool,
        dt: f64,
        tau: (f64, f64),
    ) -> f64 {
        let (Some(bl), Some(br)) = (self.bed[l], self.bed[r]) else {
            return 0.0;
        };
        let top = w.eta[l].max(w.eta[r]);
        let hf = top - bl.max(br);
        if hf < H_MIN || (self.depth(w, l) < H_MIN && self.depth(w, r) < H_MIN) {
            return 0.0;
        }
        let nx = self.nx;
        let (this, other) = if is_u { (u, v) } else { (v, u) };
        let vel = this[k];
        // The other component at this face: the mean of the four around it.
        let cross = if is_u {
            let (i, j) = (k % (nx + 1), k / (nx + 1));
            let at = |ii: usize, jj: usize| other[jj * nx + ii];
            0.25 * (at(i - 1, j) + at(i, j) + at(i - 1, j + 1) + at(i, j + 1))
        } else {
            let (i, j) = (k % nx, k / nx);
            let at = |ii: usize, jj: usize| other[jj * (nx + 1) + ii];
            0.25 * (at(i, j - 1) + at(i + 1, j - 1) + at(i, j) + at(i + 1, j))
        };
        // Advection, first-order upwind, along and across the face's direction.
        let (along_prev, along_next, across_prev, across_next) = if is_u {
            let (i, j) = (k % (nx + 1), k / (nx + 1));
            let row = |ii: usize| this[j * (nx + 1) + ii];
            let col = |jj: Option<usize>| {
                jj.filter(|&jj| jj < self.ny)
                    .map_or(vel, |jj| this[jj * (nx + 1) + i])
            };
            (
                row(i - 1),
                if i < nx { row(i + 1) } else { vel },
                col(j.checked_sub(1)),
                col(Some(j + 1)),
            )
        } else {
            let (i, j) = (k % nx, k / nx);
            let col = |jj: usize| this[jj * nx + i];
            let row =
                |ii: Option<usize>| ii.filter(|&ii| ii < nx).map_or(vel, |ii| this[j * nx + ii]);
            (
                col(j - 1),
                if j < self.ny { col(j + 1) } else { vel },
                row(i.checked_sub(1)),
                row(Some(i + 1)),
            )
        };
        let d_along = if vel > 0.0 {
            vel - along_prev
        } else {
            along_next - vel
        } / self.dx;
        let d_across = if cross > 0.0 {
            vel - across_prev
        } else {
            across_next - vel
        } / self.dx;
        let advect = vel * d_along + cross * d_across;
        let slope = (w.eta[r] - w.eta[l]) / self.dx;
        let stress = if is_u { tau.0 } else { tau.1 } / (RHO_WATER * hf);
        let speed = (vel * vel + cross * cross).sqrt();
        let n = f64::midpoint(self.manning[l], self.manning[r]);
        let veg = |c: usize| self.kind[c].map_or(0.0, |k| self.vegetation[k].drag * self.cover[c]);
        let resist = G * n * n * speed / hf.powf(4.0 / 3.0) + f64::midpoint(veg(l), veg(r)) * speed;
        (vel + dt * (-advect - G * slope + stress)) / (1.0 + dt * resist)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn basin(nx: usize, ny: usize, dx: f64, depth: f64, manning: f64) -> Grid {
        Grid {
            nx,
            ny,
            dx,
            bed: vec![Some(-depth); nx * ny],
            manning: vec![manning; nx * ny],
            kind: vec![None; nx * ny],
            cover: vec![0.0; nx * ny],
            vegetation: Vec::new(),
        }
    }

    #[test]
    fn still_water_over_an_uneven_bed_stays_still() {
        let mut g = basin(20, 10, 50.0, 3.0, 0.03);
        for (c, b) in g.bed.iter_mut().enumerate() {
            *b = Some(-1.0 - (c % 7) as f64 * 0.5);
        }
        g.bed[55] = None;
        let mut w = g.at_rest(0.2);
        g.advance(&mut w, 600.0, &[], &[], (0.0, 0.0));
        assert!(w
            .eta
            .iter()
            .zip(&g.bed)
            .all(|(e, b)| b.is_none() || (e - 0.2).abs() < 1e-12));
        assert!(w.u.iter().chain(&w.v).all(|x| x.abs() < 1e-12));
    }

    #[test]
    fn a_seiche_sloshes_at_its_textbook_period() {
        // A closed basin 10 km long, 5 m deep, tilted: it sloshes with the
        // period 2L / sqrt(g h) (Merian's formula).
        let (nx, dx, depth) = (100, 100.0, 5.0);
        let g = basin(nx, 1, dx, depth, 0.0);
        let mut w = g.at_rest(0.0);
        let len = nx as f64 * dx;
        for (i, eta) in w.eta.iter_mut().enumerate() {
            let x = (i as f64 + 0.5) * dx;
            *eta = 0.01 * (std::f64::consts::PI * x / len).cos();
        }
        let period = 2.0 * len / (G * depth).sqrt();
        // The west end's level crosses zero first at a quarter period, then again at three quarters.
        let mut crossings = Vec::new();
        let (mut prev, mut t) = (w.eta[0], 0.0);
        while t < 1.2 * period {
            g.advance(&mut w, 5.0, &[], &[], (0.0, 0.0));
            t += 5.0;
            if prev.signum() != w.eta[0].signum() {
                crossings.push(t);
            }
            prev = w.eta[0];
        }
        let measured = 2.0 * (crossings[1] - crossings[0]);
        assert!(
            (measured - period).abs() < 0.02 * period,
            "period {measured} s against {period} s"
        );
    }

    #[test]
    fn a_breach_given_a_flow_fills_the_basin_by_exactly_that() {
        let g = basin(10, 10, 50.0, 2.0, 0.03);
        let mut w = g.at_rest(0.0);
        let b = Breach {
            node: 0,
            faces: vec![(0, Side::West), (10, Side::West)],
        };
        let v0 = g.volume(&w);
        let q = g.advance(&mut w, 1800.0, &[b], &[Inflow::Flux(20.0)], (0.0, 0.0));
        assert!((q.mean[0] - 20.0).abs() < 1e-9, "{q:?}");
        assert!((g.volume(&w) - v0 - 20.0 * 1800.0).abs() < 1e-6);
    }

    #[test]
    fn a_breach_given_a_level_fills_the_basin_to_it() {
        let g = basin(10, 10, 50.0, 2.0, 0.03);
        let mut w = g.at_rest(0.0);
        let b = Breach {
            node: 0,
            faces: vec![(40, Side::West), (50, Side::West)],
        };
        let mut total = 0.0;
        for _ in 0..12 {
            let q = g.advance(
                &mut w,
                600.0,
                std::slice::from_ref(&b),
                &[Inflow::Level(0.5, 0.5)],
                (0.0, 0.0),
            );
            total += q.mean[0] * 600.0;
        }
        let mean = w.eta.iter().sum::<f64>() / w.eta.len() as f64;
        assert!((mean - 0.5).abs() < 0.01, "basin at {mean}");
        assert!(
            (total - 0.5 * 500.0 * 500.0).abs() < 0.03 * 0.5 * 500.0 * 500.0,
            "took in {total} m³"
        );
    }

    #[test]
    fn a_steady_wind_tilts_the_water_as_the_stress_balance_says() {
        // Wind set-up in a closed basin: g h d(eta)/dx = tau / rho once steady.
        let (nx, dx, depth) = (40, 100.0, 2.0);
        // Friction damps the basin's sloshing so it settles; once still, friction is nothing.
        let g = basin(nx, 1, dx, depth, 0.03);
        let mut w = g.at_rest(0.0);
        let wind = (15.0, 0.0);
        for _ in 0..200 {
            g.advance(&mut w, 300.0, &[], &[], wind);
        }
        let cd = (0.8 + 0.065 * 15.0) * 1e-3;
        let tau = RHO_AIR * cd * 15.0 * 15.0;
        let want = tau / (RHO_WATER * G * depth);
        let got = (w.eta[nx - 2] - w.eta[1]) / ((nx - 3) as f64 * dx);
        assert!(
            (got - want).abs() < 0.1 * want,
            "slope {got} against {want}"
        );
    }
}
