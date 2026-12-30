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
/// Depth threshold for pressure-driven motion, m. For prescribed discharge
/// this bounds the velocity denominator while the flux remains prescribed.
const H_MIN: f64 = 0.01;
/// The explicit step's Courant number by the fastest wave; the
/// semi-implicit step's by the flow's own speed.
const COURANT: f64 = 0.5;
/// The semi-implicit step's free surface is weighted this much at the
/// step's end (Casulli and Cattani 1994, ref:casulli1994, take 0.5 to 1;
/// above 0.5 damps the waves the step cannot follow).
const THETA: f64 = 0.55;
/// The semi-implicit step is held to this many cells' travel of the
/// fastest wave, for accuracy: free of it, its stability is the flow's.
const WAVE_COURANT: f64 = 5.0;

/// How a basin's step takes its free surface (#174).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum Scheme {
    /// Semi-implicit (Casulli 1990, ref:casulli1990): the step is held by
    /// the flow's speed, not the gravity wave's, so deep or still water
    /// takes long steps.
    #[default]
    SemiImplicit,
    /// Explicit, held to a Courant number of 0.5 by the fastest wave: the
    /// scheme as #121 built it, kept to compare.
    Explicit,
}

/// The parts of a basin's grid that can hold or pass water (`Grid::active`).
struct Active {
    /// Its cells with a bed.
    cells: Vec<usize>,
    /// Its interior x and y faces between two cells with a bed: (face, west
    /// or south cell, east or north cell).
    u: Vec<(usize, usize, usize)>,
    v: Vec<(usize, usize, usize)>,
    /// Its breaches' faces: (x face, face, sign into the basin, cell).
    breach: Vec<(bool, usize, f64, usize)>,
}

/// An interior face's momentum but for the level's slope (`momentum_parts`).
struct Parts {
    vel: f64,
    advect: f64,
    stress: f64,
    resist: f64,
}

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
    /// How its free surface is stepped.
    pub scheme: Scheme,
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

/// Each breach's flow into the basin over an `advance`, m³/s: its mean, and
/// at the end; and the water each face passed, m³, east or north: the x
/// faces (`(nx + 1) * ny`, row by row) and then the y faces (`nx * (ny + 1)`),
/// so a cell's water changes by exactly what its four faces passed (#174).
#[derive(Debug, Clone, PartialEq)]
pub struct Flows {
    pub mean: Vec<f64>,
    pub end: Vec<f64>,
    pub faces: Vec<f64>,
    /// The basin's own steps the advance took.
    pub substeps: usize,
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

