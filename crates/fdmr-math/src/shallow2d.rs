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
//!
//! A breach may stand on a bank: each of its faces then has a crest, the
//! top of the ground between the water outside and the cell (a levee, a
//! river's natural bank, a lowered levee built as a weir). Its sill is the
//! higher of the crest and the cell's bed, and water crosses it as over a
//! broad-crested weir (Henderson 1966, ref:henderson1966): with `h1` and
//! `h2` the levels on the high and the low side above the sill, per unit
//! width
//!
//! ```text
//! q = sqrt(g) (2 h1 / 3)^(3/2)      while h2 <= 2 h1 / 3 (critical over the crest)
//! q = h2 sqrt(2 g (h1 - h2))        when the low side drowns it
//! ```
//!
//! which meet where the low side reaches the critical depth, so the flow is
//! continuous. No loss coefficient is taken: the weir passes the most it
//! can, the ideal flow (an assumption, listed). A face never passes more in
//! a step than would bring its cell halfway to the level outside, so the
//! explicit step cannot overshoot. Ground behind a bank starts dry: water
//! stands at rest only in the cells joined to the outside, through sills and
//! beds below its level.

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
    /// Each face's crest, m, where the breach stands on a bank (a weir
    /// between the water outside and the cell); empty for an opening whose
    /// sill is its cell's bed.
    pub crest: Vec<f64>,
}

impl Breach {
    /// An opening with no bank: its sill is its cells' bed.
    #[must_use]
    pub fn open(node: usize, faces: Vec<(usize, Side)>) -> Self {
        Self {
            node,
            faces,
            crest: Vec::new(),
        }
    }

    fn on_bank(&self) -> bool {
        !self.crest.is_empty()
    }
}

/// The flow per unit width over a broad-crested sill, m²/s, from the level
/// `from` toward the level `to` (negative the other way): critical over the
/// crest while the low side is below two thirds of the high side's head,
/// drowned above (Henderson 1966, ref:henderson1966).
#[must_use]
pub fn weir_flow(from: f64, to: f64, sill: f64) -> f64 {
    let (hi, lo, sign) = if from >= to {
        (from, to, 1.0)
    } else {
        (to, from, -1.0)
    };
    let h1 = hi - sill;
    if h1 <= 0.0 {
        return 0.0;
    }
    let h2 = (lo - sill).max(0.0);
    let q = if h2 <= 2.0 * h1 / 3.0 {
        G.sqrt() * (2.0 * h1 / 3.0).powf(1.5)
    } else {
        h2 * (2.0 * G * (h1 - h2)).sqrt()
    };
    sign * q
}

