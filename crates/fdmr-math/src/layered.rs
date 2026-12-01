//! Layered flow along channels: a salt wedge's block (#179,
//! docs/design/salt-wedge.md), with any number of layers stacked in each
//! channel, the top one under the wind.
//!
//! Each layer k (1 the top) has its own cross-sectional area `a_k`, velocity
//! `u_k` and salt. Its continuity and momentum are the two-layer equations of
//! Schijf and Schönfeld (1953, ref:schijf1953, p. 322) carried to N layers, in
//! channels of irregular section as Krvavica et al. (2017, ref:krvavica2017,
//! eqs. 1-10) write them:
//!
//! ```text
//! ∂a_k/∂t + ∂(a_k u_k)/∂x = w_e,k+½ B − w_e,k−½ B
//! ∂u_k/∂t + u_k ∂u_k/∂x = −(1/ρ_k) ∂p/∂x |at the layer's level
//!                          − τ_i,k−½ B/(ρ a_k) + τ_i,k+½ B/(ρ a_k)
//!                          − g n² |u_k| u_k P_k^(4/3) / a_k^(4/3)
//!                          + w_e,k+½ B (u_k+1 − u_k)/a_k
//!                          + τ_wind B_s/(ρ a_1)            (the top layer only)
//! ```
//!
//! - **The pressure** is hydrostatic through the layers, each at the
//!   density of its own salt (UNESCO's equation of state at one atmosphere,
//!   ref:unesco1981). A layer is pushed by the difference in pressure between
//!   neighbouring cells at the layer's own mean level. This is exact for
//!   layers of uniform density, the two-layer pressure terms of Schijf and
//!   Schönfeld, and it keeps the push a salt gradient along a layer gives.
//! - **Between layers** the stress is quadratic in their velocities'
//!   difference, `τ_i = ρ c_i |Δu| Δu` (Schijf and Schönfeld, p. 322;
//!   Krvavica et al.'s `λ_i`, eq. 10). Entrainment carries water up at
//!   `w_e = E |Δu|` with the lower layer's salt and momentum (Fischer 1975,
//!   ref:fischer1975pp917, eq. 1). An exchange velocity `k_s` moves salt both
//!   ways without moving water; where the layers' shear passes the long-wave
//!   limit, `Δu² > g' (h_k + h_k+1)` (the double-critical velocity of
//!   Schijf and Schönfeld, pp. 324-326), it is raised by `k_mix` and the cell
//!   is counted as unstable.
//! - **Banks and bed** hold each layer by Manning's law over the wetted
//!   perimeter it touches; the lowest occupied layer also has the bed.
//! - **The wind** pushes the top layer, `ρ_air C_D |W| W` along the channel
//!   with the drag coefficient of Wu (1982, ref:wu1982wind), as the flooded
//!   area's block does (`shallow2d`).
//!
//! **The scheme**, the 2D block's (`shallow2d`) carried to layers: areas and
//! salt at cell centres, velocities on the faces between cells (Arakawa's C
//! grid), stepped explicitly with momentum carried by first-order upwind
//! differences; the stresses between layers and on the bed are taken
//! implicitly, a tridiagonal system across the layers at each face. A layer's
//! area on a face is its upwind cell's, and a cell never gives a layer more
//! water than it holds, so areas stay at or above zero and a layer can vanish
//! (the wedge's toe) and come back. Water and salt are conserved exactly:
//! everything that crosses a port is summed, in and out apart. The step
//! keeps the fastest wave to a Courant number of `courant`.
//!
//! **Cells, faces and ports.** Cells are joined by faces into channels and
//! junctions: a junction is a cell with more than two faces. A face's
//! momentum is carried along its line from the faces before and after it,
//! none through a junction (as the network's junctions carry none). A port
//! is a face with the outside on one side: a level with a stack of layers
//! (the sea, or a network's node), a given inflow (a river) or a wall.

use crate::saint_venant::Section;
use crate::G;

/// Air density, kg/m³, for the wind's stress (as `shallow2d`).
const RHO_AIR: f64 = 1.2;
/// The least thickness, m, at which a layer carries flow on a face.
const H_MIN: f64 = 0.01;
/// The largest share of a cell-layer's water that entrainment or exchange
/// may move in one step: they cannot overshoot (FDMR's choice).
const MAX_SHARE: f64 = 0.5;
/// Seawater's density at one atmosphere, kg/m³, at practical salinity `s`
/// and temperature `t` (°C): the International Equation of State of
/// Seawater 1980 at zero pressure (UNESCO 1981, ref:unesco1981). It gives
/// 999.96675 kg/m³ at (0, 5 °C), 1027.67547 at (35, 5 °C) and 1023.34306 at
/// (35, 25 °C), the equation's check values (`tests`).
#[must_use]
pub fn density(s: f64, t: f64) -> f64 {
    let s = s.max(0.0);
    let rw = 999.842_594 + 6.793_952e-2 * t - 9.095_290e-3 * t.powi(2) + 1.001_685e-4 * t.powi(3)
        - 1.120_083e-6 * t.powi(4)
        + 6.536_332e-9 * t.powi(5);
    let a = 8.244_93e-1 - 4.0899e-3 * t + 7.6438e-5 * t.powi(2) - 8.2467e-7 * t.powi(3)
        + 5.3875e-9 * t.powi(4);
    let b = -5.724_66e-3 + 1.0227e-4 * t - 1.6546e-6 * t.powi(2);
    let c = 4.8314e-4;
    rw + a * s + b * s * s.sqrt() + c * s * s
}