    /// Divide an agreed discharge by wet depth, including shallow margins.
    /// A dry opening first receives water at its lowest faces. It cannot
    /// supply a withdrawal. The donor limiter still bounds every outflow.
    fn shares(&self, w: &Water, b: &Breach, inflow: Inflow) -> Vec<f64> {
        let mut hs: Vec<f64> = b.faces.iter().map(|&(c, _)| self.depth(w, c)).collect();
        let mut total: f64 = hs.iter().sum();
        if total == 0.0 && matches!(inflow, Inflow::Flux(q) | Inflow::FluxAt(q, _) if q > 0.0) {
            let low = b
                .faces
                .iter()
                .filter_map(|&(c, _)| self.bed[c])
                .fold(f64::INFINITY, f64::min);
            for (h, &(c, _)) in hs.iter_mut().zip(&b.faces) {
                if self.bed[c] == Some(low) {
                    *h = 1.0;
                    total += 1.0;
                }
            }
        }
        if total > 0.0 {
            for h in &mut hs {
                *h /= total;
            }
        }
        hs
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

    /// A breach face's index on its own grid (x faces first, then y faces,
    /// as `Flows::faces` counts them, less the x faces for a y face), whether
    /// it is an x face, and its sign into the basin.
    #[must_use]
    pub fn breach_face_of(&self, c: usize, s: Side) -> (bool, usize, f64) {
        self.breach_face(c, s)
    }

    /// The cells with a bed, the interior faces between two of them, and the
    /// breaches' faces.
    fn active(&self, breaches: &[Breach]) -> Active {
        let (nx, ny) = (self.nx, self.ny);
        let cells = (0..self.bed.len()).filter(|&c| self.wet(c)).collect();
        let breach: Vec<(bool, usize, f64, usize)> = breaches
            .iter()
            .flat_map(|b| b.faces.iter())
            .map(|&(c, s)| {
                let (is_u, k, into) = self.breach_face(c, s);
                (is_u, k, into, c)
            })
            .collect();
        let on_breach =
            |is_u: bool, k: usize| breach.iter().any(|&(bu, bk, ..)| bu == is_u && bk == k);
        let mut u = Vec::new();
        for j in 0..ny {
            for i in 1..nx {
                let (l, r) = (self.cell(i - 1, j), self.cell(i, j));
                if self.wet(l) && self.wet(r) && !on_breach(true, j * (nx + 1) + i) {
                    u.push((j * (nx + 1) + i, l, r));
                }
            }
        }
        let mut v = Vec::new();
        for j in 1..ny {
            for i in 0..nx {
                let (l, r) = (self.cell(i, j - 1), self.cell(i, j));
                if self.wet(l) && self.wet(r) && !on_breach(false, j * nx + i) {
                    v.push((j * nx + i, l, r));
                }
            }
        }
        Active {
            cells,
            u,
            v,
            breach,
        }
    }

    fn breach_face(&self, c: usize, s: Side) -> (bool, usize, f64) {
        let nx = self.nx;
        let (i, j) = (c % nx, c / nx);
        match s {
            Side::West => (true, j * (nx + 1) + i, 1.0),
            Side::East => (true, j * (nx + 1) + i + 1, -1.0),
            Side::South => (false, j * nx + i, 1.0),
            Side::North => (false, (j + 1) * nx + i, -1.0),
        }
    }

    /// Advance the water by `dt` s with each breach given `inflows` and a
    /// wind of `wind` (east and north at 10 m, m/s): the mean flow into the
    /// basin through each breach over the time, and at its end, m³/s, and the
    /// water each face passed (`Flows::faces`).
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
        let n_u = (nx + 1) * ny;
        let mut passed = vec![0.0; n_u + nx * (ny + 1)];
        if self.idle(w, breaches, inflows) {
            // Ground behind its banks, dry, with the water outside below them:
            // nothing moves, and it costs nothing.
            return Flows {
                mean: through,
                end: last,
                faces: passed,
                substeps: 0,
            };
        }
        let mut t = 0.0;
        let mut substeps = 0;
        // The cells that can hold water and the faces that can pass it: the
        // rest of the grid is land and is never visited (a basin's grid is
        // mostly land about a long outline).
        let act = self.active(breaches);
        let speed = (wind.0 * wind.0 + wind.1 * wind.1).sqrt();
        let cd = (0.8 + 0.065 * speed) * 1e-3; // Wu (1982)
        let tau = (RHO_AIR * cd * speed * wind.0, RHO_AIR * cd * speed * wind.1);
        // The deepest water a breach's level outside would stand over its
        // cells: the wave that comes in over dry ground is as fast as that.
        let outside_depth = breaches
            .iter()
            .zip(inflows)
            .filter_map(|(b, inflow)| match *inflow {
                Inflow::Level(a, z) => Some(
                    b.faces
                        .iter()
                        .map(|&(c, _)| self.bed[c].map_or(0.0, |bed| a.max(z) - bed))
                        .fold(0.0, f64::max),
                ),
                _ => None,
            })
            .fold(0.0, f64::max);
        while t < dt - 1e-9 {
            let hmax = (0..self.bed.len())
                .map(|c| self.depth(w, c))
                .fold(H_MIN, f64::max)
                .max(outside_depth);
            let umax = w.u.iter().chain(&w.v).fold(0.0_f64, |m, x| m.max(x.abs()));
            let wave = (G * hmax).sqrt();
            let step = match self.scheme {
                Scheme::Explicit => COURANT * dx / (wave + umax),
                // The free surface is implicit: no gravity wave holds the
                // step, only the flow's own speed (its momentum is carried
                // explicitly) and, for accuracy, a few cells' travel of the
                // wave.
                Scheme::SemiImplicit => {
                    (COURANT * dx / umax.max(1e-9)).min(WAVE_COURANT * dx / wave)
                }
            }
            .min(dt - t);
            let frac = (t + 0.5 * step) / dt;
            // 1-3. Every face's flow over the step (m³/s, east and north),
            // the velocities set to match.
            let (mut fu, mut fv) = match self.scheme {
                Scheme::Explicit => self.explicit_fluxes(w, step, frac, breaches, inflows, tau),
                Scheme::SemiImplicit => {
                    self.semi_implicit_fluxes(w, &act, step, frac, breaches, inflows, tau)
                }
            };
            // 4. No cell gives more than it holds: scale its outflows down.
            let mut scale = vec![1.0; self.bed.len()];
            for &c in &act.cells {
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
            for &(k, l, r) in &act.u {
                fu[k] *= scale[if fu[k] > 0.0 { l } else { r }];
            }
            for &(k, l, r) in &act.v {
                fv[k] *= scale[if fv[k] > 0.0 { l } else { r }];
            }
            for &(is_u, k, into, c) in &act.breach {
                let f = if is_u { &mut fu[k] } else { &mut fv[k] };
                if into * *f < 0.0 {
                    *f *= scale[c]; // out of the basin, from its cell
                }
            }
            // 5. Levels.
            for &c in &act.cells {
                let (i, j) = (c % nx, c / nx);
                let net = fu[j * (nx + 1) + i] - fu[j * (nx + 1) + i + 1] + fv[j * nx + i]
                    - fv[(j + 1) * nx + i];
                w.eta[c] += step * net / (dx * dx);
            }
            last.fill(0.0);
            for (bi, b) in breaches.iter().enumerate() {
                for &(c, s) in &b.faces {
                    let (is_u, k, into) = self.breach_face(c, s);
                    let f = into * if is_u { fu[k] } else { fv[k] };
                    through[bi] += step * f;
                    last[bi] += f;
                }
            }
            for &(k, ..) in &act.u {
                passed[k] += step * fu[k];
            }
            for &(k, ..) in &act.v {
                passed[n_u + k] += step * fv[k];
            }
            for &(is_u, k, ..) in &act.breach {
                if is_u {
                    passed[k] += step * fu[k];
                } else {
                    passed[n_u + k] += step * fv[k];
                }
            }
            t += step;
            substeps += 1;
        }
        Flows {
            mean: through.iter().map(|v| v / dt).collect(),
            end: last,
            faces: passed,
            substeps,
        }
    }

    /// One explicit step's face flows (m³/s): momentum on the interior
    /// faces, then the breaches', then each face's flow at its upwind depth.
    #[allow(clippy::too_many_lines, clippy::needless_range_loop)]
    fn explicit_fluxes(
        &self,
        w: &mut Water,
        step: f64,
        frac: f64,
        breaches: &[Breach],
        inflows: &[Inflow],
        tau: (f64, f64),
    ) -> (Vec<f64>, Vec<f64>) {
        let (nx, ny, dx) = (self.nx, self.ny, self.dx);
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
        // face would. Banks and prescribed flows supply volumes directly.
        // Recovering their flux from velocity times depth would discard
        // any inflow into a dry cell.
        let mut direct: Vec<(bool, usize, f64)> = Vec::new();
        for (b, inflow) in breaches.iter().zip(inflows) {
            if b.on_bank() {
                let flows = self.bank_flows(w, b, *inflow, frac, step);
                for (&(c, s), q) in b.faces.iter().zip(flows) {
                    let (is_u, k, into) = self.breach_face(c, s);
                    let vel = into * q / (self.depth(w, c).max(H_MIN) * dx);
                    if is_u {
                        w.u[k] = vel;
                    } else {
                        w.v[k] = vel;
                    }
                    direct.push((is_u, k, into * q));
                }
                continue;
            }
            let shares = self.shares(w, b, *inflow);
            for (&(c, s), share) in b.faces.iter().zip(&shares) {
                let (is_u, k, into) = self.breach_face(c, s);
                let h = self.depth(w, c);
                let vel = match *inflow {
                    Inflow::Level(a, z) => {
                        let outside = a + (z - a) * frac;
                        let hf = (outside.max(w.eta[c]) - self.bed[c].unwrap_or(outside)).max(0.0);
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
                        let flow = q * share;
                        direct.push((is_u, k, into * flow));
                        flow / (h.max(H_MIN) * dx)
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
            if b.on_bank() || !matches!(inflow, Inflow::Level(..)) {
                continue;
            }
            for &(c, s) in &b.faces {
                let (is_u, k, into) = self.breach_face(c, s);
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
            for i in 1..nx {
                let k = j * (nx + 1) + i;
                let (l, r) = (self.cell(i - 1, j), self.cell(i, j));
                let h = if w.u[k] > 0.0 {
                    self.depth(w, l)
                } else {
                    self.depth(w, r)
                };
                fu[k] = w.u[k] * h * dx;
            }
        }
        for j in 1..ny {
            for i in 0..nx {
                let k = j * nx + i;
                let (l, r) = (self.cell(i, j - 1), self.cell(i, j));
                let h = if w.v[k] > 0.0 {
                    self.depth(w, l)
                } else {
                    self.depth(w, r)
                };
                fv[k] = w.v[k] * h * dx;
            }
        }
        for &(is_u, k, h) in &outside_h {
            if is_u {
                fu[k] = w.u[k] * h * dx;
            } else {
                fv[k] = w.v[k] * h * dx;
            }
        }
        for &(is_u, k, f) in &direct {
            if is_u {
                fu[k] = f;
            } else {
                fv[k] = f;
            }
        }
        (fu, fv)
    }

    /// One semi-implicit step's face flows (m³/s): the free surface taken at
    /// the step's end, weighted `THETA`, as Casulli (1990,
    /// ref:casulli1990) takes it. Each interior face's velocity is its
    /// explicit part (advection, the wind, the old level's share of the
    /// slope, friction and drag taken implicitly) less the new levels'
    /// slope, `u = F - a (eta_r - eta_l)`; its flow is that times the
    /// upwind depth at the step's start. Put into each cell's continuity,
    /// the new levels solve one symmetric, positive definite system,
    /// solved by conjugate gradients (`solve_levels`). A bank's weir flow
    /// is taken implicitly too, about the cell's old level: its slope is the
    /// steeper of the weir law's and of the secant to the level outside, so
    /// a cell alone never passes the level outside. A breach given a flux
    /// passes it as the explicit step does.
    #[allow(
        clippy::too_many_lines,
        clippy::needless_range_loop,
        clippy::too_many_arguments,
        clippy::items_after_statements
    )]
    fn semi_implicit_fluxes(
        &self,
        w: &mut Water,
        act: &Active,
        step: f64,
        frac: f64,
        breaches: &[Breach],
        inflows: &[Inflow],
        tau: (f64, f64),
    ) -> (Vec<f64>, Vec<f64>) {
        let dx = self.dx;
        let n = self.bed.len();
        let (u_old, v_old) = (w.u.clone(), w.v.clone());
        // The system: per cell its diagonal and right side; off the diagonal
        // each active interior face's coupling `step c`.
        let mut diag = vec![0.0; n];
        let mut rhs = vec![0.0; n];
        for &c in &act.cells {
            diag[c] = dx * dx;
            rhs[c] = dx * dx * w.eta[c];
        }
        let mut couple: Vec<(usize, usize, f64)> = Vec::new();
        let mut interior =
            |is_u: bool, l: usize, r: usize, k: usize, rhs: &mut [f64], diag: &mut [f64]| {
                let Some(p) = self.momentum_parts(w, &u_old, &v_old, l, r, k, is_u, tau) else {
                    return (0.0, 0.0, 0.0);
                };
                let den = 1.0 + step * p.resist;
                let slope = (w.eta[r] - w.eta[l]) / dx;
                let f = (p.vel + step * (-p.advect + p.stress - G * (1.0 - THETA) * slope)) / den;
                let a = G * THETA * step / (dx * den);
                let h = if f > 0.0 {
                    self.depth(w, l)
                } else if f < 0.0 {
                    self.depth(w, r)
                } else {
                    self.depth(w, l).max(self.depth(w, r))
                };
                let (flux, c) = (dx * h * f, dx * h * a);
                rhs[l] -= step * flux;
                rhs[r] += step * flux;
                if c > 0.0 {
                    diag[l] += step * c;
                    diag[r] += step * c;
                    couple.push((l, r, step * c));
                }
                (f, a, h)
            };
        // Per interior face: its explicit velocity F, a, and the upwind depth.
        let star_u: Vec<(f64, f64, f64)> = act
            .u
            .iter()
            .map(|&(k, l, r)| interior(true, l, r, k, &mut rhs, &mut diag))
            .collect();
        let star_v: Vec<(f64, f64, f64)> = act
            .v
            .iter()
            .map(|&(k, l, r)| interior(false, l, r, k, &mut rhs, &mut diag))
            .collect();
        // Breach faces. Each is (is_u, face, into, cell, how): its flow into
        // the cell is `q0 - s (eta_new - eta_old)` (a bank's weir), or
        // `star + c (outside - eta_new)` (an opening on a level), or fixed.
        enum Way {
            Fixed(f64),
            Weir {
                q0: f64,
                s: f64,
                old: f64,
            },
            Open {
                star: f64,
                c: f64,
                h: f64,
                f: f64,
                a: f64,
                outside: f64,
            },
        }
        let mut ways: Vec<(bool, usize, f64, usize, Way)> = Vec::new();
        for (b, inflow) in breaches.iter().zip(inflows) {
            if b.on_bank() {
                let given = match *inflow {
                    Inflow::Level(..) => None,
                    _ => Some(self.bank_flows(w, b, *inflow, frac, step)),
                };
                for (f, &(c, s)) in b.faces.iter().enumerate() {
                    let (is_u, k, into) = self.breach_face(c, s);
                    let way = if let Some(g) = &given {
                        Way::Fixed(g[f])
                    } else {
                        let Inflow::Level(lo, hi) = *inflow else {
                            unreachable!()
                        };
                        let outside = lo + (hi - lo) * frac;
                        let sill = self.sill(b, f);
                        let q0 = dx * weir_flow(outside, w.eta[c], sill);
                        let eps = 1e-4;
                        let d = (q0 - dx * weir_flow(outside, w.eta[c] + eps, sill)) / eps;
                        let gap = outside - w.eta[c];
                        let secant = if gap.abs() > 1e-12 { q0 / gap } else { 0.0 };
                        // While the weir runs free over the whole step (the low side
                        // below two thirds of the head), the weir's own slope; once
                        // it may drown, the secant to the level outside too, so the
                        // cell cannot pass that level.
                        let moved = q0.abs() * step / (dx * dx);
                        let free = if gap > 0.0 {
                            w.eta[c] + moved <= sill + 2.0 * (outside - sill) / 3.0
                        } else {
                            outside <= sill || w.eta[c] - moved >= sill + 1.5 * (outside - sill)
                        };
                        let s_max = 100.0 * dx * dx / step;
                        Way::Weir {
                            q0,
                            s: if free { d } else { d.max(secant) }.clamp(0.0, s_max),
                            old: w.eta[c],
                        }
                    };
                    ways.push((is_u, k, into, c, way));
                }
                continue;
            }
            let shares = self.shares(w, b, *inflow);
            for (&(c, s), share) in b.faces.iter().zip(&shares) {
                let (is_u, k, into) = self.breach_face(c, s);
                let h_in = self.depth(w, c);
                let way = match *inflow {
                    Inflow::Level(lo, hi) => {
                        let outside = lo + (hi - lo) * frac;
                        let bed = self.bed[c].unwrap_or(outside);
                        let hf = (outside.max(w.eta[c]) - bed).max(0.0);
                        if hf < H_MIN {
                            Way::Fixed(0.0)
                        } else {
                            let prev = if is_u { u_old[k] } else { v_old[k] } * into;
                            let nn = self.manning[c];
                            let den = 1.0 + step * G * nn * nn * prev.abs() / hf.powf(4.0 / 3.0);
                            let f =
                                (prev + step * G * (1.0 - THETA) * (outside - w.eta[c]) / dx) / den;
                            let a = G * THETA * step / (dx * den);
                            // Into the basin it takes the outside's depth, out of it the cell's.
                            let h = if f + a * (outside - w.eta[c]) > 0.0 {
                                (outside - bed).max(h_in)
                            } else {
                                h_in
                            };
                            Way::Open {
                                star: dx * h * (f + a * outside),
                                c: dx * h * a,
                                h,
                                f,
                                a,
                                outside,
                            }
                        }
                    }
                    Inflow::Flux(q) | Inflow::FluxAt(q, _) => Way::Fixed(q * share),
                };
                ways.push((is_u, k, into, c, way));
            }
        }
        for (_, _, _, c, way) in &ways {
            match *way {
                Way::Fixed(q) => rhs[*c] += step * q,
                Way::Weir { q0, s, old } => {
                    diag[*c] += step * s;
                    rhs[*c] += step * (q0 + s * old);
                }
                Way::Open { star, c: cc, .. } => {
                    diag[*c] += step * cc;
                    rhs[*c] += step * star;
                }
            }
        }
        let eta = self.solve_levels(&diag, &couple, &rhs, &w.eta);
        // The faces' flows at the new levels.
        let mut fu = vec![0.0; w.u.len()];
        let mut fv = vec![0.0; w.v.len()];
        for (&(k, l, r), &(f, a, h)) in act.u.iter().zip(&star_u) {
            w.u[k] = f - a * (eta[r] - eta[l]);
            fu[k] = dx * h * w.u[k];
        }
        for (&(k, l, r), &(f, a, h)) in act.v.iter().zip(&star_v) {
            w.v[k] = f - a * (eta[r] - eta[l]);
            fv[k] = dx * h * w.v[k];
        }
        for (is_u, k, into, c, way) in ways {
            let q = match way {
                Way::Fixed(q) => q,
                // As the system took it, so the levels and the flows agree.
                Way::Weir { q0, s, old } => q0 - s * (eta[c] - old),
                Way::Open {
                    h, f, a, outside, ..
                } => dx * h * (f + a * (outside - eta[c])),
            };
            let vel = into * q / (self.depth(w, c).max(H_MIN) * dx);
            if is_u {
                w.u[k] = vel;
                fu[k] = into * q;
            } else {
                w.v[k] = vel;
                fv[k] = into * q;
            }
        }
        (fu, fv)
    }

    /// The new levels of a semi-implicit step: `diag[c] eta_c - sum over
    /// its faces of coupling eta_neighbour = rhs[c]`, by conjugate gradients
    /// preconditioned by the diagonal, from the old levels. Land cells keep
    /// their level.
    fn solve_levels(
        &self,
        diag: &[f64],
        couple: &[(usize, usize, f64)],
        rhs: &[f64],
        start: &[f64],
    ) -> Vec<f64> {
        // On the cells in the system only (a basin's grid is mostly land).
        let mut index = vec![usize::MAX; diag.len()];
        let cells: Vec<usize> = (0..diag.len()).filter(|&c| diag[c] > 0.0).collect();
        for (k, &c) in cells.iter().enumerate() {
            index[c] = k;
        }
        let m = cells.len();
        let d: Vec<f64> = cells.iter().map(|&c| diag[c]).collect();
        let links: Vec<(usize, usize, f64)> = couple
            .iter()
            .filter(|&&(l, r, _)| index[l] != usize::MAX && index[r] != usize::MAX)
            .map(|&(l, r, k)| (index[l], index[r], k))
            .collect();
        let apply = |x: &[f64], y: &mut [f64]| {
            for k in 0..m {
                y[k] = d[k] * x[k];
            }
            for &(l, r, k) in &links {
                y[l] -= k * x[r];
                y[r] -= k * x[l];
            }
        };
        let mut x: Vec<f64> = cells.iter().map(|&c| start[c]).collect();
        let mut ap = vec![0.0; m];
        apply(&x, &mut ap);
        let mut r: Vec<f64> = (0..m).map(|k| rhs[cells[k]] - ap[k]).collect();
        let mut z: Vec<f64> = (0..m).map(|k| r[k] / d[k]).collect();
        let mut p = z.clone();
        let mut rz: f64 = r.iter().zip(&z).map(|(a, b)| a * b).sum();
        // Converged when no cell's level is off by more than a micrometre's water.
        let tol = 1e-6 * self.dx * self.dx;
        for _ in 0..4 * m.max(50) {
            if r.iter().fold(0.0_f64, |mx, v| mx.max(v.abs())) < tol {
                break;
            }
            apply(&p, &mut ap);
            let pap: f64 = p.iter().zip(&ap).map(|(a, b)| a * b).sum();
            if pap <= 0.0 {
                break;
            }
            let alpha = rz / pap;
            for k in 0..m {
                x[k] += alpha * p[k];
                r[k] -= alpha * ap[k];
                z[k] = r[k] / d[k];
            }
            let rz_new: f64 = r.iter().zip(&z).map(|(a, b)| a * b).sum();
            let beta = rz_new / rz;
            rz = rz_new;
            for k in 0..m {
                p[k] = z[k] + beta * p[k];
            }
        }
        let mut out = start.to_vec();
        for (k, &c) in cells.iter().enumerate() {
            out[c] = x[k];
        }
        out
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
        let Some(p) = self.momentum_parts(w, u, v, l, r, k, is_u, tau) else {
            return 0.0;
        };
        let slope = (w.eta[r] - w.eta[l]) / self.dx;
        (p.vel + dt * (-p.advect - G * slope + p.stress)) / (1.0 + dt * p.resist)
    }

    /// An interior face's momentum but for the level's slope: its velocity
    /// now, its advection and the wind's push (m/s²), and its friction and
    /// drag per unit velocity (1/s); none where the face carries no flow.
    #[allow(clippy::too_many_arguments)]
    fn momentum_parts(
        &self,
        w: &Water,
        u: &[f64],
        v: &[f64],
        l: usize,
        r: usize,
        k: usize,
        is_u: bool,
        tau: (f64, f64),
    ) -> Option<Parts> {
        let (Some(bl), Some(br)) = (self.bed[l], self.bed[r]) else {
            return None;
        };
        let top = w.eta[l].max(w.eta[r]);
        let hf = top - bl.max(br);
        if hf < H_MIN || (self.depth(w, l) < H_MIN && self.depth(w, r) < H_MIN) {
            return None;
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
        let stress = if is_u { tau.0 } else { tau.1 } / (RHO_WATER * hf);
        let speed = (vel * vel + cross * cross).sqrt();
        let n = f64::midpoint(self.manning[l], self.manning[r]);
        let veg = |c: usize| self.kind[c].map_or(0.0, |k| self.vegetation[k].drag * self.cover[c]);
        let resist = G * n * n * speed / hf.powf(4.0 / 3.0) + f64::midpoint(veg(l), veg(r)) * speed;
        Some(Parts {
            vel,
            advect,
            stress,
            resist,
        })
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
            scheme: Scheme::default(),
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
    fn agreed_discharge_reaches_dry_and_shallow_openings() {
        for scheme in [Scheme::Explicit, Scheme::SemiImplicit] {
            for (a, b) in [(0.0, 0.0), (0.005, 0.005), (0.005, 0.02), (0.3, 0.3)] {
                let mut g = basin(1, 2, 10.0, a, 0.03);
                g.scheme = scheme;
                g.bed[1] = Some(-b);
                let ports = [Breach::open(0, vec![(0, Side::West), (1, Side::West)])];
                for inflow in [Inflow::Flux(0.05), Inflow::FluxAt(0.05, 0.15)] {
                    let mut w = g.at_rest(0.0);
                    let start = g.volume(&w);
                    let f = g.advance(&mut w, 30.0, &ports, &[inflow], (0.0, 0.0));
                    assert!((g.volume(&w) - start - 1.5).abs() < 1e-10);
                    assert!((f.mean[0] - 0.05).abs() < 1e-12);
                    assert!((f.faces[0] + f.faces[2] - 1.5).abs() < 1e-10);
                }
            }
        }
    }

    #[test]
    fn dry_opening_fills_at_the_lowest_bed_and_cannot_give_more_than_it_holds() {
        for scheme in [Scheme::Explicit, Scheme::SemiImplicit] {
            let mut g = basin(1, 2, 10.0, 0.0, 0.03);
            g.scheme = scheme;
            g.bed[1] = Some(1.0);
            let ports = [Breach::open(0, vec![(0, Side::West), (1, Side::West)])];
            let mut w = g.at_rest(0.0);
            let fill = g.advance(
                &mut w,
                1.0,
                &ports,
                &[Inflow::FluxAt(0.05, 0.15)],
                (0.0, 0.0),
            );
            assert!((fill.faces[0] - 0.05).abs() < 1e-12);
            assert!(fill.faces[2].abs() < 1e-12);
            let draw = g.advance(&mut w, 1.0, &ports, &[Inflow::Flux(-0.5)], (0.0, 0.0));
            assert!((draw.mean[0] + 0.05).abs() < 1e-12);
            assert!(g.volume(&w) < 1e-12);
            let dry = g.advance(&mut w, 1.0, &ports, &[Inflow::Flux(-0.5)], (0.0, 0.0));
            assert!(dry.mean[0].abs() < 1e-12);
        }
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

    #[test]
    fn the_semi_implicit_step_floods_ground_as_the_explicit_one_does_in_a_tenth_of_the_steps() {
        // #174: the same bank overtopped for four hours, each scheme. The semi-implicit
        // step is not held by the gravity wave, so it takes far fewer steps.
        let (mut g, b) = floodplain();
        let mut runs = Vec::new();
        for scheme in [Scheme::Explicit, Scheme::SemiImplicit] {
            g.scheme = scheme;
            let mut w = g.at_rest_through(1.5, std::slice::from_ref(&b));
            let (mut levels, mut steps) = (Vec::new(), 0);
            for _ in 0..48 {
                let q = g.advance(
                    &mut w,
                    300.0,
                    std::slice::from_ref(&b),
                    &[Inflow::Level(2.3, 2.3)],
                    (0.0, 0.0),
                );
                steps += q.substeps;
                levels.push(w.eta.iter().sum::<f64>() / w.eta.len() as f64);
            }
            runs.push((levels, steps));
        }
        let ((explicit, n_e), (semi, n_s)) = (&runs[0], &runs[1]);
        for (k, (a, b)) in explicit.iter().zip(semi).enumerate() {
            assert!(
                (a - b).abs() < 0.06,
                "after {} min: {a} against {b}",
                5 * (k + 1)
            );
        }
        assert!((semi[47] - 2.3).abs() < 0.001, "settles at {}", semi[47]);
        assert!(*n_s * 8 < *n_e, "{n_s} steps against {n_e}");
    }

    #[test]
    fn a_seiche_keeps_its_period_on_long_semi_implicit_steps() {
        // As `a_seiche_sloshes_at_its_textbook_period`, but advanced 300 s at a time:
        // the semi-implicit step takes a few cells' travel of the wave at once.
        let (nx, dx, depth) = (100, 100.0, 5.0);
        let g = basin(nx, 1, dx, depth, 0.0);
        let mut w = g.at_rest(0.0);
        let len = nx as f64 * dx;
        for (i, eta) in w.eta.iter_mut().enumerate() {
            let x = (i as f64 + 0.5) * dx;
            *eta = 0.01 * (std::f64::consts::PI * x / len).cos();
        }
        let period = 2.0 * len / (G * depth).sqrt();
        let (mut crossings, mut prev, mut t, mut most) = (Vec::new(), w.eta[0], 0.0, 0.0_f64);
        while t < 2.2 * period {
            let q = g.advance(&mut w, 60.0, &[], &[], (0.0, 0.0));
            assert!(q.substeps <= 2, "{} steps in a minute", q.substeps);
            t += 60.0;
            if prev.signum() != w.eta[0].signum() {
                crossings.push(t);
            }
            prev = w.eta[0];
            if t > period {
                most = most.max(w.eta[0].abs());
            }
        }
        let measured = crossings[3] - crossings[1];
        assert!(
            (measured - period).abs() < 0.05 * period,
            "period {measured} s against {period} s"
        );
        // Damped a little (theta above 1/2), never grown.
        assert!(most < 0.01, "the slosh grew to {most}");
    }

    #[test]
    #[allow(clippy::needless_range_loop)]
    fn each_cell_changes_by_exactly_the_water_its_faces_passed() {
        // #174: what our transport block and parcels take from a basin, cell by cell.
        let (g, b) = floodplain();
        for scheme in [Scheme::SemiImplicit, Scheme::Explicit] {
            let g = Grid {
                scheme,
                ..g.clone()
            };
            let mut w = g.at_rest_through(1.5, std::slice::from_ref(&b));
            for level in [2.6, 2.6, 2.1, 1.8] {
                let before: Vec<f64> = (0..g.bed.len()).map(|c| g.depth(&w, c)).collect();
                let q = g.advance(
                    &mut w,
                    900.0,
                    std::slice::from_ref(&b),
                    &[Inflow::Level(level, level)],
                    (0.0, 0.0),
                );
                let nu = (g.nx + 1) * g.ny;
                for c in 0..g.bed.len() {
                    let (i, j) = (c % g.nx, c / g.nx);
                    let net = q.faces[j * (g.nx + 1) + i] - q.faces[j * (g.nx + 1) + i + 1]
                        + q.faces[nu + j * g.nx + i]
                        - q.faces[nu + (j + 1) * g.nx + i];
                    let held = (g.depth(&w, c) - before[c]) * g.dx * g.dx;
                    assert!(
                        (held - net).abs() < 1e-6,
                        "{scheme:?} cell {c}: {held} against {net}"
                    );
                }
                let through: f64 = b
                    .faces
                    .iter()
                    .map(|&(c, s)| {
                        let (is_u, k, into) = g.breach_face(c, s);
                        into * q.faces[if is_u { k } else { nu + k }]
                    })
                    .sum();
                assert!((through - 900.0 * q.mean[0]).abs() < 1e-6 * through.abs().max(1.0));
            }
        }
    }
}
