//! A flooded area as a block in the network: a 2D shallow-water basin
//! (`crate::shallow2d`) joined to nodes through breaches. The network sees
//! only its breaches' flows, as it does any element's.
//!
//! The 2D water moves on its own short steps, so it is joined to the
//! network's step in two passes:
//! 1. **Predict** (before Newton's iterations): the basin is run over the
//!    step with each breach given its node's level at the step's start. That
//!    gives each breach's flow at the run's end.
//! 2. **Solve** (in the iterations): a breach's flow is the predicted run's
//!    mean flow, corrected for its node's level differing from the start's
//!    by how the basin's step answers a level (measured by running the
//!    prediction again with the level a little higher).
//! 3. **Advance** (after convergence): the basin is run again from the step's
//!    start with each breach given exactly the flow the network's channels
//!    gave it over the step: the network counts a flow at a node at each
//!    step's new time and weights it by theta in time, so that is the
//!    breach's flow weighted the same way. So the water the network passed
//!    is the water the basin received. If the basin cannot supply a
//!    withdrawal, fix its discharges at the values actually delivered
//!    and solve the river again before accepting the step.
//!
//! It keeps a running count of the water each of its faces has passed
//! (`passed`), so what carries a substance through it (our transport block,
//! parcels) takes each step's water cell by cell, the step's water through
//! each face the difference of two counts, however many parts the step was
//! taken in (#174).

use super::{Context, Element, Linear};
use crate::shallow2d::{Breach, Grid, Inflow, Water};

/// The rise, m, by which the predictor's level is raised to measure how the
/// basin's step answers its node's level.
const PROBE_M: f64 = 0.01;

/// A flooded area. Its unknowns are each breach's flow into it, m³/s. After
/// them it keeps, per breach: the predicted flow at the step's end, the level assumed at
/// the step's end, the node's level at the step's start, and the
/// conductance; then the basin's levels and velocities; then the water each
/// face has passed since the start, m³ (`Flows::faces`' order).
#[derive(Debug, Clone)]
pub struct Flooded {
    pub grid: Grid,
    pub breaches: Vec<Breach>,
    /// Parameters giving the wind east and north at 10 m, m/s, if any.
    pub wind: Option<(usize, usize)>,
}

/// Where a flooded area's water goes, cell by cell (#174): the cells with a
/// bed, the faces between two of them, and the breaches' faces. Faces are
/// counted in `Flows::faces`' order.
#[derive(Debug, Clone, PartialEq)]
pub struct Layout {
    /// Each cell with a bed, by its grid number.
    pub cells: Vec<usize>,
    /// Each face between two cells with a bed: its face number, and the
    /// two cells (indices into `cells`) west and east, or south and north.
    pub faces: Vec<(usize, usize, usize)>,
    /// Each breach face: its face number, its breach, its cell (an index
    /// into `cells`) and its sign into the basin (+1 where water passing
    /// east or north comes in).
    pub breach_faces: Vec<(usize, usize, usize, f64)>,
}

impl Flooded {
    fn k(&self) -> usize {
        self.breaches.len()
    }

    fn faces_total(&self) -> usize {
        let (nx, ny) = (self.grid.nx, self.grid.ny);
        (nx + 1) * ny + nx * (ny + 1)
    }

    fn passed_at(&self) -> usize {
        5 * self.k() + self.grid.bed.len() + self.faces_total()
    }