/// The block's numbers, each a law's constant (the design's section 4).
#[derive(Debug, Clone, PartialEq)]
pub struct Params {
    /// How many layers, 1 or more.
    pub layers: usize,
    /// Manning's n on banks and bed, s/m^(1/3).
    pub manning: f64,
    /// The interfacial stress's coefficient `c_i` (Krvavica et al.'s `λ_i`).
    pub interfacial: f64,
    /// Entrainment: `w_e = E |Δu|`.
    pub entrainment: f64,
    /// Salt exchange between layers without water, m/s.
    pub exchange: f64,
    /// Added exchange where the layers' shear passes the long-wave limit, m/s.
    pub instability_exchange: f64,
    /// Each layer's dispersion length along the channel, m: the exchange
    /// flow `λ |Q| / dx` between neighbouring cells, as QUAL's.
    pub dispersion: f64,
    /// The water's temperature for its density, °C.
    pub temperature: f64,
    /// The step's Courant number on the fastest wave.
    pub courant: f64,
}

impl Default for Params {
    fn default() -> Self {
        Self {
            layers: 2,
            manning: 0.025,
            interfacial: 1e-3,
            entrainment: 0.0,
            exchange: 0.0,
            instability_exchange: 0.0,
            dispersion: 0.0,
            temperature: 10.0,
            courant: 0.7,
        }
    }
}

/// A cell: its section and its length along the channel, m.
#[derive(Debug, Clone)]
pub struct Cell {
    pub section: Section,
    pub length: f64,
}

/// One side of a face.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum End {
    Cell(usize),
    Port(usize),
}

/// A face between two cells, or a cell and a port. Flow from `from` to `to`
/// counts positive.
#[derive(Debug, Clone)]
pub struct Face {
    pub from: End,
    pub to: End,
    /// The distance between the two sides' centres, m (a port's centre is the face).
    pub dx: f64,
    /// The direction counted positive, degrees from north, for the wind.
    pub azimuth: f64,
    /// The faces before and after it along its line, for carrying momentum.
    pub prev: Option<usize>,
    pub next: Option<usize>,
}

/// What is outside a port over a step.
#[derive(Debug, Clone, PartialEq)]
pub enum Boundary {
    /// A level outside (m), the levels of the interfaces below the top layer
    /// (one fewer than the layers, top first; clamped between the bed and the
    /// level, so a level below the bed puts all the water in the layers
    /// above it) and each layer's salinity: the sea, or a network's node.
    Level {
        level: f64,
        interfaces: Vec<f64>,
        salinity: Vec<f64>,
    },
    /// A flow into the block, m³/s, into the top layer, at a salinity: a river.
    Flow { q: f64, salinity: f64 },
    /// No flow.
    Closed,
}

/// What crossed each port over an `advance`, in and out apart.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Totals {
    /// Water into the block, m³.
    pub volume_in: f64,
    /// Water out of the block, m³.
    pub volume_out: f64,
    /// Salt into the block (salinity × m³).
    pub salt_in: f64,
    /// Salt out of the block.
    pub salt_out: f64,
}

/// What an `advance` did.
#[derive(Debug, Clone, Default)]
pub struct Report {
    pub substeps: usize,
    /// Per port.
    pub ports: Vec<Totals>,
    /// Cell-steps where the layers' shear passed the long-wave limit.
    pub unstable: usize,
}

/// A column: its level, its interfaces, its layers' areas and densities and
/// salinities, and its section's widths and perimeters where needed.
#[derive(Debug, Clone, Default)]
struct Column {
    /// The top of each layer and the bottom of the last: levels[0] is the
    /// surface, levels[n] the bed.
    levels: Vec<f64>,
    area: Vec<f64>,
    rho: Vec<f64>,
    sal: Vec<f64>,
    /// The width at each level in `levels`.
    width: Vec<f64>,
    /// The wetted perimeter each layer touches (banks; the bed for the lowest).
    perim: Vec<f64>,
}

impl Column {
    /// The pressure at level `z` over g, kg/m² (the weight of water above).
    fn weight(&self, z: f64) -> f64 {
        let n = self.area.len();
        let mut w = 0.0;
        for k in 0..n {
            let top = self.levels[k];
            let bot = if k + 1 == n {
                f64::NEG_INFINITY
            } else {
                self.levels[k + 1]
            };
            let lo = bot.max(z);
            if top > lo {
                w += self.rho[k] * (top - lo);
            }
        }
        // Below the deepest occupied layer's bottom the column carries on at
        // the lowest layer's density (a face's neighbour may be deeper).
        w
    }