/// What a breach is given for a stretch of time.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Inflow {
    /// The level outside, m, going linearly from the first value to the second.
    Level(f64, f64),
    /// Its total flow into the basin, m³/s.
    Flux(f64),
    /// Its total flow into the basin, m³/s, and a level outside, m: on a bank
    /// the flow is shared among the faces by what each passes at that level
    /// (elsewhere it is `Flux`).
    FluxAt(f64, f64),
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

    /// A breach face's sill, m: the higher of its crest, if any, and its cell's bed.
    fn sill(&self, b: &Breach, f: usize) -> f64 {
        let bed = self.bed[b.faces[f].0].unwrap_or(f64::INFINITY);
        b.crest.get(f).map_or(bed, |&c| c.max(bed))
    }

    /// Still water at `level` in the cells joined to the outside through the
    /// breaches: from every face whose sill is below the level, through
    /// cells whose bed is below it. Other cells stand dry. Breaches with no
    /// bank fill the basin as `at_rest` does.
    #[must_use]
    pub fn at_rest_through(&self, level: f64, breaches: &[Breach]) -> Water {
        let mut w = self.at_rest(level);
        if !breaches.iter().any(Breach::on_bank) {
            return w;
        }
        let low = |c: usize| self.bed[c].is_some_and(|b| b < level);
        let mut joined = vec![false; self.bed.len()];
        let mut stack: Vec<usize> = Vec::new();
        for b in breaches {
            for (f, &(c, _)) in b.faces.iter().enumerate() {
                if self.sill(b, f) < level && low(c) && !joined[c] {
                    joined[c] = true;
                    stack.push(c);
                }
            }
        }
        while let Some(c) = stack.pop() {
            let (i, j) = (c % self.nx, c / self.nx);
            let around = [
                (i > 0).then(|| c - 1),
                (i + 1 < self.nx).then(|| c + 1),
                (j > 0).then(|| c - self.nx),
                (j + 1 < self.ny).then(|| c + self.nx),
            ];
            for k in around.into_iter().flatten() {
                if low(k) && !joined[k] {
                    joined[k] = true;
                    stack.push(k);
                }
            }
        }
        for (c, e) in w.eta.iter_mut().enumerate() {
            if let Some(b) = self.bed[c] {
                if !joined[c] {
                    *e = b;
                }
            }
        }
        w
    }

    /// Whether an `advance` would move no water: every cell dry and nothing
    /// offered over any sill.
    fn idle(&self, w: &Water, breaches: &[Breach], inflows: &[Inflow]) -> bool {
        if (0..self.bed.len()).any(|c| self.depth(w, c) > 0.0) {
            return false;
        }
        breaches
            .iter()
            .zip(inflows)
            .all(|(b, inflow)| match *inflow {
                Inflow::Level(a, z) => (0..b.faces.len()).all(|f| a.max(z) <= self.sill(b, f)),
                Inflow::Flux(q) | Inflow::FluxAt(q, _) => q == 0.0,
            })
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
        if self.idle(w, breaches, inflows) {
            // Ground behind its banks, dry, with the water outside below them:
            // nothing moves, and it costs nothing.
            return Flows {
                mean: through,
                end: last,
            };
        }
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
            // face would; a flux is shared by depth. A bank's faces pass
            // their weir flow, or their share of a flux, directly (`bank`).
            let mut bank: Vec<(bool, usize, f64)> = Vec::new();
            for (b, inflow) in breaches.iter().zip(inflows) {
                if b.on_bank() {
                    let flows = self.bank_flows(w, b, *inflow, frac, step);
                    for (&(c, s), q) in b.faces.iter().zip(flows) {
                        let (is_u, k, into) = face(c, s);
                        let vel = into * q / (self.depth(w, c).max(H_MIN) * dx);
                        if is_u {
                            w.u[k] = vel;
                        } else {
                            w.v[k] = vel;
                        }
                        bank.push((is_u, k, into * q));
                    }
                    continue;
                }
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
                        Inflow::Flux(q) | Inflow::FluxAt(q, _) => {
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
                if b.on_bank() {
                    continue;
                }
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
            for &(is_u, k, f) in &bank {
                if is_u {
                    fu[k] = f;
                } else {
                    fv[k] = f;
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

    /// Each face's flow into the basin, m³/s, for a breach on a bank, over
    /// one step of `step` s. A level outside passes the weir's flow, no more
    /// than would bring the cell halfway to it in the step; a flux is shared
    /// by what each face would pass at the level given with it, or, if none
    /// would, among the lowest sills (into the basin) or by depth (out of it).
    fn bank_flows(&self, w: &Water, b: &Breach, inflow: Inflow, frac: f64, step: f64) -> Vec<f64> {
        let dx = self.dx;
        let cell = |f: usize| b.faces[f].0;
        let n = b.faces.len();
        match inflow {
            Inflow::Level(a, z) => {
                let outside = a + (z - a) * frac;
                (0..n)
                    .map(|f| {
                        let q = dx * weir_flow(outside, w.eta[cell(f)], self.sill(b, f));
                        let cap = 0.5 * (outside - w.eta[cell(f)]).abs() * dx * dx / step;
                        q.clamp(-cap, cap)
                    })
                    .collect()
            }
            Inflow::Flux(q) | Inflow::FluxAt(q, _) => {
                let mut weights: Vec<f64> = match inflow {
                    Inflow::FluxAt(_, l) => (0..n)
                        .map(|f| weir_flow(l, w.eta[cell(f)], self.sill(b, f)).abs())
                        .collect(),
                    _ => vec![0.0; n],
                };
                if weights.iter().sum::<f64>() <= 0.0 {
                    weights = if q >= 0.0 {
                        let low = (0..n)
                            .map(|f| self.sill(b, f))
                            .fold(f64::INFINITY, f64::min);
                        (0..n)
                            .map(|f| {
                                if self.sill(b, f) <= low + 0.01 {
                                    1.0
                                } else {
                                    0.0
                                }
                            })
                            .collect()
                    } else {
                        (0..n).map(|f| self.depth(w, cell(f))).collect()
                    };
                }
                let total: f64 = weights.iter().sum();
                weights
                    .iter()
                    .map(|wt| if total > 0.0 { q * wt / total } else { 0.0 })
                    .collect()
            }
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
        let b = Breach::open(0, vec![(0, Side::West), (10, Side::West)]);
        let v0 = g.volume(&w);
        let q = g.advance(&mut w, 1800.0, &[b], &[Inflow::Flux(20.0)], (0.0, 0.0));
        assert!((q.mean[0] - 20.0).abs() < 1e-9, "{q:?}");
        assert!((g.volume(&w) - v0 - 20.0 * 1800.0).abs() < 1e-6);
    }

    #[test]
    fn a_breach_given_a_level_fills_the_basin_to_it() {
        let g = basin(10, 10, 50.0, 2.0, 0.03);
        let mut w = g.at_rest(0.0);
        let b = Breach::open(0, vec![(40, Side::West), (50, Side::West)]);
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

    /// Ground beside a river: 10 by 10 cells of 50 m, its bed 1 m (falling to
    /// 0.5 m at the far side), behind a bank along its west edge whose crest
    /// is 2 m.
    fn floodplain() -> (Grid, Breach) {
        let mut g = basin(10, 10, 50.0, -1.0, 0.04);
        for (c, b) in g.bed.iter_mut().enumerate() {
            *b = Some(1.0 - 0.05 * (c % 10) as f64);
        }
        let faces: Vec<(usize, Side)> = (0..10).map(|j| (j * 10, Side::West)).collect();
        let crest = vec![2.0; faces.len()];
        (
            g,
            Breach {
                node: 0,
                faces,
                crest,
            },
        )
    }

    #[test]
    fn the_weir_is_critical_until_drowned_and_continuous_between() {
        let h1 = 0.6;
        let free = weir_flow(2.0 + h1, 0.0, 2.0);
        assert!((free - G.sqrt() * (2.0 * h1 / 3.0).powf(1.5)).abs() < 1e-12);
        // Free flow does not depend on the low side while it is below 2/3 of the head.
        assert!((weir_flow(2.0 + h1, 2.0 + 0.6 * h1, 2.0) - free).abs() < 1e-12);
        // At the critical depth the drowned law gives the same.
        let at = 2.0 + 2.0 * h1 / 3.0;
        assert!((weir_flow(2.0 + h1, at + 1e-9, 2.0) - free).abs() < 1e-6);
        // Drowned flow falls to nothing as the two sides meet, and runs back the other way.
        assert!(weir_flow(2.5, 2.499_99, 2.0).abs() < 0.01);
        assert!((weir_flow(1.0, 2.6, 2.0) + free).abs() < 1e-12);
        // Below the sill on both sides, nothing.
        assert!(weir_flow(1.9, 0.0, 2.0).abs() < f64::EPSILON);
    }

    #[test]
    fn ground_behind_a_bank_starts_dry_and_stays_dry_below_its_crest() {
        let (g, b) = floodplain();
        // The river at 1.5 m stands above the ground (1 m) but below the bank (2 m).
        let mut w = g.at_rest_through(1.5, std::slice::from_ref(&b));
        assert!(
            g.volume(&w).abs() < f64::EPSILON,
            "the ground behind the bank starts dry"
        );
        let open = g.at_rest_through(1.5, &[Breach::open(0, b.faces.clone())]);
        assert!(g.volume(&open) > 0.0, "without a bank it fills");
        let q = g.advance(
            &mut w,
            3600.0,
            std::slice::from_ref(&b),
            &[Inflow::Level(1.5, 1.9)],
            (0.0, 0.0),
        );
        assert!(q.mean[0].abs() < f64::EPSILON && g.volume(&w).abs() < f64::EPSILON);
    }

    #[test]
    fn an_overtopped_bank_floods_the_ground_by_the_water_it_passes() {
        let (g, b) = floodplain();
        let mut w = g.at_rest_through(1.5, std::slice::from_ref(&b));
        let mut total = 0.0;
        let mut first = None;
        for k in 0..48 {
            let q = g.advance(
                &mut w,
                300.0,
                std::slice::from_ref(&b),
                &[Inflow::Level(2.3, 2.3)],
                (0.0, 0.0),
            );
            if k == 0 {
                first = Some(q.mean[0]);
            }
            total += q.mean[0] * 300.0;
        }
        // At first the bank passes the weir's free flow along its 500 m.
        let free = 500.0 * weir_flow(2.3, 0.0, 2.0);
        let f = first.unwrap();
        assert!(
            f > 0.5 * free && f <= free * 1.0001,
            "first step {f} against {free}"
        );
        // The water held is what came over the bank.
        assert!((g.volume(&w) - total).abs() < 1e-6 * total.max(1.0));
        // In four hours the ground fills to the river's level.
        let mean = w.eta.iter().sum::<f64>() / w.eta.len() as f64;
        assert!((mean - 2.3).abs() < 0.02, "ground water at {mean}");
    }

    #[test]
    fn a_flow_given_over_a_bank_reaches_dry_ground_whole() {
        let (g, b) = floodplain();
        let mut w = g.at_rest_through(1.5, std::slice::from_ref(&b));
        let q = g.advance(
            &mut w,
            600.0,
            std::slice::from_ref(&b),
            &[Inflow::FluxAt(15.0, 2.2)],
            (0.0, 0.0),
        );
        assert!((q.mean[0] - 15.0).abs() < 1e-9, "{q:?}");
        assert!((g.volume(&w) - 15.0 * 600.0).abs() < 1e-6);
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