    /// Where its water goes, cell by cell.
    #[must_use]
    pub fn layout(&self) -> Layout {
        let g = &self.grid;
        let (nx, ny) = (g.nx, g.ny);
        let mut index = vec![usize::MAX; g.bed.len()];
        let mut cells = Vec::new();
        for (c, b) in g.bed.iter().enumerate() {
            if b.is_some() {
                index[c] = cells.len();
                cells.push(c);
            }
        }
        let mut breach_faces = Vec::new();
        let mut on_breach = std::collections::HashSet::new();
        for (bi, b) in self.breaches.iter().enumerate() {
            for &(c, s) in &b.faces {
                let (is_u, k, into) = g.breach_face_of(c, s);
                let f = if is_u { k } else { (nx + 1) * ny + k };
                on_breach.insert(f);
                breach_faces.push((f, bi, index[c], into));
            }
        }
        let mut faces = Vec::new();
        for j in 0..ny {
            for i in 1..nx {
                let (l, r) = (j * nx + i - 1, j * nx + i);
                let f = j * (nx + 1) + i;
                if index[l] != usize::MAX && index[r] != usize::MAX && !on_breach.contains(&f) {
                    faces.push((f, index[l], index[r]));
                }
            }
        }
        for j in 1..ny {
            for i in 0..nx {
                let (l, r) = ((j - 1) * nx + i, j * nx + i);
                let f = (nx + 1) * ny + j * nx + i;
                if index[l] != usize::MAX && index[r] != usize::MAX && !on_breach.contains(&f) {
                    faces.push((f, index[l], index[r]));
                }
            }
        }
        Layout {
            cells,
            faces,
            breach_faces,
        }
    }

    /// Its water now, cell by cell (m³, `Layout::cells`' order), and the
    /// water each face has passed since the start (m³, east or north;
    /// `Layout::faces`, then `Layout::breach_faces`).
    #[must_use]
    pub fn cell_water(&self, own: &[f64], layout: &Layout) -> (Vec<f64>, Vec<f64>) {
        let w = self.water(own);
        let area = self.grid.dx * self.grid.dx;
        let held = layout
            .cells
            .iter()
            .map(|&c| self.grid.bed[c].map_or(0.0, |b| (w.eta[c] - b).max(0.0)) * area)
            .collect();
        let at = self.passed_at();
        let passed = layout
            .faces
            .iter()
            .map(|f| f.0)
            .chain(layout.breach_faces.iter().map(|f| f.0))
            .map(|f| own.get(at + f).copied().unwrap_or(0.0))
            .collect();
        (held, passed)
    }

    fn water(&self, own: &[f64]) -> Water {
        let base = 5 * self.k();
        let n = self.grid.bed.len();
        let nu = (self.grid.nx + 1) * self.grid.ny;
        let nv = self.grid.nx * (self.grid.ny + 1);
        Water {
            eta: own[base..base + n].to_vec(),
            u: own[base + n..base + n + nu].to_vec(),
            v: own[base + n + nu..base + n + nu + nv].to_vec(),
        }
    }

    fn store(&self, own: &mut [f64], w: &Water) {
        let base = 5 * self.k();
        let (n, nu) = (w.eta.len(), w.u.len());
        own[base..base + n].copy_from_slice(&w.eta);
        own[base + n..base + n + nu].copy_from_slice(&w.u);
        own[base + n + nu..base + n + nu + w.v.len()].copy_from_slice(&w.v);
    }

    // Another basin can force a new node solve. Always integrate from
    // the start of this step, including the accumulated face volumes.
    fn route(&self, own: &mut [f64], old: &[f64], dt: f64, theta: f64, params: &[f64]) -> Vec<f64> {
        let mut w = self.water(old);
        let k = self.k();
        let inflows: Vec<Inflow> = (0..k)
            .map(|i| Inflow::FluxAt(theta * own[i] + (1.0 - theta) * old[i], own[3 * k + i]))
            .collect();
        let flows = self
            .grid
            .advance(&mut w, dt, &self.breaches, &inflows, self.wind(params));
        self.store(own, &w);
        let at = self.passed_at();
        for ((p, start), f) in own[at..].iter_mut().zip(&old[at..]).zip(&flows.faces) {
            *p = start + f;
        }
        flows.mean
    }