    fn mid(&self, k: usize) -> f64 {
        f64::midpoint(self.levels[k], self.levels[k + 1])
    }
}

/// The block: its cells, faces and ports, its numbers, and its state.
#[derive(Debug, Clone)]
pub struct Block {
    pub params: Params,
    cells: Vec<Cell>,
    faces: Vec<Face>,
    /// How many ports.
    ports: usize,
    /// The face of each port.
    port_face: Vec<usize>,
    /// Per cell, its faces.
    cell_faces: Vec<Vec<usize>>,
    /// Per cell and layer, the layer's cross-sectional area, m².
    area: Vec<Vec<f64>>,
    /// Per cell and layer, its salt: salinity × m³.
    salt: Vec<Vec<f64>>,
    /// Per face and layer, its velocity, m/s.
    u: Vec<Vec<f64>>,
    /// Per face and layer, the flow over the last substep, m³/s.
    q: Vec<Vec<f64>>,
    /// Per cell, its levels from the last substep (a start for the next).
    guess: Vec<Vec<f64>>,
}

/// A block that cannot be built.
#[derive(Debug, Clone, PartialEq)]
pub struct BlockError(pub String);

impl std::fmt::Display for BlockError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for BlockError {}

/// The level at which a section holds `area` below it, m, from a start near it.
fn level_at(section: &Section, area: f64, start: f64) -> f64 {
    let bed = section.bed();
    if area <= 0.0 {
        return bed;
    }
    let mut z = start.max(bed);
    for _ in 0..30 {
        let p = section.props(z);
        let dz = (area - p.area) / p.width.max(1e-6);
        z = (z + dz).max(bed);
        if dz.abs() < 1e-9 {
            return z;
        }
    }
    // Newton did not settle: bisect.
    let (mut lo, mut hi) = (bed, bed + 1.0);
    while section.props(hi).area < area {
        hi = bed + 2.0 * (hi - bed);
    }
    for _ in 0..80 {
        let m = f64::midpoint(lo, hi);
        if section.props(m).area < area {
            lo = m;
        } else {
            hi = m;
        }
    }
    f64::midpoint(lo, hi)
}

impl Block {
    /// A block of `cells` joined by `faces`, with `ports`. Each port must be
    /// on exactly one face, and every face must have a cell on at least one
    /// side.
    ///
    /// # Errors
    /// A face naming a cell or port that is not there, a port on no face or
    /// on two, a face between two ports, no layers, or a length that is not
    /// positive.
    pub fn new(
        params: Params,
        cells: Vec<Cell>,
        faces: Vec<Face>,
        ports: usize,
    ) -> Result<Self, BlockError> {
        let err = |s: &str| Err(BlockError(s.to_string()));
        if params.layers == 0 {
            return err("a block needs at least one layer");
        }
        if cells.iter().any(|c| c.length.is_nan() || c.length <= 0.0)
            || faces.iter().any(|f| f.dx.is_nan() || f.dx <= 0.0)
        {
            return err("cells' lengths and faces' distances must be positive");
        }
        let mut port_face = vec![usize::MAX; ports];
        let mut cell_faces = vec![Vec::new(); cells.len()];
        for (i, f) in faces.iter().enumerate() {
            if matches!((f.from, f.to), (End::Port(_), End::Port(_))) {
                return err("a face between two ports");
            }
            for e in [f.from, f.to] {
                match e {
                    End::Cell(c) if c < cells.len() => cell_faces[c].push(i),
                    End::Port(p) if p < ports => {
                        if port_face[p] != usize::MAX {
                            return err("a port on two faces");
                        }
                        port_face[p] = i;
                    }
                    _ => return err("a face names a cell or port that is not there"),
                }
            }
            if f.prev.is_some_and(|p| p >= faces.len()) || f.next.is_some_and(|p| p >= faces.len())
            {
                return err("a face's neighbour along its line is not there");
            }
        }
        if port_face.contains(&usize::MAX) {
            return err("a port on no face");
        }
        let n = params.layers;
        let nc = cells.len();
        let nf = faces.len();
        let guess = cells.iter().map(|c| vec![c.section.bed(); n + 1]).collect();
        Ok(Self {
            params,
            cells,
            faces,
            ports,
            port_face,
            cell_faces,
            area: vec![vec![0.0; n]; nc],
            salt: vec![vec![0.0; n]; nc],
            u: vec![vec![0.0; n]; nf],
            q: vec![vec![0.0; n]; nf],
            guess,
        })
    }

    /// Set every cell still, at `level`, its interfaces at `interfaces` (top
    /// first, one fewer than the layers, clamped as a `Boundary::Level`'s)
    /// and its layers at `salinity`.
    ///
    /// # Panics
    /// If `interfaces` or `salinity` has the wrong length.
    pub fn set_still(&mut self, level: f64, interfaces: &[f64], salinity: &[f64]) {
        let n = self.params.layers;
        assert!(
            interfaces.len() + 1 == n && salinity.len() == n,
            "one interface between each pair of layers, one salinity each"
        );
        for c in 0..self.cells.len() {
            let col = self.stack(&self.cells[c].section, level, interfaces, salinity);
            for k in 0..n {
                self.area[c][k] = col.area[k];
                self.salt[c][k] = col.area[k] * self.cells[c].length * salinity[k];
            }
            self.guess[c].clone_from(&col.levels);
        }
        for f in &mut self.u {
            f.fill(0.0);
        }
    }

    /// Set one cell's layers' areas (m²) and salinities.
    ///
    /// # Panics
    /// If the cell is not there or a slice has the wrong length.
    pub fn set_cell(&mut self, c: usize, area: &[f64], salinity: &[f64]) {
        let n = self.params.layers;
        assert!(
            area.len() == n && salinity.len() == n,
            "one value per layer"
        );
        for k in 0..n {
            self.area[c][k] = area[k].max(0.0);
            self.salt[c][k] = self.area[c][k] * self.cells[c].length * salinity[k];
        }
    }

    /// The layers of a section at `level` with `interfaces`, still.
    fn stack(&self, section: &Section, level: f64, interfaces: &[f64], salinity: &[f64]) -> Column {
        let n = self.params.layers;
        let bed = section.bed();
        let top = level.max(bed);
        let mut levels = Vec::with_capacity(n + 1);
        levels.push(top);
        for &i in &interfaces[..n - 1] {
            let z = i.clamp(bed, *levels.last().expect("a level"));
            levels.push(z);
        }
        levels.push(bed);
        let area: Vec<f64> = (0..n)
            .map(|k| section.props(levels[k]).area - section.props(levels[k + 1]).area)
            .collect();
        self.column(section, levels, area, salinity.to_vec())
    }

    fn column(&self, section: &Section, levels: Vec<f64>, area: Vec<f64>, sal: Vec<f64>) -> Column {
        let n = area.len();
        let t = self.params.temperature;
        let rho = sal.iter().map(|&s| density(s, t)).collect();
        let props: Vec<_> = levels.iter().map(|&z| section.props(z)).collect();
        let width = props.iter().map(|p| p.width).collect();
        let perim = (0..n)
            .map(|k| {
                if k + 1 == n {
                    props[k].perim
                } else {
                    (props[k].perim - props[k + 1].perim).max(0.0)
                }
            })
            .collect();
        Column {
            levels,
            area,
            rho,
            sal,
            width,
            perim,
        }
    }

    /// A cell's column now.
    fn cell_column(&mut self, c: usize) -> Column {
        let n = self.params.layers;
        let sec = &self.cells[c].section;
        let len = self.cells[c].length;
        let mut levels = vec![0.0; n + 1];
        levels[n] = sec.bed();
        let mut below = 0.0;
        for k in (0..n).rev() {
            below += self.area[c][k];
            levels[k] = level_at(sec, below, self.guess[c][k]);
        }
        self.guess[c].clone_from(&levels);
        let sal = (0..n)
            .map(|k| {
                let v = self.area[c][k] * len;
                if v > 1e-9 {
                    self.salt[c][k] / v
                } else {
                    // An empty layer takes its nearest occupied neighbour's salt.
                    self.nearest_salinity(c, k)
                }
            })
            .collect();
        let area = self.area[c].clone();
        let sec = self.cells[c].section.clone();
        self.column(&sec, levels, area, sal)
    }

    fn nearest_salinity(&self, c: usize, k: usize) -> f64 {
        let n = self.params.layers;
        let len = self.cells[c].length;
        for d in 1..n {
            for j in [k.checked_add(d), k.checked_sub(d)].into_iter().flatten() {
                if j < n && self.area[c][j] * len > 1e-9 {
                    return self.salt[c][j] / (self.area[c][j] * len);
                }
            }
        }
        0.0
    }

    /// The column outside a level port, on its cell's section.
    fn port_column(&self, b: &Boundary, section: &Section) -> Option<Column> {
        match b {
            Boundary::Level {
                level,
                interfaces,
                salinity,
            } => Some(self.stack(section, *level, interfaces, salinity)),
            _ => None,
        }
    }