    /// Run the agreed transfers. If a donor ran short, bind every
    /// opening of this basin to the same conservative 2D trajectory.
    /// Return true when the river has to solve again with these flows.
    pub(super) fn constrain(
        &self,
        own: &mut [f64],
        old: &[f64],
        dt: f64,
        theta: f64,
        params: &[f64],
    ) -> bool {
        let actual = self.route(own, old, dt, theta, params);
        // Compare integrated volumes (m³), allowing for roundoff when
        // accumulating the basin's short steps, including at zero flow.
        let limited = actual.iter().enumerate().any(|(i, &q)| {
            let wanted = theta * own[i] + (1.0 - theta) * old[i];
            (q - wanted).abs() * dt > 1e-10 * (wanted.abs() * dt).max(1.0)
        });
        if limited {
            let k = self.k();
            for (i, q) in actual.into_iter().enumerate() {
                // The unknown is an end flow. Match its weighted mean,
                // leaving the current iterate for Newton to correct.
                own[k + i] = (q - (1.0 - theta) * old[i]) / theta;
                own[4 * k + i] = 0.0;
            }
        }
        limited
    }

    fn wind(&self, params: &[f64]) -> (f64, f64) {
        self.wind.map_or((0.0, 0.0), |(a, b)| {
            (
                params.get(a).copied().unwrap_or(0.0),
                params.get(b).copied().unwrap_or(0.0),
            )
        })
    }
}

impl Element for Flooded {
    fn nodes(&self) -> Vec<usize> {
        self.breaches.iter().map(|b| b.node).collect()
    }

    fn size(&self) -> usize {
        self.k()
    }

    fn node_flows(&self) -> Vec<(usize, usize, f64)> {
        self.breaches
            .iter()
            .enumerate()
            .map(|(i, b)| (b.node, i, 1.0))
            .collect()
    }

    fn at_rest(&self, level: f64) -> Vec<f64> {
        // Ground behind a bank starts dry; open water joined to the node, full.
        let w = self.grid.at_rest_through(level, &self.breaches);
        let k = self.k();
        let mut own = vec![0.0; 5 * k + w.eta.len() + w.u.len() + w.v.len() + self.faces_total()];
        for i in 0..k {
            own[2 * k + i] = level;
            own[3 * k + i] = level;
        }
        self.store(&mut own, &w);
        own
    }

    fn linearize(
        &self,
        own: &[f64],
        old: &[f64],
        z: &dyn Fn(usize) -> f64,
        ctx: &Context,
        out: &mut Linear,
    ) {
        let _ = (old, ctx);
        let k = self.k();
        for (i, b) in self.breaches.iter().enumerate() {
            let (end, assumed, g) = (own[k + i], own[2 * k + i], own[4 * k + i]);
            out.residual.push(own[i] - end - g * (z(b.node) - assumed));
            out.d_own.push((i, i, 1.0));
            out.d_node.push((i, b.node, -g));
        }
    }

    fn volume(&self, own: &[f64]) -> f64 {
        self.grid.volume(&self.water(own))
    }

    fn predict(&self, own: &mut [f64], z: &dyn Fn(usize) -> f64, dt: f64, params: &[f64]) {
        // Each breach's mean flow over the step with its node's level held at
        // the step's start, and again held a little higher: their difference
        // is how the basin's step answers its node's level, the slope the
        // network needs. Means, not the flow at the step's last instant: a
        // small basin sloshes on a period near the network's step, and the
        // last instant mostly measures where the slosh is.
        let k = self.k();
        let levels: Vec<f64> = self.breaches.iter().map(|b| z(b.node)).collect();
        let run = |rise: f64| {
            let mut w = self.water(own);
            let inflows: Vec<Inflow> = levels
                .iter()
                .map(|&l| Inflow::Level(l + rise, l + rise))
                .collect();
            self.grid
                .advance(&mut w, dt, &self.breaches, &inflows, self.wind(params))
                .mean
        };
        let (base, raised) = (run(0.0), run(PROBE_M));
        for i in 0..k {
            own[k + i] = base[i];
            own[2 * k + i] = levels[i];
            own[3 * k + i] = levels[i];
            own[4 * k + i] = ((raised[i] - base[i]) / PROBE_M).max(0.0);
        }
    }

    fn advance(&self, own: &mut [f64], old: &[f64], dt: f64, theta: f64, params: &[f64]) {
        self.route(own, old, dt, theta, params);
    }

    fn as_flooded(&self) -> Option<&Flooded> {
        Some(self)
    }
}