    /// Advance by `dt` (s), the ports' boundaries going linearly from `from`
    /// to `to` and the wind (east, north, m/s at 10 m) from `wind_from` to
    /// `wind_to`.
    ///
    /// # Panics
    /// If a boundary list does not have one per port, or a level boundary's
    /// lists the wrong length.
    pub fn advance(
        &mut self,
        dt: f64,
        from: &[Boundary],
        to: &[Boundary],
        wind_from: (f64, f64),
        wind_to: (f64, f64),
    ) -> Report {
        assert!(
            from.len() == self.ports && to.len() == self.ports,
            "one boundary per port"
        );
        let mut rep = Report {
            ports: vec![Totals::default(); self.ports],
            ..Report::default()
        };
        let mut t = 0.0;
        while t < dt - 1e-9 {
            let f = t / dt;
            let bounds: Vec<Boundary> =
                from.iter().zip(to).map(|(a, b)| between(a, b, f)).collect();
            let wind = (
                wind_from.0 + f * (wind_to.0 - wind_from.0),
                wind_from.1 + f * (wind_to.1 - wind_from.1),
            );
            let h = self.substep(dt - t, &bounds, wind, &mut rep);
            t += h;
            rep.substeps += 1;
        }
        rep
    }

    #[allow(clippy::too_many_lines)]
    fn substep(
        &mut self,
        left: f64,
        bounds: &[Boundary],
        wind: (f64, f64),
        rep: &mut Report,
    ) -> f64 {
        let n = self.params.layers;
        let p = self.params.clone();
        let cols: Vec<Column> = (0..self.cells.len()).map(|c| self.cell_column(c)).collect();
        // Ports' columns, on their cell's section.
        let mut pcols: Vec<Option<Column>> = Vec::with_capacity(self.ports);
        for (pi, b) in bounds.iter().enumerate() {
            let fi = self.port_face[pi];
            let face = &self.faces[fi];
            let ((End::Cell(cell), End::Port(_)) | (End::Port(_), End::Cell(cell))) =
                (face.from, face.to)
            else {
                unreachable!("a port's face has its cell")
            };
            let sec = self.cells[cell].section.clone();
            pcols.push(self.port_column(b, &sec));
        }
        // The step: the fastest external wave plus the flow.
        let mut h = left;
        for (fi, face) in self.faces.iter().enumerate() {
            let depth = [face.from, face.to]
                .iter()
                .filter_map(|e| match e {
                    End::Cell(c) => Some(cols[*c].levels[0] - cols[*c].levels[n]),
                    End::Port(_) => None,
                })
                .fold(0.0, f64::max);
            let umax = self.u[fi].iter().fold(0.0_f64, |a, v| a.max(v.abs()));
            let speed = (G * depth).sqrt() + umax;
            if speed > 0.0 {
                h = h.min(p.courant * face.dx / speed);
            }
        }
        let side = |e: End| -> Option<&Column> {
            match e {
                End::Cell(c) => Some(&cols[c]),
                End::Port(pi) => pcols[pi].as_ref(),
            }
        };
        // Wind stress per unit water density, along north and east.
        let speed = (wind.0 * wind.0 + wind.1 * wind.1).sqrt();
        let cd = (0.8 + 0.065 * speed) * 1e-3; // Wu (1982)
        let tau = (RHO_AIR * cd * speed * wind.0, RHO_AIR * cd * speed * wind.1);
        // Momentum, face by face.
        let mut unew = self.u.clone();
        for (fi, face) in self.faces.iter().enumerate() {
            let port = [face.from, face.to].iter().find_map(|e| match e {
                End::Port(pi) => Some(*pi),
                End::Cell(_) => None,
            });
            if let Some(pi) = port {
                match &bounds[pi] {
                    Boundary::Closed => {
                        unew[fi].iter_mut().for_each(|v| *v = 0.0);
                        continue;
                    }
                    Boundary::Flow { q, .. } => {
                        let inward = if matches!(face.from, End::Port(_)) {
                            1.0
                        } else {
                            -1.0
                        };
                        let ((End::Cell(c), _) | (_, End::Cell(c))) = (face.from, face.to) else {
                            unreachable!("a port's face has its cell")
                        };
                        let a = cols[c].area[0].max(1e-6);
                        unew[fi].iter_mut().for_each(|v| *v = 0.0);
                        unew[fi][0] = inward * q / a;
                        continue;
                    }
                    Boundary::Level { .. } => {}
                }
            }
            let (Some(l), Some(r)) = (side(face.from), side(face.to)) else {
                continue;
            };
            let width = f64::midpoint(l.width[0], r.width[0]);
            let along = face.azimuth.to_radians();
            let tau_along = tau.0 * along.sin() + tau.1 * along.cos();
            let mut rhs = vec![0.0; n];
            let mut diag = vec![1.0; n];
            let mut lower = vec![0.0; n]; // coupling to the layer above (k-1)
            let mut upper = vec![0.0; n]; // to the layer below (k+1)
            let mut wet = vec![false; n];
            // A layer's area on the face for its stresses: the two sides'
            // mean, or the side that holds it (the toe's face). The flux
            // below takes the upwind side's.
            let a_face: Vec<f64> = (0..n)
                .map(|k| {
                    let (al, ar) = (l.area[k], r.area[k]);
                    if al < H_MIN * l.width[k].max(1e-6) || ar < H_MIN * r.width[k].max(1e-6) {
                        al.max(ar)
                    } else {
                        f64::midpoint(al, ar)
                    }
                })
                .collect();
            for k in 0..n {
                let thin_l = l.area[k] < H_MIN * l.width[k].max(1e-6);
                let thin_r = r.area[k] < H_MIN * r.width[k].max(1e-6);
                if thin_l && thin_r {
                    continue;
                }
                let a = a_face[k];
                if a < H_MIN * width {
                    continue;
                }
                // The level the push is taken at. A layer on one side only
                // pushes where it stands above the other side's bed (a lower
                // layer's front advances over a step only once it is higher
                // than the step: Krvavica et al., p. 53); below, the bed holds it.
                let zm = if thin_l || thin_r {
                    let (wet_side, dry) = if thin_l { (r, l) } else { (l, r) };
                    let lo = wet_side.levels[k + 1].max(dry.levels[n]);
                    let hi = wet_side.levels[k];
                    if hi - lo < H_MIN {
                        continue;
                    }
                    f64::midpoint(lo, hi)
                } else {
                    f64::midpoint(l.mid(k), r.mid(k))
                };
                wet[k] = true;
                let rho = f64::midpoint(l.rho[k], r.rho[k]);
                let dp = G * (r.weight(zm) - l.weight(zm));
                let u = self.u[fi][k];
                let adv = if u > 0.0 {
                    face.prev
                        .map_or(0.0, |pf| u * (u - self.u[pf][k]) / face.dx)
                } else {
                    face.next
                        .map_or(0.0, |nf| u * (self.u[nf][k] - u) / face.dx)
                };
                let mut force = -dp / (rho * face.dx) - adv;
                if k == 0 {
                    force += tau_along * width / (rho * a);
                }
                rhs[k] = u + h * force;
                // Banks and bed, implicit.
                let per = f64::midpoint(l.perim[k], r.perim[k]);
                if p.manning > 0.0 && per > 0.0 {
                    diag[k] += h * G * p.manning.powi(2) * u.abs() * (per / a).powf(4.0 / 3.0);
                }
            }
            for k in 0..n.saturating_sub(1) {
                if !(wet[k] && wet[k + 1]) {
                    continue;
                }
                let bi = f64::midpoint(l.width[k + 1], r.width[k + 1]);
                let du = (self.u[fi][k] - self.u[fi][k + 1]).abs();
                let ak = a_face[k].max(H_MIN * width);
                let ak1 = a_face[k + 1].max(H_MIN * width);
                let ci = p.interfacial * du * bi;
                let we = p.entrainment * du * bi;
                // Layer k (above): stress and the entrained water's momentum.
                upper[k] = h * (ci + we) / ak;
                diag[k] += upper[k];
                // Layer k+1 (below): stress.
                lower[k + 1] = h * ci / ak1;
                diag[k + 1] += lower[k + 1];
            }
            // Solve the tridiagonal system across the wet layers.
            let sol = tridiagonal(&lower, &diag, &upper, &rhs, &wet);
            for k in 0..n {
                unew[fi][k] = if wet[k] { sol[k] } else { 0.0 };
            }
        }
        self.u = unew;
        // Flows: a layer's area on a face is the two sides' mean where both
        // hold it, so a flow that swings to and fro carries no net water
        // (the upwind side's area would pump a wedge landward); where one
        // side lacks it, the upwind side's. Then held to what each
        // cell-layer holds.
        let area_of = |e: End, k: usize, other: End| -> (f64, f64) {
            match e {
                End::Cell(c) => (cols[c].area[k], cols[c].width[k].max(1e-6)),
                End::Port(pi) => match pcols[pi].as_ref() {
                    Some(col) => (col.area[k], col.width[k].max(1e-6)),
                    None => match other {
                        End::Cell(c) => (cols[c].area[k], cols[c].width[k].max(1e-6)),
                        End::Port(_) => (0.0, 1.0),
                    },
                },
            }
        };
        let mut q = vec![vec![0.0; n]; self.faces.len()];
        for (fi, face) in self.faces.iter().enumerate() {
            for k in 0..n {
                let u = self.u[fi][k];
                let (al, wl) = area_of(face.from, k, face.to);
                let (ar, wr) = area_of(face.to, k, face.from);
                let a = if al >= H_MIN * wl && ar >= H_MIN * wr {
                    f64::midpoint(al, ar)
                } else if u >= 0.0 {
                    al
                } else {
                    ar
                };
                q[fi][k] = u * a;
            }
        }
        for (pi, b) in bounds.iter().enumerate() {
            if let Boundary::Flow { q: qin, .. } = b {
                let fi = self.port_face[pi];
                let inward = if matches!(self.faces[fi].from, End::Port(_)) {
                    1.0
                } else {
                    -1.0
                };
                q[fi].iter_mut().for_each(|v| *v = 0.0);
                q[fi][0] = inward * qin;
            }
        }
        for c in 0..self.cells.len() {
            for k in 0..n {
                let held = self.area[c][k] * self.cells[c].length;
                let out: f64 = self.cell_faces[c]
                    .iter()
                    .map(|&fi| {
                        let s = if self.faces[fi].from == End::Cell(c) {
                            1.0
                        } else {
                            -1.0
                        };
                        (s * q[fi][k]).max(0.0)
                    })
                    .sum::<f64>()
                    * h;
                if out > held && out > 0.0 {
                    let scale = held / out;
                    for &fi in &self.cell_faces[c] {
                        let s = if self.faces[fi].from == End::Cell(c) {
                            1.0
                        } else {
                            -1.0
                        };
                        if s * q[fi][k] > 0.0 {
                            q[fi][k] *= scale;
                        }
                    }
                }
            }
        }
        // Water and salt: carried upwind, and spread by dispersion.
        let sal_of = |e: End, k: usize| -> f64 {
            match e {
                End::Cell(c) => cols[c].sal[k],
                End::Port(pi) => match &bounds[pi] {
                    Boundary::Flow { salinity, .. } => *salinity,
                    _ => pcols[pi].as_ref().map_or(0.0, |col| col.sal[k]),
                },
            }
        };
        let mut dvol = vec![vec![0.0; n]; self.cells.len()];
        let mut dsalt = vec![vec![0.0; n]; self.cells.len()];
        for (fi, face) in self.faces.iter().enumerate() {
            for k in 0..n {
                let qq = q[fi][k];
                let src = if qq >= 0.0 { face.from } else { face.to };
                let vol = qq * h; // from -> to
                let mut mass = vol * sal_of(src, k);
                // Dispersion between the two sides, where both hold the layer.
                if p.dispersion > 0.0 && qq.abs() > 0.0 {
                    let (sl, sr) = (sal_of(face.from, k), sal_of(face.to, k));
                    let e = p.dispersion * qq.abs() / face.dx * h;
                    let cap = [face.from, face.to]
                        .iter()
                        .map(|s| match s {
                            End::Cell(c) => self.area[*c][k] * self.cells[*c].length,
                            End::Port(_) => f64::INFINITY,
                        })
                        .fold(f64::INFINITY, f64::min);
                    mass += e.min(0.25 * cap) * (sl - sr);
                }
                for (end, sign) in [(face.from, -1.0), (face.to, 1.0)] {
                    match end {
                        End::Cell(c) => {
                            dvol[c][k] += sign * vol;
                            dsalt[c][k] += sign * mass;
                        }
                        End::Port(pi) => {
                            // sign is the change to the port's side: +1 means into the port (out of the block).
                            let t = &mut rep.ports[pi];
                            if sign * vol > 0.0 {
                                t.volume_out += sign * vol;
                            } else {
                                t.volume_in -= sign * vol;
                            }
                            if sign * mass > 0.0 {
                                t.salt_out += sign * mass;
                            } else {
                                t.salt_in -= sign * mass;
                            }
                        }
                    }
                }
            }
        }
        self.q = q;
        for c in 0..self.cells.len() {
            let len = self.cells[c].length;
            for k in 0..n {
                self.area[c][k] = (self.area[c][k] + dvol[c][k] / len).max(0.0);
                self.salt[c][k] = (self.salt[c][k] + dsalt[c][k]).max(0.0);
            }
        }
        // Between layers: entrainment, exchange, and mixing where unstable.
        let t = p.temperature;
        for c in 0..self.cells.len() {
            let len = self.cells[c].length;
            let col = &cols[c];
            for k in 0..n.saturating_sub(1) {
                let (vk, vb) = (self.area[c][k] * len, self.area[c][k + 1] * len);
                if vk < 1e-9 || vb < 1e-9 {
                    continue;
                }
                let faces = &self.cell_faces[c];
                let du = faces
                    .iter()
                    .map(|&fi| (self.u[fi][k] - self.u[fi][k + 1]).abs())
                    .sum::<f64>()
                    / faces.len().max(1) as f64;
                let bi = col.width[k + 1];
                let (sk, sb) = (self.salt[c][k] / vk, self.salt[c][k + 1] / vb);
                let gp = G * (density(sb, t) - density(sk, t)).max(0.0) / density(sb, t);
                let bs = col.width[0].max(1e-6);
                let unstable = du * du > gp * (self.area[c][k] + self.area[c][k + 1]) / bs;
                if unstable {
                    rep.unstable += 1;
                }
                // Entrainment: the lower layer's water up, with its salt.
                let dv = (p.entrainment * du * bi * len * h).min(MAX_SHARE * vb);
                if dv > 0.0 {
                    let dm = dv * sb;
                    self.area[c][k] += dv / len;
                    self.area[c][k + 1] -= dv / len;
                    self.salt[c][k] += dm;
                    self.salt[c][k + 1] -= dm;
                }
                // Exchange: salt alone, never past the two layers' mean.
                let ks = p.exchange
                    + if unstable {
                        p.instability_exchange
                    } else {
                        0.0
                    };
                if ks > 0.0 {
                    let (vk, vb) = (self.area[c][k] * len, self.area[c][k + 1] * len);
                    let (sk, sb) = (self.salt[c][k] / vk, self.salt[c][k + 1] / vb);
                    let want = ks * bi * len * h * (sb - sk);
                    let most = MAX_SHARE * (sb - sk).abs() * vk * vb / (vk + vb);
                    let dm = want.clamp(-most, most);
                    self.salt[c][k] += dm;
                    self.salt[c][k + 1] -= dm;
                }
            }
        }
        h
    }

    /// Each cell's level (m) and its interfaces, top first, then the bed.
    #[must_use]
    pub fn levels(&self) -> Vec<Vec<f64>> {
        let n = self.params.layers;
        (0..self.cells.len())
            .map(|c| {
                let sec = &self.cells[c].section;
                let mut levels = vec![0.0; n + 1];
                levels[n] = sec.bed();
                let mut below = 0.0;
                for k in (0..n).rev() {
                    below += self.area[c][k];
                    levels[k] = level_at(sec, below, self.guess[c][k]);
                }
                levels
            })
            .collect()
    }

    /// Each cell's layers' areas, m².
    #[must_use]
    pub fn areas(&self) -> &[Vec<f64>] {
        &self.area
    }

    /// Each cell's layers' salinities (an empty layer: 0).
    #[must_use]
    pub fn salinities(&self) -> Vec<Vec<f64>> {
        (0..self.cells.len())
            .map(|c| {
                let len = self.cells[c].length;
                (0..self.params.layers)
                    .map(|k| {
                        let v = self.area[c][k] * len;
                        if v > 1e-9 {
                            self.salt[c][k] / v
                        } else {
                            0.0
                        }
                    })
                    .collect()
            })
            .collect()
    }

    /// Each face's layers' velocities, m/s.
    #[must_use]
    pub fn velocities(&self) -> &[Vec<f64>] {
        &self.u
    }

    /// Each face's layers' flows over the last substep, m³/s.
    #[must_use]
    pub fn flows(&self) -> &[Vec<f64>] {
        &self.q
    }

    /// The water the block holds, m³.
    #[must_use]
    pub fn volume(&self) -> f64 {
        self.area
            .iter()
            .zip(&self.cells)
            .map(|(a, c)| a.iter().sum::<f64>() * c.length)
            .sum()
    }

    /// The salt the block holds (salinity × m³).
    #[must_use]
    pub fn salt(&self) -> f64 {
        self.salt.iter().flatten().sum()
    }
}

/// A boundary a fraction `f` of the way from `a` to `b`.
fn between(a: &Boundary, b: &Boundary, f: f64) -> Boundary {
    let mix = |x: f64, y: f64| x + f * (y - x);
    match (a, b) {
        (
            Boundary::Level {
                level: l0,
                interfaces: i0,
                salinity: s0,
            },
            Boundary::Level {
                level: l1,
                interfaces: i1,
                salinity: s1,
            },
        ) => Boundary::Level {
            level: mix(*l0, *l1),
            interfaces: i0.iter().zip(i1).map(|(x, y)| mix(*x, *y)).collect(),
            salinity: s0.iter().zip(s1).map(|(x, y)| mix(*x, *y)).collect(),
        },
        (
            Boundary::Flow {
                q: q0,
                salinity: s0,
            },
            Boundary::Flow {
                q: q1,
                salinity: s1,
            },
        ) => Boundary::Flow {
            q: mix(*q0, *q1),
            salinity: mix(*s0, *s1),
        },
        _ => {
            if f < 0.5 {
                a.clone()
            } else {
                b.clone()
            }
        }
    }
}

/// Solve a tridiagonal system over the `wet` rows (the others are left at 0):
/// row k is `-lower[k] x[k-1] + diag[k] x[k] - upper[k] x[k+1] = rhs[k]`.
fn tridiagonal(lower: &[f64], diag: &[f64], upper: &[f64], rhs: &[f64], wet: &[bool]) -> Vec<f64> {
    let n = diag.len();
    let mut c = vec![0.0; n];
    let mut d = vec![0.0; n];
    let mut x = vec![0.0; n];
    let mut prev: Option<usize> = None;
    let mut order = Vec::with_capacity(n);
    for k in 0..n {
        if !wet[k] {
            prev = None;
            continue;
        }
        let a = if prev.is_some() { -lower[k] } else { 0.0 };
        let cu = if k + 1 < n && wet[k + 1] {
            -upper[k]
        } else {
            0.0
        };
        let (cp, dp) = prev.map_or((0.0, 0.0), |j| (c[j], d[j]));
        let m = diag[k] - a * cp;
        c[k] = cu / m;
        d[k] = (rhs[k] - a * dp) / m;
        prev = Some(k);
        order.push(k);
    }
    for (i, &k) in order.iter().enumerate().rev() {
        let next = order.get(i + 1).copied().filter(|&j| j == k + 1);
        x[k] = d[k] - next.map_or(0.0, |j| c[k] * x[j]);
    }
    x
}

#[cfg(test)]
mod tests;
