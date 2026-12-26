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
//! face area is averaged where both sides hold it, and is taken upwind at a
//! one-sided wet front. Accepted outflow cannot exceed the layer's water.
//! Layers can vanish (the wedge's toe) and come back. Salt and passive dye
//! share those accepted water transfers and donor-budgeted dispersion and
//! vertical exchanges; dye never affects density or hydraulics. Inventory
//! accounting closes to floating-point precision without a negative-scalar
//! floor. This repairs the earlier advection-plus-dispersion overdraw; it is
//! not a claim that the historical clipping path conserved salt.
//!
//! Port ledgers integrate each layer's water and combined advective/dispersive
//! scalar flux, separating its positive and negative substep amounts. They
//! preserve counterflow across layers and times, but do not separately expose
//! the two scalar mechanisms or internal vertical transfers. They are not a
//! momentum or heat budget. The step keeps the fastest wave to a Courant
//! number of `courant`.
//!
//! **Cells, faces and ports.** Cells are joined by faces into channels and
//! junctions: a junction is a cell with more than two faces. A face's
//! momentum is carried along its line from the faces before and after it,
//! none through a junction (as the network's junctions carry none). A port
//! is a face with the outside on one side: a level with a stack of layers
//! (the sea, or a network's node), a given inflow (a river) or a wall.

use crate::saint_venant::Section;
use crate::G;

#[cfg(feature = "hydraulic-diagnostics")]
mod hydraulic_diagnostic;

#[cfg(feature = "hydraulic-midpoint")]
pub mod barotropic_midpoint;
#[cfg(feature = "hydraulic-midpoint")]
mod midpoint_adapter;
#[cfg(feature = "hydraulic-midpoint")]
pub use midpoint_adapter::{MidpointAudit, MidpointConfig, MidpointView};
#[cfg(all(test, feature = "hydraulic-midpoint"))]
mod midpoint_adapter_tests;

mod scalar_transport;
pub use scalar_transport::{ScalarTransportAudit, TransportAudit, TransportScheme};

/// Air density, kg/m³, for the wind's stress (as `shallow2d`).
const RHO_AIR: f64 = 1.2;
/// The least thickness, m, at which a layer carries flow on a face.
const H_MIN: f64 = 0.01;
/// The largest share of a cell-layer's water that entrainment or exchange
/// may move in one step: they cannot overshoot (FDMR's choice).
const MAX_SHARE: f64 = 0.5;
/// Map-derived headland/bend minor-loss coefficient `K_bend` (`#293`,
/// `ref:chow1959`, ch. 16) from heading deflection `d_theta` between
/// `azimuth_deg` and `upstream_azimuth_deg`:
/// `2.2 * sin^2(d_theta / 2) + 1.4 * sin^4(d_theta / 2)` (`0.0` when straight).
#[must_use]
pub fn bend_loss_coeff(azimuth_deg: f64, upstream_azimuth_deg: f64) -> f64 {
    if !azimuth_deg.is_finite() || !upstream_azimuth_deg.is_finite() {
        return 0.0;
    }
    let mut diff = (azimuth_deg - upstream_azimuth_deg).rem_euclid(360.0);
    if diff > 180.0 {
        diff = 360.0 - diff;
    }
    if diff == 0.0 {
        return 0.0;
    }
    let s2 = (0.5 * diff.to_radians()).sin().powi(2);
    2.2 * s2 + 1.4 * s2 * s2
}

/// Map-derived sudden expansion (Borda–Carnot `(1 - A_up / A_dn)^2`,
/// `ref:chow1959`, ch. 3) and contraction (`0.5 * (1 - A_dn / A_up)`) form-loss
/// coefficient (`#293`) across adjacent wet layer areas `a_up` and `a_dn` (m²).
#[must_use]
pub fn area_change_loss_coeff(a_up: f64, a_dn: f64) -> f64 {
    if !a_up.is_finite() || !a_dn.is_finite() || a_up <= 0.0 || a_dn <= 0.0 {
        return 0.0;
    }
    if a_dn > a_up {
        let r = 1.0 - a_up / a_dn;
        r * r
    } else if a_dn < a_up {
        0.5 * (1.0 - a_dn / a_up)
    } else {
        0.0
    }
}

/// Tidally symmetric expansion/contraction form-loss coefficient (`#293`) across
/// adjacent wet layer areas `a_left` and `a_right` (m²), eliminating flood-ebb
/// Stokes rectification across constrictions while preserving cycle-mean head loss.
#[must_use]
pub fn symmetric_area_loss_coeff(a_left: f64, a_right: f64) -> f64 {
    if !a_left.is_finite() || !a_right.is_finite() || a_left <= 0.0 || a_right <= 0.0 {
        return 0.0;
    }
    f64::midpoint(
        area_change_loss_coeff(a_left, a_right),
        area_change_loss_coeff(a_right, a_left),
    )
}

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
    /// Passive tracer into the block (concentration × m³).
    pub tracer_in: f64,
    /// Passive tracer out of the block.
    pub tracer_out: f64,
}

impl Totals {
    /// Signed amounts into the port, hence out of the block. Each scalar
    /// has its own direction: diffusion can oppose the net water transfer.
    fn record(&mut self, volume: f64, salt: f64, tracer: f64) {
        self.volume_out += volume.max(0.0);
        self.volume_in += (-volume).max(0.0);
        self.salt_out += salt.max(0.0);
        self.salt_in += (-salt).max(0.0);
        self.tracer_out += tracer.max(0.0);
        self.tracer_in += (-tracer).max(0.0);
    }
}

/// What an `advance` did.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Report {
    pub substeps: usize,
    /// Per port.
    pub ports: Vec<Totals>,
    /// Integrated transfers by port and layer, surface first. Scalar flux
    /// direction includes dispersion and need not match the water's direction.
    pub port_layers: Vec<Vec<Totals>>,
    /// Cell-steps where the layers' shear passed the long-wave limit.
    pub unstable: usize,
    /// Opt-in reconstruction decisions, by scalar and donor cell-layer-step.
    /// All counters remain zero for the unchanged donor-cell selector.
    pub transport: TransportAudit,
    #[cfg(test)]
    transport_traces: Vec<transport_trace::TransportTrace>,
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

    #[allow(dead_code)]
    fn mid(&self, k: usize) -> f64 {
        f64::midpoint(self.levels[k], self.levels[k + 1])
    }
}

/// Pre-allocated reusable per-substep buffers so `Block::substep` and
/// `Block::transport_amounts` perform zero per-substep heap allocations while
/// preserving bit-exact floating-point order.
#[derive(Debug, Clone, Default)]
struct LayeredScratch {
    cols: Vec<Column>,
    pcols: Vec<Option<Column>>,
    bounds: Vec<Boundary>,
    btracer: Vec<Vec<f64>>,
    zero_tracer: Vec<Vec<f64>>,
    unew: Vec<Vec<f64>>,
    q_work: Vec<Vec<f64>>,
    rhs: Vec<f64>,
    diag: Vec<f64>,
    lower: Vec<f64>,
    upper: Vec<f64>,
    wet: Vec<bool>,
    a_face: Vec<f64>,
    tri_c: Vec<f64>,
    tri_d: Vec<f64>,
    tri_x: Vec<f64>,
    tri_order: Vec<usize>,
    outward: Vec<Vec<f64>>,
    exchange: Vec<Vec<f64>>,
    requested: Vec<Vec<f64>>,
    factor: Vec<Vec<f64>>,
    tracer_conc: Vec<Vec<f64>>,
    dvol: Vec<Vec<f64>>,
    salt_in: Vec<Vec<f64>>,
    tracer_in: Vec<Vec<f64>>,
    wind_tau: f64,
}

/// The block: its cells, faces and ports, its numbers, and its state.
#[derive(Debug, Clone)]
pub struct Block {
    pub params: Params,
    transport_scheme: TransportScheme,
    #[cfg(test)]
    record_transport_trace: bool,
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
    /// Passive tracer inventory per cell and layer; never used for density.
    tracer: Vec<Vec<f64>>,
    ri_alpha_exch: f64,
    ri_beta_ent: f64,
    // Optional additional bottom-interface stress in two-way flow.
    reversal_drag: Vec<f64>,
    // Optional intervening bed high points. Cell volumes stay unchanged.
    face_crests: Vec<Option<f64>>,
    // Optional surveyed openings. These restrict conveyance, never cell storage.
    openings: Vec<Option<Section>>,
    min_substep_s: f64,
    face_keels: Vec<(f64, f64)>,
    /// Enable pure map-derived tidally symmetric bend and constriction/expansion form drag.
    pub geom_form_drag: bool,
    /// Optional maximum channel top width (m) where headland/squeeze form drag applies (`f64::INFINITY` = all faces, `#299`).
    pub form_drag_max_width_m: f64,
    /// Optional Kraus-Turner / Kato-Phillips surface wind-mixing efficiency acting strictly across top interface `0-1` (`0.0` = disabled, `ref:wu1982wind`).
    pub top_wind_m: f64,
    /// Opt-in deep-trench bed-shear bottom-entrainment coefficient (`0.0` = disabled; keeps default runs bit-identical).
    pub slot_shear_ent: f64,
    /// Minimum local total water depth (m) for deep-trench bed-shear entrainment (`0.0` = all depths when enabled).
    pub slot_min_depth_m: f64,
    /// Opt-in lateral cavity tidal-prism exchange entries `(cell_index, cavity_area_m2, exchange_efficiency)`.
    pub harbour_pockets: Vec<(usize, f64, f64)>,
    /// Last substep's surface elevation per cell (m) for lateral cavity tidal-prism pumping; allocated only when `harbour_pockets` is non-empty.
    prev_surface_z: Vec<f64>,
    /// Per face and layer, its velocity, m/s.
    u: Vec<Vec<f64>>,
    /// Per face and layer, the flow over the last substep, m³/s.
    q: Vec<Vec<f64>>,
    /// Per cell, its levels from the last substep (a start for the next).
    guess: Vec<Vec<f64>>,
    scratch: LayeredScratch,
    #[cfg(feature = "hydraulic-diagnostics")]
    diagnostic: hydraulic_diagnostic::Diagnostic,
    #[cfg(feature = "hydraulic-midpoint")]
    midpoint: Option<midpoint_adapter::Adapter>,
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
        if cells
            .iter()
            .any(|c| !c.length.is_finite() || c.length <= 0.0)
            || faces
                .iter()
                .any(|f| !f.dx.is_finite() || f.dx <= 0.0 || !f.azimuth.is_finite())
        {
            return err("finite positive cell lengths/face distances and finite azimuths required");
        }
        if !params.courant.is_finite()
            || params.courant <= 0.0
            || params.courant > 1.0
            || !params.temperature.is_finite()
            || [
                params.manning,
                params.interfacial,
                params.entrainment,
                params.exchange,
                params.instability_exchange,
                params.dispersion,
            ]
            .iter()
            .any(|v| !v.is_finite() || *v < 0.0)
        {
            return err(
                "finite nonnegative closures, finite temperature and 0 < courant <= 1 required",
            );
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
            transport_scheme: TransportScheme::DonorCell,
            #[cfg(test)]
            record_transport_trace: false,
            cells,
            faces,
            ports,
            port_face,
            cell_faces,
            area: vec![vec![0.0; n]; nc],
            salt: vec![vec![0.0; n]; nc],
            tracer: vec![vec![0.0; n]; nc],
            ri_alpha_exch: 0.0,
            ri_beta_ent: 0.0,
            reversal_drag: Vec::new(),
            face_crests: Vec::new(),
            openings: Vec::new(),
            min_substep_s: 0.0,
            face_keels: vec![(0.0, 1.0); nf],
            geom_form_drag: false,
            form_drag_max_width_m: f64::INFINITY,
            top_wind_m: 0.0,
            slot_shear_ent: 0.0,
            slot_min_depth_m: 0.0,
            harbour_pockets: Vec::new(),
            prev_surface_z: Vec::new(),
            u: vec![vec![0.0; n]; nf],
            q: vec![vec![0.0; n]; nf],
            guess,
            scratch: LayeredScratch::default(),
            #[cfg(feature = "hydraulic-diagnostics")]
            diagnostic: hydraulic_diagnostic::Diagnostic::default(),
            #[cfg(feature = "hydraulic-midpoint")]
            midpoint: None,
        })
    }

    /// Select scalar reconstruction without changing water or momentum laws.
    /// The default is donor-cell. The selector is retained by `Clone`; there
    /// is no disk-restart format implied by this API.
    /// Configure Pacanowski-Philander Richardson-number vertical exchange and entrainment braking (`0.0` = legacy undamped).
    pub fn set_ri_damping(&mut self, alpha_exch: f64, beta_ent: f64) {
        self.ri_alpha_exch = alpha_exch.max(0.0);
        self.ri_beta_ent = beta_ent.max(0.0);
    }

    /// Set additional drag for counterflow across the lowest interface.
    /// The default empty slice disables this experiment. The coefficient
    /// multiplies the same stress on each side of the interface.
    ///
    /// # Errors
    ///
    /// Returns `BlockError` if a nonempty slice does not have one value per
    /// face or if any coefficient is negative or non-finite. The previous
    /// settings are retained on error.
    pub fn set_reversal_drag(&mut self, coefficients: &[f64]) -> Result<(), BlockError> {
        if (!coefficients.is_empty() && coefficients.len() != self.faces.len())
            || coefficients.iter().any(|c| !c.is_finite() || *c < 0.0)
        {
            return Err(BlockError(
                "expected one nonnegative finite drag per face or an empty list".into(),
            ));
        }
        self.reversal_drag = coefficients.to_vec();
        Ok(())
    }

    /// Set surveyed crest elevations between cell centres in the section datum.
    /// A missing crest leaves that face unchanged. An empty slice clears all.
    ///
    /// # Errors
    /// Rejects a partial array or a non-finite elevation without changing state.
    pub fn set_face_crests(&mut self, z: &[Option<f64>]) -> Result<(), BlockError> {
        if (!z.is_empty() && z.len() != self.faces.len())
            || z.iter().flatten().any(|a| !a.is_finite())
        {
            return Err(BlockError(
                "expected a finite elevation or None per face, or an empty list".into(),
            ));
        }
        self.face_crests = z.to_vec();
        Ok(())
    }

    /// Restrict a face by a surveyed elevation/width curve in metres.
    /// Two empty arrays restore its unrestricted aperture. No state is remapped.
    ///
    /// # Errors
    /// Rejects an unknown face or invalid section before changing the block.
    pub fn set_face_opening(
        &mut self,
        fi: usize,
        z: Vec<f64>,
        widths: Vec<f64>,
    ) -> Result<(), BlockError> {
        if fi >= self.faces.len() {
            return Err(BlockError("face index outside block".into()));
        }
        let opening = if z.is_empty() && widths.is_empty() {
            None
        } else {
            // Only integrated area and top width are used here.
            let perimeter = vec![0.0; z.len()];
            Some(Section::new(z, widths, perimeter).map_err(|e| BlockError(e.to_string()))?)
        };
        self.openings.resize_with(self.faces.len(), || None);
        self.openings[fi] = opening;
        Ok(())
    }

    fn aperture_floor(&self, fi: usize, bed: f64) -> f64 {
        let bed = self
            .openings
            .get(fi)
            .and_then(Option::as_ref)
            .map_or(bed, |s| bed.max(s.bed()));
        self.face_crests
            .get(fi)
            .copied()
            .flatten()
            .map_or(bed, |z| bed.max(z))
    }

    /// Configure minimum internal substep floor in seconds (`0.0` = unbounded legacy subcycling).
    pub fn set_min_substep(&mut self, min_s: f64) {
        self.min_substep_s = min_s.max(0.0);
    }

    /// Enable pure map-geometry tidally symmetric bend and constriction/expansion form drag (`#293`).
    pub fn set_geometry_form_drag(&mut self, enabled: bool) {
        self.geom_form_drag = enabled;
    }

    /// Gate geometry form drag strictly to narrow strait throats with `width <= max_width_m` (`#299`).
    pub fn set_form_drag_max_width(&mut self, max_width_m: f64) {
        self.form_drag_max_width_m = if max_width_m.is_finite() && max_width_m > 0.0 {
            max_width_m
        } else {
            f64::INFINITY
        };
    }

    /// Configure Kraus-Turner / Kato-Phillips wind-stirred upward entrainment efficiency `m_wind`
    /// acting strictly across top interface `0-1` (`0.0` = disabled, `ref:wu1982wind`).
    pub fn set_top_wind_entrainment(&mut self, m_wind: f64) {
        self.top_wind_m = if m_wind.is_finite() && m_wind > 0.0 {
            m_wind
        } else {
            0.0
        };
    }

    #[must_use]
    pub fn top_wind_entrainment(&self) -> f64 {
        self.top_wind_m
    }

    /// Configure opt-in deep-trench bed-shear upward entrainment coefficient `coeff`
    /// acting on the lowest active interface where total water depth exceeds `min_depth_m`
    /// (`0.0` = disabled, preserving default baseline bit-identity).
    pub fn set_slot_shear_entrainment(&mut self, coeff: f64, min_depth_m: f64) {
        self.slot_shear_ent = if coeff.is_finite() && coeff > 0.0 {
            coeff
        } else {
            0.0
        };
        self.slot_min_depth_m = if min_depth_m.is_finite() && min_depth_m > 0.0 {
            min_depth_m
        } else {
            0.0
        };
    }

    #[must_use]
    pub fn slot_shear_entrainment(&self) -> (f64, f64) {
        (self.slot_shear_ent, self.slot_min_depth_m)
    }

    /// Configure opt-in lateral cavity tidal-prism exchange pockets
    /// `(cell_index, cavity_area_m2, exchange_efficiency)`. Invalid indices or
    /// non-positive areas/efficiencies are rejected.
    ///
    /// # Errors
    /// Returns `BlockError` if any cell index is out of bounds or value is non-finite.
    pub fn set_harbour_pockets(
        &mut self,
        pockets: Vec<(usize, f64, f64)>,
    ) -> Result<(), BlockError> {
        let nc = self.cells.len();
        for &(c, area_m2, alpha) in &pockets {
            if c >= nc || !area_m2.is_finite() || !alpha.is_finite() || area_m2 < 0.0 || alpha < 0.0
            {
                return Err(BlockError(
                    "valid cell index and finite nonnegative cavity area/efficiency required"
                        .into(),
                ));
            }
        }
        self.harbour_pockets = pockets;
        self.prev_surface_z = if self.harbour_pockets.is_empty() {
            Vec::new()
        } else {
            vec![f64::NAN; nc]
        };
        Ok(())
    }

    /// Configure an inverted downward-protruding surface ice keel (e.g. Stamukhi ridge `#274`) on `face`.
    ///
    /// # Errors
    /// Returns `BlockError` if `face` is out of bounds or `draft_m` or `porosity` is non-finite.
    pub fn set_face_surface_keel(
        &mut self,
        face: usize,
        draft_m: f64,
        porosity: f64,
    ) -> Result<(), BlockError> {
        if face >= self.faces.len() || !draft_m.is_finite() || !porosity.is_finite() {
            return Err(BlockError(
                "valid face and finite keel draft/porosity required".into(),
            ));
        }
        self.face_keels[face] = (draft_m.max(0.0), porosity.clamp(0.0, 1.0));
        Ok(())
    }

    pub fn set_transport_scheme(&mut self, scheme: TransportScheme) {
        self.transport_scheme = scheme;
    }

    #[must_use]
    pub fn transport_scheme(&self) -> TransportScheme {
        self.transport_scheme
    }

    /// Convenience alias for `set_geometry_form_drag` (`#293`).
    pub fn set_form_drag(&mut self, enabled: bool) {
        self.set_geometry_form_drag(enabled);
    }

    #[must_use]
    pub fn form_drag(&self) -> bool {
        self.geom_form_drag
    }

    #[must_use]
    pub fn min_substep(&self) -> f64 {
        self.min_substep_s
    }

    /// Convenience toggle delegating to `set_ri_damping` (`#289`, `ref:munk1948`).
    pub fn set_ri_braked_exchange(&mut self, enabled: bool) {
        let alpha = if enabled {
            crate::confluence::MUNK_ANDERSON_BETA
        } else {
            0.0
        };
        self.set_ri_damping(alpha, self.ri_beta_ent);
    }

    #[must_use]
    pub fn ri_braked_exchange(&self) -> bool {
        self.ri_alpha_exch > 0.0
    }

    /// Set every cell still, at `level`, its interfaces at `interfaces` (top
    /// first, one fewer than the layers, clamped as a `Boundary::Level`'s)
    /// and its layers at `salinity`. Clears the passive tracer.
    ///
    /// # Errors
    /// Invalid profile, shape or nonfinite resulting inventory; no partial mutation.
    pub fn set_still(
        &mut self,
        level: f64,
        interfaces: &[f64],
        salinity: &[f64],
    ) -> Result<(), BlockError> {
        let n = self.params.layers;
        if !valid_stack(level, interfaces, salinity, n) {
            return Err(BlockError(
                "finite level, ordered interfaces and nonnegative finite salinity required".into(),
            ));
        }
        let columns: Vec<Column> = self
            .cells
            .iter()
            .map(|c| self.stack(&c.section, level, interfaces, salinity))
            .collect();
        if columns.iter().zip(&self.cells).any(|(col, cell)| {
            col.area.iter().zip(salinity).any(|(a, s)| {
                !a.is_finite()
                    || *a < 0.0
                    || !(a * cell.length).is_finite()
                    || !(a * cell.length * s).is_finite()
            })
        }) {
            return Err(BlockError(
                "initial water and salt inventories must be finite".into(),
            ));
        }
        for (c, col) in columns.iter().enumerate() {
            for k in 0..n {
                self.area[c][k] = col.area[k];
                self.salt[c][k] = col.area[k] * self.cells[c].length * salinity[k];
                self.tracer[c][k] = 0.0;
            }
            self.guess[c].clone_from(&col.levels);
        }
        for f in &mut self.u {
            f.fill(0.0);
        }
        if !self.prev_surface_z.is_empty() {
            self.prev_surface_z.fill(level);
        }
        #[cfg(feature = "hydraulic-midpoint")]
        {
            self.midpoint = None;
        }
        Ok(())
    }

    /// Set one cell's layers' areas (m²) and salinities; clear its tracer.
    ///
    /// # Errors
    /// Unknown cell, wrong shape, invalid area/salinity or inventory overflow.
    pub fn set_cell(&mut self, c: usize, area: &[f64], salinity: &[f64]) -> Result<(), BlockError> {
        let n = self.params.layers;
        if c >= self.cells.len()
            || area.len() != n
            || salinity.len() != n
            || area
                .iter()
                .chain(salinity)
                .any(|v| !v.is_finite() || *v < 0.0)
            || area.iter().zip(salinity).any(|(a, s)| {
                !(a * self.cells[c].length).is_finite()
                    || !(a * self.cells[c].length * s).is_finite()
            })
        {
            return Err(BlockError(
                "valid cell and finite nonnegative areas, salinities and inventories required"
                    .into(),
            ));
        }
        for k in 0..n {
            self.area[c][k] = area[k].max(0.0);
            self.salt[c][k] = self.area[c][k] * self.cells[c].length * salinity[k];
            self.tracer[c][k] = 0.0;
        }
        #[cfg(feature = "hydraulic-midpoint")]
        {
            self.midpoint = None;
        }
        Ok(())
    }

    /// Set passive tracer concentrations, one finite nonnegative value per
    /// cell and layer. Dry layers hold zero inventory. No partial mutation.
    ///
    /// # Errors
    /// Wrong shape, negative/nonfinite concentration or inventory overflow.
    pub fn set_tracer(&mut self, values: &[Vec<f64>]) -> Result<(), BlockError> {
        if values.len() != self.cells.len()
            || values.iter().any(|row| {
                row.len() != self.params.layers || row.iter().any(|v| !v.is_finite() || *v < 0.0)
            })
        {
            return Err(BlockError(
                "one finite nonnegative tracer value per cell and layer".into(),
            ));
        }
        let mass: Vec<Vec<f64>> = values
            .iter()
            .enumerate()
            .map(|(c, row)| {
                row.iter()
                    .enumerate()
                    .map(|(k, v)| v * self.area[c][k] * self.cells[c].length)
                    .collect()
            })
            .collect();
        if mass.iter().flatten().any(|v| !v.is_finite()) {
            return Err(BlockError("tracer inventory must be finite".into()));
        }
        self.tracer = mass;
        Ok(())
    }

    /// Passive concentrations (zero in dry layers).
    #[must_use]
    pub fn tracer(&self) -> Vec<Vec<f64>> {
        self.tracer
            .iter()
            .enumerate()
            .map(|(c, row)| {
                row.iter()
                    .enumerate()
                    .map(|(k, mass)| {
                        let volume = self.area[c][k] * self.cells[c].length;
                        if volume > 0.0 {
                            mass / volume
                        } else {
                            0.0
                        }
                    })
                    .collect()
            })
            .collect()
    }

    /// Passive inventories, concentration × m³, per cell and layer.
    #[must_use]
    pub fn tracer_mass(&self) -> &[Vec<f64>] {
        &self.tracer
    }

    /// Raw salt-content inventory per cell and layer, including very thin layers.
    #[must_use]
    pub fn salt_mass(&self) -> &[Vec<f64>] {
        &self.salt
    }

    fn fill_column_props(&self, section: &Section, col: &mut Column) {
        let n = col.area.len();
        let t = self.params.temperature;
        col.rho.clear();
        col.rho.extend(col.sal.iter().map(|&s| density(s, t)));
        col.width.clear();
        col.perim.clear();
        let mut prev_perim = 0.0;
        for (idx, &z) in col.levels.iter().enumerate() {
            let p = section.props(z);
            col.width.push(p.width);
            if idx > 0 {
                let k = idx - 1;
                if k + 1 == n {
                    col.perim.push(prev_perim);
                } else {
                    col.perim.push((prev_perim - p.perim).max(0.0));
                }
            }
            prev_perim = p.perim;
        }
    }

    /// Populate `col` with a still stack at `level` and `interfaces` without reallocating.
    fn fill_stack(
        &self,
        section: &Section,
        level: f64,
        interfaces: &[f64],
        salinity: &[f64],
        col: &mut Column,
    ) {
        let n = self.params.layers;
        let bed = section.bed();
        let top = level.max(bed);
        col.levels.clear();
        col.levels.push(top);
        let mut last = top;
        for &i in &interfaces[..n - 1] {
            let z = i.clamp(bed, last);
            col.levels.push(z);
            last = z;
        }
        col.levels.push(bed);
        col.area.clear();
        for k in 0..n {
            col.area
                .push(section.props(col.levels[k]).area - section.props(col.levels[k + 1]).area);
        }
        col.sal.clear();
        col.sal.extend_from_slice(salinity);
        self.fill_column_props(section, col);
    }

    /// The layers of a section at `level` with `interfaces`, still.
    fn stack(&self, section: &Section, level: f64, interfaces: &[f64], salinity: &[f64]) -> Column {
        let mut col = Column::default();
        self.fill_stack(section, level, interfaces, salinity, &mut col);
        col
    }

    /// Populate `col` with cell `c`'s current column without cloning `Section` or reallocating.
    fn fill_cell_column(&mut self, c: usize, col: &mut Column) {
        let n = self.params.layers;
        col.levels.resize(n + 1, 0.0);
        {
            let sec = &self.cells[c].section;
            col.levels[n] = sec.bed();
            let mut below = 0.0;
            for k in (0..n).rev() {
                below += self.area[c][k];
                col.levels[k] = level_at(sec, below, self.guess[c][k]);
            }
        }
        self.guess[c].clone_from(&col.levels);
        let len = self.cells[c].length;
        col.sal.clear();
        for k in 0..n {
            let v = self.area[c][k] * len;
            let s = if v > 1e-9 {
                self.salt[c][k] / v
            } else {
                self.nearest_salinity(c, k)
            };
            col.sal.push(s);
        }
        col.area.clear();
        col.area.extend_from_slice(&self.area[c]);
        let t = self.params.temperature;
        col.rho.clear();
        col.rho.extend(col.sal.iter().map(|&s| density(s, t)));
        col.width.clear();
        col.perim.clear();
        let sec = &self.cells[c].section;
        let mut prev_perim = 0.0;
        for (idx, &z) in col.levels.iter().enumerate() {
            let p = sec.props(z);
            col.width.push(p.width);
            if idx > 0 {
                let k = idx - 1;
                if k + 1 == n {
                    col.perim.push(prev_perim);
                } else {
                    col.perim.push((prev_perim - p.perim).max(0.0));
                }
            }
            prev_perim = p.perim;
        }
    }

    /// A cell's column now.
    #[allow(dead_code)]
    fn cell_column(&mut self, c: usize) -> Column {
        let mut col = Column::default();
        self.fill_cell_column(c, &mut col);
        col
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

    /// Layer `k`'s cross-sectional area and effective width standing at or above `z_sill`.
    /// When the layer's bottom is already at or above `z_sill` (flat bed, shallower side of a step,
    /// or upper layers above the sill), returns `(col.area[k], col.width[k].max(1e-6))` bit-identically.
    /// Across a bed step (`col.levels[k + 1] < z_sill`), clips out dead pocket area blocked by the
    /// opposing bed wall so sill opening scales smoothly with `hi - z_sill` instead of jumping to the
    /// full sub-sill pocket area at `H_MIN`.
    fn layer_aperture_above(
        &self,
        fi: usize,
        end: End,
        other: End,
        col: &Column,
        k: usize,
        z_sill: f64,
    ) -> (f64, f64) {
        // Preserve the original order of the thin-layer tests, including
        // the roundoff tolerance at the bed, when no profile is present.
        let opening = self.openings.get(fi).and_then(Option::as_ref);
        let unobstructed = col.levels[k + 1] >= z_sill - 1e-12;
        if unobstructed && opening.is_none() {
            return (col.area[k], col.width[k].max(1e-6));
        }
        let top = col.levels[k];
        if top <= z_sill {
            return (0.0, col.width[k].max(1e-6));
        }
        let cell_idx = match end {
            End::Cell(c) => Some(c),
            End::Port(_) => match other {
                End::Cell(c) => Some(c),
                End::Port(_) => None,
            },
        };
        let lo = col.levels[k + 1].max(z_sill);
        let (area, width) = if unobstructed {
            (col.area[k], col.width[k].max(1e-6))
        } else if let Some(c) = cell_idx {
            let sec = &self.cells[c].section;
            let p_hi = sec.props(top);
            let p_lo = sec.props(lo);
            let a_above = (p_hi.area - p_lo.area).max(0.0);
            let w_eff = p_hi.width.max(p_lo.width).max(1e-6);
            (a_above, w_eff)
        } else {
            (col.area[k], col.width[k].max(1e-6))
        };
        if let Some(section) = opening {
            let high = section.props(top);
            let low = section.props(lo);
            let limit = (high.area - low.area).max(0.0);
            if limit < area {
                return (limit, width.min(high.width.max(low.width).max(1e-6)));
            }
        }
        (area, width)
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
    /// Invalid boundary, timestep or wind. Use `try_advance` for fallible calls.
    pub fn advance(
        &mut self,
        dt: f64,
        from: &[Boundary],
        to: &[Boundary],
        wind_from: (f64, f64),
        wind_to: (f64, f64),
    ) -> Report {
        self.try_advance(dt, from, to, wind_from, wind_to)
            .expect("valid layered advance boundaries and timestep")
    }

    /// Inspect the current explicit CFL-limiting face without advancing state:
    /// returns `(face_index, dt_cfl_s, face_dx_m, depth_m, umax_m_s, is_port_face)`.
    pub fn cfl_limiting_face(&mut self) -> (usize, f64, f64, f64, f64, bool) {
        let n = self.params.layers;
        let nc = self.cells.len();
        let mut cols = std::mem::take(&mut self.scratch.cols);
        if cols.len() < nc {
            cols.resize_with(nc, Column::default);
        }
        for (c, col) in cols.iter_mut().enumerate().take(nc) {
            self.fill_cell_column(c, col);
        }
        let mut best_fi = 0usize;
        let mut best_dt = f64::INFINITY;
        let mut best_dx = 0.0;
        let mut best_depth = 0.0;
        let mut best_umax = 0.0;
        let mut best_is_port = false;
        for (fi, face) in self.faces.iter().enumerate() {
            let is_port = matches!(face.from, End::Port(_)) || matches!(face.to, End::Port(_));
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
                let dt_f = self.params.courant * face.dx / speed;
                if dt_f < best_dt {
                    best_dt = dt_f;
                    best_fi = fi;
                    best_dx = face.dx;
                    best_depth = depth;
                    best_umax = umax;
                    best_is_port = is_port;
                }
            }
        }
        self.scratch.cols = cols;
        (
            best_fi,
            best_dt,
            best_dx,
            best_depth,
            best_umax,
            best_is_port,
        )
    }

    /// Fallible version of `advance`; validation precedes mutation.
    ///
    /// # Errors
    /// Invalid boundary, timestep or wind.
    pub fn try_advance(
        &mut self,
        dt: f64,
        from: &[Boundary],
        to: &[Boundary],
        wind_from: (f64, f64),
        wind_to: (f64, f64),
    ) -> Result<Report, BlockError> {
        let mut zero = std::mem::take(&mut self.scratch.zero_tracer);
        ensure_2d(&mut zero, self.ports, self.params.layers, 0.0);
        let res = self.advance_transport(dt, from, to, wind_from, wind_to, &zero, &zero);
        self.scratch.zero_tracer = zero;
        res
    }

    /// Advance the same water/salt equations with passive boundary tracer
    /// concentrations interpolated at the same substep times. The legacy
    /// `advance` uses zero incoming boundary tracer and the identical solver.
    ///
    /// # Errors
    /// Invalid timestep/wind, boundary shape/value or tracer concentration.
    /// Validation completes before any state is changed.
    #[allow(clippy::too_many_arguments)]
    pub fn advance_transport(
        &mut self,
        dt: f64,
        from: &[Boundary],
        to: &[Boundary],
        wind_from: (f64, f64),
        wind_to: (f64, f64),
        tracer_from: &[Vec<f64>],
        tracer_to: &[Vec<f64>],
    ) -> Result<Report, BlockError> {
        let n = self.params.layers;
        if !dt.is_finite()
            || dt < 0.0
            || [wind_from.0, wind_from.1, wind_to.0, wind_to.1]
                .iter()
                .any(|x| !x.is_finite())
        {
            return Err(BlockError(
                "finite nonnegative timestep and finite wind required".into(),
            ));
        }
        for bounds in [from, to] {
            if bounds.len() != self.ports
                || bounds.iter().any(|b| match b {
                    Boundary::Level {
                        level,
                        interfaces,
                        salinity,
                    } => !valid_stack(*level, interfaces, salinity, n),
                    Boundary::Flow { q, salinity } => {
                        !q.is_finite() || !salinity.is_finite() || *salinity < 0.0
                    }
                    Boundary::Closed => false,
                })
            {
                return Err(BlockError(
                    "one valid hydraulic boundary per port, with one salinity per layer".into(),
                ));
            }
        }
        for values in [tracer_from, tracer_to] {
            if values.len() != self.ports
                || values
                    .iter()
                    .any(|row| row.len() != n || row.iter().any(|v| !v.is_finite() || *v < 0.0))
            {
                return Err(BlockError(
                    "one finite nonnegative tracer value per port and layer".into(),
                ));
            }
        }
        let mut rep = Report {
            ports: vec![Totals::default(); self.ports],
            port_layers: vec![vec![Totals::default(); n]; self.ports],
            ..Report::default()
        };
        #[cfg(feature = "hydraulic-midpoint")]
        if dt > 0.0 {
            self.midpoint = None;
        }
        let mut t = 0.0;
        #[cfg(feature = "hydraulic-diagnostics")]
        self.diagnostic.reset();
        let mut bounds_work = std::mem::take(&mut self.scratch.bounds);
        let mut tracer_work = std::mem::take(&mut self.scratch.btracer);
        ensure_2d(&mut tracer_work, self.ports, n, 0.0);
        while t < dt - 1e-9 {
            let f = t / dt;
            bounds_work.clear();
            bounds_work.extend(from.iter().zip(to).map(|(a, b)| between(a, b, f)));
            let wind = (
                wind_from.0 + f * (wind_to.0 - wind_from.0),
                wind_from.1 + f * (wind_to.1 - wind_from.1),
            );
            for (pi, (a, b)) in tracer_from.iter().zip(tracer_to).enumerate() {
                for (k, (&x, &y)) in a.iter().zip(b).enumerate() {
                    tracer_work[pi][k] = x + f * (y - x);
                }
            }
            let h = self.substep(dt - t, &bounds_work, &tracer_work, wind, &mut rep);
            t += h;
            rep.substeps += 1;
        }
        self.scratch.bounds = bounds_work;
        self.scratch.btracer = tracer_work;
        Ok(rep)
    }

    #[allow(clippy::too_many_lines)]
    fn substep(
        &mut self,
        left: f64,
        bounds: &[Boundary],
        boundary_tracer: &[Vec<f64>],
        wind: (f64, f64),
        rep: &mut Report,
    ) -> f64 {
        let n = self.params.layers;
        let nc = self.cells.len();
        let nf = self.faces.len();
        let p = self.params.clone();
        let mut cols = std::mem::take(&mut self.scratch.cols);
        if cols.len() != nc {
            cols.resize_with(nc, Column::default);
        }
        for (c, col) in cols.iter_mut().enumerate() {
            self.fill_cell_column(c, col);
        }
        // Ports' columns, on their cell's section.
        let mut pcols = std::mem::take(&mut self.scratch.pcols);
        if pcols.len() != self.ports {
            pcols.resize_with(self.ports, || None);
        }
        for (pi, b) in bounds.iter().enumerate() {
            let fi = self.port_face[pi];
            let face = &self.faces[fi];
            let ((End::Cell(cell), End::Port(_)) | (End::Port(_), End::Cell(cell))) =
                (face.from, face.to)
            else {
                unreachable!("a port's face has its cell")
            };
            let sec = &self.cells[cell].section;
            match b {
                Boundary::Level {
                    level,
                    interfaces,
                    salinity,
                } => {
                    let col_slot = pcols[pi].get_or_insert_with(Column::default);
                    self.fill_stack(sec, *level, interfaces, salinity, col_slot);
                }
                _ => {
                    pcols[pi] = None;
                }
            }
        }
        // The step: the fastest external wave plus the flow.
        let mut h = left;
        #[cfg(feature = "hydraulic-diagnostics")]
        let mut diagnostic_limit = (f64::INFINITY, 0usize);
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
                #[cfg(feature = "hydraulic-diagnostics")]
                if p.courant * face.dx / speed < diagnostic_limit.0 {
                    diagnostic_limit = (p.courant * face.dx / speed, fi);
                }
            }
        }
        #[cfg(feature = "hydraulic-diagnostics")]
        if self.diagnostic.equal_partition {
            h = left / (left / h).ceil();
        }
        if self.min_substep_s > 0.0 && h < self.min_substep_s && left > self.min_substep_s {
            rep.unstable += 1;
            h = self.min_substep_s;
        }
        #[cfg(feature = "hydraulic-diagnostics")]
        let mut diagnostic_faces = if self.diagnostic.enabled {
            vec![vec![0.0; n * 9]; self.faces.len()]
        } else {
            Vec::new()
        };
        #[cfg(feature = "hydraulic-diagnostics")]
        let diagnostic_old_area = if self.diagnostic.enabled {
            self.area.clone()
        } else {
            Vec::new()
        };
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
        let wind_tau = RHO_AIR * cd * speed * speed;
        self.scratch.wind_tau = wind_tau;
        // Momentum, face by face.
        let mut unew = std::mem::take(&mut self.scratch.unew);
        ensure_2d(&mut unew, nf, n, 0.0);
        for (dst, src) in unew.iter_mut().zip(&self.u) {
            dst.copy_from_slice(src);
        }
        let mut rhs = std::mem::take(&mut self.scratch.rhs);
        let mut diag = std::mem::take(&mut self.scratch.diag);
        let mut lower = std::mem::take(&mut self.scratch.lower);
        let mut upper = std::mem::take(&mut self.scratch.upper);
        let mut wet = std::mem::take(&mut self.scratch.wet);
        let mut a_face = std::mem::take(&mut self.scratch.a_face);
        let mut tri_c = std::mem::take(&mut self.scratch.tri_c);
        let mut tri_d = std::mem::take(&mut self.scratch.tri_d);
        let mut tri_x = std::mem::take(&mut self.scratch.tri_x);
        let mut tri_order = std::mem::take(&mut self.scratch.tri_order);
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
            rhs.clear();
            rhs.resize(n, 0.0);
            diag.clear();
            diag.resize(n, 1.0);
            lower.clear();
            lower.resize(n, 0.0);
            upper.clear();
            upper.resize(n, 0.0);
            wet.clear();
            wet.resize(n, false);
            a_face.clear();
            let z_sill = self.aperture_floor(fi, l.levels[n].max(r.levels[n]));
            for k in 0..n {
                let (al, wl) = self.layer_aperture_above(fi, face.from, face.to, l, k, z_sill);
                let (ar, wr) = self.layer_aperture_above(fi, face.to, face.from, r, k, z_sill);
                a_face.push(if al < H_MIN * wl || ar < H_MIN * wr {
                    al.max(ar)
                } else {
                    f64::midpoint(al, ar)
                });
            }
            for k in 0..n {
                let (al, wl) = self.layer_aperture_above(fi, face.from, face.to, l, k, z_sill);
                let (ar, wr) = self.layer_aperture_above(fi, face.to, face.from, r, k, z_sill);
                let thin_l = al < H_MIN * wl;
                let thin_r = ar < H_MIN * wr;
                if thin_l && thin_r {
                    continue;
                }
                let a = a_face[k];
                if a < H_MIN * width {
                    continue;
                }
                // The level the push is taken at. A layer only pushes and flows
                // through the aperture above both beds and any intervening crest
                // (Krvavica et al., p. 53); below `z_sill`, the sill wall holds it.
                let zm = if thin_l || thin_r {
                    let (wet_side, dry) = if thin_l { (r, l) } else { (l, r) };
                    let lo = self.aperture_floor(fi, wet_side.levels[k + 1].max(dry.levels[n]));
                    let hi = wet_side.levels[k];
                    if hi - lo < H_MIN {
                        continue;
                    }
                    f64::midpoint(lo, hi)
                } else {
                    let lo_l = l.levels[k + 1].max(z_sill);
                    let lo_r = r.levels[k + 1].max(z_sill);
                    f64::midpoint(
                        f64::midpoint(lo_l, l.levels[k]),
                        f64::midpoint(lo_r, r.levels[k]),
                    )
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
                if self.geom_form_drag && width <= self.form_drag_max_width_m {
                    let dx_f = face.dx.max(1.0);
                    let w_ref = width.max(10.0);
                    let mut c_drag_per_m = 0.0_f64;
                    let a_min = l.area[k].min(r.area[k]);
                    let a_max = l.area[k].max(r.area[k]);
                    if a_min > 1.0 && a_max > a_min {
                        // Mesh-invariant symmetric constriction/expansion drag density (1/m):
                        // scales linearly with |dA|/A_max over dx, weighted by dimensionless
                        // sharpness (|dA|/A_max) * (W / dx) so subdividing a physical transition
                        // preserves its integrated head loss rather than vanishing as 1/N.
                        let da_frac = 1.0 - a_min / a_max;
                        let sharpness = (da_frac * w_ref / dx_f).min(1.5);
                        c_drag_per_m += 0.75 * da_frac * sharpness / dx_f;
                    }
                    let mut kappa_sum = 0.0_f64;
                    let mut n_nb = 0_u32;
                    for nb in [face.prev, face.next].into_iter().flatten() {
                        let mut d_deg = (face.azimuth - self.faces[nb].azimuth).abs() % 360.0;
                        if d_deg > 180.0 {
                            d_deg = 360.0 - d_deg;
                        }
                        let ds = f64::midpoint(dx_f, self.faces[nb].dx.max(1.0));
                        kappa_sum += d_deg.to_radians() / ds;
                        n_nb += 1;
                    }
                    if n_nb > 0 {
                        // Physical centerline curvature kappa = |dtheta/ds| (rad/m) and
                        // dimensionless bend tightness kappa * W = W / R_curv (invariant under N-way mesh refinement).
                        let kappa = kappa_sum / f64::from(n_nb);
                        let tightness = (kappa * w_ref).min(2.0);
                        c_drag_per_m += kappa * (1.2 + 1.6 * tightness);
                    }
                    if c_drag_per_m > 0.0 {
                        diag[k] += h * 0.5 * c_drag_per_m * u.abs();
                    }
                }
                let (k_draft, k_por) = self.face_keels[fi];
                if k_draft > 0.0 {
                    let z_surf = f64::midpoint(l.levels[0], r.levels[0]);
                    let z_keel = z_surf - k_draft;
                    let hi_k = f64::midpoint(l.levels[k], r.levels[k]);
                    let lo_k = f64::midpoint(l.levels[k + 1], r.levels[k + 1]);
                    let dz_k = (hi_k - lo_k).max(1e-6);
                    let blocked = ((hi_k - z_keel.max(lo_k)).max(0.0) / dz_k).clamp(0.0, 1.0);
                    if blocked > 0.0 {
                        let open_f = ((1.0 - blocked) + k_por * blocked).max(0.01);
                        let c_loss = 1.8 * ((1.0 / open_f) - 1.0).powi(2);
                        diag[k] += h * c_loss * (u.abs() + 0.15) / face.dx.max(1.0);
                    }
                }
                #[cfg(feature = "hydraulic-diagnostics")]
                if self.diagnostic.enabled {
                    diagnostic_faces[fi][9 * k + 1] = -dp / (rho * face.dx);
                    diagnostic_faces[fi][9 * k + 2] = adv;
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
                let mut ci = p.interfacial * du * bi;
                if !self.reversal_drag.is_empty() && k + 2 == n {
                    let u = self.u[fi][k];
                    let v = self.u[fi][k + 1];
                    if u * v < 0.0 {
                        // Fade to zero at either slack. The factor is bounded
                        // by one and invariant under reversing the face.
                        let opposition = -4.0 * u * v / (du * du + 1e-12);
                        ci += self.reversal_drag[fi] * opposition * du * bi;
                    }
                }
                // Consistent Richardson-braked and donor-volume-bounded momentum entrainment:
                // matches the exact water/salt entrainment closure so entrained momentum never
                // uses an undamped coefficient when vertical mass entrainment is Ri-suppressed.
                let rho_top = f64::midpoint(l.rho[k], r.rho[k]);
                let rho_bot = f64::midpoint(l.rho[k + 1], r.rho[k + 1]);
                let gp_f = G * (rho_bot - rho_top).max(0.0) / rho_bot.max(990.0);
                let h_pair_f = ((ak + ak1) / width.max(1e-6)).max(0.1);
                let ri_f = gp_f * h_pair_f / (du * du + 1e-4);
                let ent_f = if self.ri_beta_ent > 0.0 {
                    p.entrainment / (1.0 + self.ri_beta_ent * ri_f).powf(1.5)
                } else {
                    p.entrainment
                };
                let w_wind_f = if k == 0 && self.top_wind_m > 0.0 && wind_tau > 0.0 {
                    let u_star_sq = wind_tau / rho_top.max(990.0);
                    let h0_f = (ak / width.max(1e-6)).max(0.25);
                    2.0 * self.top_wind_m * u_star_sq * u_star_sq.sqrt() / (gp_f * h0_f + u_star_sq)
                } else {
                    0.0
                };
                let w_slot_f = if self.slot_shear_ent > 0.0 && k + 2 == n {
                    let h_tot_f =
                        f64::midpoint(l.levels[0] - l.levels[n], r.levels[0] - r.levels[n]);
                    if h_tot_f > self.slot_min_depth_m && p.manning > 0.0 {
                        let rh_b = (ak1 / f64::midpoint(l.perim[k + 1], r.perim[k + 1]).max(1.0))
                            .max(0.25);
                        let u_star_b =
                            G.sqrt() * p.manning * self.u[fi][k + 1].abs() / rh_b.powf(1.0 / 6.0);
                        let u_star_b2 = u_star_b * u_star_b;
                        let h_b_f = (ak1 / width.max(1e-6)).max(0.25);
                        self.slot_shear_ent * u_star_b2 * u_star_b
                            / (gp_f * h_b_f + u_star_b2 + 1e-6)
                    } else {
                        0.0
                    }
                } else {
                    0.0
                };
                let we =
                    ((ent_f * du + w_wind_f + w_slot_f) * bi).min(MAX_SHARE * ak1 / h.max(1e-9));
                // Layer k (above): stress and the entrained water's momentum.
                upper[k] = h * (ci + we) / ak;
                diag[k] += upper[k];
                // Layer k+1 (below): stress.
                lower[k + 1] = h * ci / ak1;
                diag[k + 1] += lower[k + 1];
            }
            // Solve the tridiagonal system across the wet layers.
            tridiagonal_into(
                &lower,
                &diag,
                &upper,
                &rhs,
                &wet,
                &mut tri_c,
                &mut tri_d,
                &mut tri_x,
                &mut tri_order,
            );
            #[cfg(feature = "hydraulic-diagnostics")]
            if self.diagnostic.enabled {
                for k in 0..n {
                    diagnostic_faces[fi][9 * k + 3] = diag[k];
                    diagnostic_faces[fi][9 * k + 4] = lower[k];
                    diagnostic_faces[fi][9 * k + 5] = upper[k];
                }
            }
            for k in 0..n {
                unew[fi][k] = if wet[k] { tri_x[k] } else { 0.0 };
            }
        }
        self.scratch.rhs = rhs;
        self.scratch.diag = diag;
        self.scratch.lower = lower;
        self.scratch.upper = upper;
        self.scratch.wet = wet;
        self.scratch.a_face = a_face;
        self.scratch.tri_c = tri_c;
        self.scratch.tri_d = tri_d;
        self.scratch.tri_x = tri_x;
        self.scratch.tri_order = tri_order;
        #[cfg(feature = "hydraulic-diagnostics")]
        if self.diagnostic.enabled {
            for (fi, row) in diagnostic_faces.iter_mut().enumerate() {
                for k in 0..n {
                    row[9 * k] = self.u[fi][k];
                    row[9 * k + 6] = unew[fi][k];
                }
            }
        }
        std::mem::swap(&mut self.u, &mut unew);
        self.scratch.unew = unew;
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
        let mut q = std::mem::take(&mut self.scratch.q_work);
        ensure_2d(&mut q, nf, n, 0.0);
        for (fi, face) in self.faces.iter().enumerate() {
            let z_sill_q = match (side(face.from), side(face.to)) {
                (Some(lc), Some(rc)) => {
                    Some(self.aperture_floor(fi, lc.levels[n].max(rc.levels[n])))
                }
                _ => None,
            };
            for k in 0..n {
                let u = self.u[fi][k];
                let ((al, wl), (ar, wr)) = if let (Some(zs), Some(lc), Some(rc)) =
                    (z_sill_q, side(face.from), side(face.to))
                {
                    (
                        self.layer_aperture_above(fi, face.from, face.to, lc, k, zs),
                        self.layer_aperture_above(fi, face.to, face.from, rc, k, zs),
                    )
                } else {
                    (
                        area_of(face.from, k, face.to),
                        area_of(face.to, k, face.from),
                    )
                };
                let a = if al >= H_MIN * wl && ar >= H_MIN * wr {
                    f64::midpoint(al, ar)
                } else if u >= 0.0 {
                    al
                } else {
                    ar
                };
                let mut a_eff_keel = a;
                let (k_draft, k_por) = self.face_keels[fi];
                if k_draft > 0.0 {
                    if let (Some(lc), Some(rc)) = (side(face.from), side(face.to)) {
                        let z_surf = f64::midpoint(lc.levels[0], rc.levels[0]);
                        let z_keel = z_surf - k_draft;
                        let hi_k = f64::midpoint(lc.levels[k], rc.levels[k]);
                        let lo_k = f64::midpoint(lc.levels[k + 1], rc.levels[k + 1]);
                        let dz_k = (hi_k - lo_k).max(1e-6);
                        let blocked = ((hi_k - z_keel.max(lo_k)).max(0.0) / dz_k).clamp(0.0, 1.0);
                        let open_f = ((1.0 - blocked) + k_por * blocked).clamp(0.01, 1.0);
                        a_eff_keel *= open_f;
                    }
                }
                q[fi][k] = u * a_eff_keel;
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
        #[cfg(feature = "hydraulic-diagnostics")]
        if self.diagnostic.enabled {
            for (fi, row) in diagnostic_faces.iter_mut().enumerate() {
                for k in 0..n {
                    row[9 * k + 7] = q[fi][k];
                }
            }
        }
        self.transport(h, bounds, boundary_tracer, &cols, &pcols, q, rep);
        #[cfg(feature = "hydraulic-diagnostics")]
        if self.diagnostic.enabled {
            for (fi, row) in diagnostic_faces.iter_mut().enumerate() {
                for k in 0..n {
                    row[9 * k + 8] = self.q[fi][k];
                }
            }
            let mut row = vec![
                self.diagnostic.elapsed,
                h,
                left,
                diagnostic_limit.0,
                diagnostic_limit.1 as f64,
            ];
            row.extend(diagnostic_faces.into_iter().flatten());
            row.extend(diagnostic_old_area.into_iter().flatten());
            row.extend(self.area.iter().flatten().copied());
            row.extend(cols.iter().flat_map(|c| c.levels.iter().copied()));
            for col in &pcols {
                row.extend(
                    col.as_ref()
                        .map_or_else(|| vec![0.0; n + 1], |c| c.levels.clone()),
                );
            }
            self.diagnostic.trace.push(row);
            self.diagnostic.elapsed += h;
        }
        self.scratch.cols = cols;
        self.scratch.pcols = pcols;
        self.scratch.wind_tau = 0.0;
        h
    }

    // Shared accepted-water and scalar update. The research controls call
    // this same kernel with a declared carrier, bypassing momentum only.
    #[allow(clippy::too_many_arguments, clippy::too_many_lines)]
    fn transport(
        &mut self,
        h: f64,
        bounds: &[Boundary],
        boundary_tracer: &[Vec<f64>],
        cols: &[Column],
        pcols: &[Option<Column>],
        q: Vec<Vec<f64>>,
        rep: &mut Report,
    ) {
        self.transport_amounts(
            h,
            bounds,
            boundary_tracer,
            cols,
            pcols,
            q,
            rep,
            #[cfg(feature = "hydraulic-midpoint")]
            None,
        );
    }

    // The ordinary None path retains its rate arithmetic. The research adapter
    // supplies exact, independently donor-admitted amounts: converting amount/h
    // back to amount can change a floating-point bit and break shared ownership.
    #[allow(clippy::too_many_arguments, clippy::too_many_lines)]
    fn transport_amounts(
        &mut self,
        h: f64,
        bounds: &[Boundary],
        boundary_tracer: &[Vec<f64>],
        cols: &[Column],
        pcols: &[Option<Column>],
        mut q: Vec<Vec<f64>>,
        rep: &mut Report,
        #[cfg(feature = "hydraulic-midpoint")] preaccepted: Option<&[Vec<f64>]>,
    ) {
        let n = self.params.layers;
        let p = self.params.clone();
        #[cfg(test)]
        let mut trace = self
            .record_transport_trace
            .then(|| transport_trace::TransportTrace {
                h,
                requested_volume: q
                    .iter()
                    .map(|row| row.iter().map(|v| v * h).collect())
                    .collect(),
                ..transport_trace::TransportTrace::default()
            });
        #[cfg(all(test, feature = "hydraulic-midpoint"))]
        if let (Some(trace), Some(amounts)) = (&mut trace, preaccepted) {
            trace.requested_volume = amounts.to_vec();
        }
        for c in 0..self.cells.len() {
            #[cfg(feature = "hydraulic-midpoint")]
            if preaccepted.is_some() {
                break;
            }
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
        // Accepted advection plus symmetric dispersion exchanges must not
        // spend more than a cell-layer's initial volume. A per-face cap
        // alone did not prevent advection + dispersion from overdrawing
        // salt, which the old inventory floor silently created back.
        // This limiter depends only on water, never on either scalar.
        let nc = self.cells.len();
        let nf = self.faces.len();
        let mut outward = std::mem::take(&mut self.scratch.outward);
        let mut exchange = std::mem::take(&mut self.scratch.exchange);
        let mut requested = std::mem::take(&mut self.scratch.requested);
        ensure_2d(&mut outward, nc, n, 0.0);
        ensure_2d(&mut exchange, nf, n, 0.0);
        ensure_2d(&mut requested, nc, n, 0.0);
        for (fi, face) in self.faces.iter().enumerate() {
            for k in 0..n {
                let vol = q[fi][k] * h;
                #[cfg(feature = "hydraulic-midpoint")]
                let vol = preaccepted.map_or(vol, |amounts| amounts[fi][k]);
                let src = if vol >= 0.0 { face.from } else { face.to };
                if let End::Cell(c) = src {
                    outward[c][k] += vol.abs();
                }
                if p.dispersion > 0.0 && vol.abs() > 0.0 {
                    let cap = [face.from, face.to]
                        .iter()
                        .map(|end| match end {
                            End::Cell(c) => self.area[*c][k] * self.cells[*c].length,
                            End::Port(_) => f64::INFINITY,
                        })
                        .fold(f64::INFINITY, f64::min);
                    let e = (p.dispersion * q[fi][k].abs() / face.dx * h).min(0.25 * cap);
                    exchange[fi][k] = e;
                    for end in [face.from, face.to] {
                        if let End::Cell(c) = end {
                            requested[c][k] += e;
                        }
                    }
                }
            }
        }
        let mut factor = std::mem::take(&mut self.scratch.factor);
        ensure_2d(&mut factor, nc, n, 1.0);
        for c in 0..nc {
            for k in 0..n {
                let held = self.area[c][k] * self.cells[c].length;
                let remaining = (held - outward[c][k]).max(0.0);
                if requested[c][k] > remaining {
                    factor[c][k] = remaining / requested[c][k];
                }
            }
        }
        for (fi, face) in self.faces.iter().enumerate() {
            for k in 0..n {
                let scale = [face.from, face.to]
                    .iter()
                    .map(|end| match end {
                        End::Cell(c) => factor[*c][k],
                        End::Port(_) => 1.0,
                    })
                    .fold(1.0_f64, f64::min);
                exchange[fi][k] *= scale;
                for end in [face.from, face.to] {
                    if let End::Cell(c) = end {
                        outward[c][k] += exchange[fi][k];
                    }
                }
            }
        }
        // Form whole-donor partitions before any face is booked. Salt and dye
        // share the routine and accepted water, but never choose each other's
        // nonlinear slopes or fallback. None takes the original arithmetic.
        let reconstruction = if self.transport_scheme == TransportScheme::DonorCell {
            None
        } else {
            Some(self.scalar_reconstruction(h, &q, &exchange, cols, &mut rep.transport))
        };
        // Both scalars use the exact same pre-step concentrations, accepted
        // q and exchange volumes. Store retained inventory plus nonnegative
        // incoming amounts, avoiding a negative-inventory floor entirely.
        let sal_of = |e: End, k: usize| -> f64 {
            match e {
                End::Cell(c) => {
                    let volume = self.area[c][k] * self.cells[c].length;
                    if volume > 0.0 {
                        self.salt[c][k] / volume
                    } else {
                        0.0
                    }
                }
                End::Port(pi) => match &bounds[pi] {
                    Boundary::Flow { salinity, .. } => *salinity,
                    _ => pcols[pi].as_ref().map_or(0.0, |col| col.sal[k]),
                },
            }
        };
        let mut tracer_conc = std::mem::take(&mut self.scratch.tracer_conc);
        ensure_2d(&mut tracer_conc, nc, n, 0.0);
        for (c, row) in tracer_conc.iter_mut().enumerate() {
            let len = self.cells[c].length;
            for (k, val) in row.iter_mut().enumerate() {
                let v = self.area[c][k] * len;
                *val = if v > 0.0 { self.tracer[c][k] / v } else { 0.0 };
            }
        }
        let dye_of = |e: End, k: usize| -> f64 {
            match e {
                End::Cell(c) => tracer_conc[c][k],
                End::Port(pi) => boundary_tracer[pi][k],
            }
        };
        let mut dvol = std::mem::take(&mut self.scratch.dvol);
        let mut salt_in = std::mem::take(&mut self.scratch.salt_in);
        let mut tracer_in = std::mem::take(&mut self.scratch.tracer_in);
        ensure_2d(&mut dvol, nc, n, 0.0);
        ensure_2d(&mut salt_in, nc, n, 0.0);
        ensure_2d(&mut tracer_in, nc, n, 0.0);
        for (fi, face) in self.faces.iter().enumerate() {
            for k in 0..n {
                let qq = q[fi][k];
                let src = if qq >= 0.0 { face.from } else { face.to };
                let vol = qq * h; // from -> to
                #[cfg(feature = "hydraulic-midpoint")]
                let vol = preaccepted.map_or(vol, |amounts| amounts[fi][k]);
                let e = exchange[fi][k];
                let salt_partition = reconstruction.as_ref().and_then(|r| match src {
                    End::Cell(c) => r.salt[c][k],
                    End::Port(_) => None,
                });
                let dye_partition = reconstruction.as_ref().and_then(|r| match src {
                    End::Cell(c) => r.tracer[c][k],
                    End::Port(_) => None,
                });
                let diff_salt = e * (sal_of(face.from, k) - sal_of(face.to, k));
                let diff_dye = e * (dye_of(face.from, k) - dye_of(face.to, k));
                let mass = if let Some(partition) = salt_partition {
                    let adv = if qq >= 0.0 {
                        partition.outgoing(fi)
                    } else {
                        -partition.outgoing(fi)
                    };
                    adv + diff_salt
                } else {
                    vol * sal_of(src, k) + diff_salt
                };
                let dye = if let Some(partition) = dye_partition {
                    let adv = if qq >= 0.0 {
                        partition.outgoing(fi)
                    } else {
                        -partition.outgoing(fi)
                    };
                    adv + diff_dye
                } else {
                    vol * dye_of(src, k) + diff_dye
                };
                #[cfg(test)]
                if let Some(trace) = &mut trace {
                    trace.faces.push(transport_trace::FaceTrace {
                        face: fi,
                        layer: k,
                        requested_volume: trace.requested_volume[fi][k],
                        volume: vol,
                        salt: mass,
                        tracer: dye,
                    });
                }
                for (end, other, sign) in [(face.from, face.to, -1.0), (face.to, face.from, 1.0)] {
                    match end {
                        End::Cell(c) => {
                            dvol[c][k] += sign * vol;
                            salt_in[c][k] += if let Some(partition) = salt_partition {
                                let adv = if sign * vol > 0.0 {
                                    partition.outgoing(fi)
                                } else {
                                    0.0
                                };
                                adv + e * sal_of(other, k)
                            } else {
                                (sign * vol).max(0.0) * sal_of(src, k) + e * sal_of(other, k)
                            };
                            tracer_in[c][k] += if let Some(partition) = dye_partition {
                                let adv = if sign * vol > 0.0 {
                                    partition.outgoing(fi)
                                } else {
                                    0.0
                                };
                                adv + e * dye_of(other, k)
                            } else {
                                (sign * vol).max(0.0) * dye_of(src, k) + e * dye_of(other, k)
                            };
                        }
                        End::Port(pi) => {
                            // sign is the change to the port's side: +1 means into the port (out of the block).
                            rep.ports[pi].record(sign * vol, sign * mass, sign * dye);
                            rep.port_layers[pi][k].record(sign * vol, sign * mass, sign * dye);
                        }
                    }
                }
            }
        }
        std::mem::swap(&mut self.q, &mut q);
        self.scratch.q_work = q;
        for c in 0..self.cells.len() {
            let len = self.cells[c].length;
            for k in 0..n {
                let held = self.area[c][k] * len;
                // The min guards only roundoff at exact donor exhaustion,
                // not a negative scalar state: all incoming terms are >= 0.
                debug_assert!(outward[c][k] <= held + 64.0 * f64::EPSILON * held.max(1.0));
                let keep = if held > 0.0 {
                    1.0 - (outward[c][k] / held).min(1.0)
                } else {
                    0.0
                };
                let retained_salt =
                    if let Some(partition) = reconstruction.as_ref().and_then(|r| r.salt[c][k]) {
                        partition.retained
                    } else {
                        self.salt[c][k] * keep
                    };
                let retained_tracer =
                    if let Some(partition) = reconstruction.as_ref().and_then(|r| r.tracer[c][k]) {
                        partition.retained
                    } else {
                        self.tracer[c][k] * keep
                    };
                #[cfg(test)]
                let initial = [held, self.salt[c][k], self.tracer[c][k]];
                self.area[c][k] = (self.area[c][k] + dvol[c][k] / len).max(0.0);
                self.salt[c][k] = retained_salt + salt_in[c][k];
                self.tracer[c][k] = retained_tracer + tracer_in[c][k];
                #[cfg(test)]
                if let Some(trace) = &mut trace {
                    let horizontal = [self.area[c][k] * len, self.salt[c][k], self.tracer[c][k]];
                    trace.cells.push(transport_trace::CellTrace {
                        cell: c,
                        layer: k,
                        initial,
                        retained: [retained_salt, retained_tracer],
                        incoming: [salt_in[c][k], tracer_in[c][k]],
                        horizontal,
                        final_inventory: horizontal,
                        salt_reconstructed: reconstruction
                            .as_ref()
                            .is_some_and(|r| r.salt[c][k].is_some()),
                        tracer_reconstructed: reconstruction
                            .as_ref()
                            .is_some_and(|r| r.tracer[c][k].is_some()),
                    });
                }
            }
        }
        self.scratch.outward = outward;
        self.scratch.exchange = exchange;
        self.scratch.requested = requested;
        self.scratch.factor = factor;
        self.scratch.tracer_conc = tracer_conc;
        self.scratch.dvol = dvol;
        self.scratch.salt_in = salt_in;
        self.scratch.tracer_in = tracer_in;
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
                let rho_k = density(sk, t);
                let rho_b = density(sb, t);
                let inverted = rho_b + 1e-9 < rho_k;
                let gp = G * (rho_b - rho_k).max(0.0) / rho_b;
                let bs = col.width[0].max(1e-6);
                let unstable =
                    inverted || du * du > gp * (self.area[c][k] + self.area[c][k + 1]) / bs;
                if unstable {
                    rep.unstable += 1;
                }
                let h_pair = ((self.area[c][k] + self.area[c][k + 1]) / bs).max(0.1);
                let ri_pair = gp * h_pair / (du * du + 1e-4);
                let ent_coeff = if self.ri_beta_ent > 0.0 {
                    p.entrainment / (1.0 + self.ri_beta_ent * ri_pair).powf(1.5)
                } else {
                    p.entrainment
                };
                let w_wind_c = if k == 0 && self.top_wind_m > 0.0 && self.scratch.wind_tau > 0.0 {
                    let u_star_sq = self.scratch.wind_tau / rho_k.max(990.0);
                    let h0_c = (self.area[c][0] / bs).max(0.25);
                    2.0 * self.top_wind_m * u_star_sq * u_star_sq.sqrt() / (gp * h0_c + u_star_sq)
                } else {
                    0.0
                };
                let w_slot_c = if self.slot_shear_ent > 0.0 && k + 2 == n {
                    let h_tot_c = col.levels[0] - col.levels[n];
                    if h_tot_c > self.slot_min_depth_m && p.manning > 0.0 {
                        let u_bot = faces.iter().map(|&fi| self.u[fi][k + 1].abs()).sum::<f64>()
                            / faces.len().max(1) as f64;
                        let rh_b = (self.area[c][k + 1] / col.perim[k + 1].max(1.0)).max(0.25);
                        let u_star_b = G.sqrt() * p.manning * u_bot / rh_b.powf(1.0 / 6.0);
                        let u_star_b2 = u_star_b * u_star_b;
                        let h_b_c = (self.area[c][k + 1] / bs).max(0.25);
                        self.slot_shear_ent * u_star_b2 * u_star_b / (gp * h_b_c + u_star_b2 + 1e-6)
                    } else {
                        0.0
                    }
                } else {
                    0.0
                };
                // Entrainment: the lower layer's water up, with its salt.
                let dv =
                    ((ent_coeff * du + w_wind_c + w_slot_c) * bi * len * h).min(MAX_SHARE * vb);
                if dv > 0.0 {
                    let dm = dv * sb;
                    let dye = dv * (self.tracer[c][k + 1] / vb);
                    self.area[c][k] += dv / len;
                    self.area[c][k + 1] -= dv / len;
                    self.salt[c][k] += dm;
                    self.salt[c][k + 1] -= dm;
                    self.tracer[c][k] += dye;
                    self.tracer[c][k + 1] -= dye;
                }
                // Exchange: salt alone, never past the two layers' mean.
                let exch_bg = if self.ri_alpha_exch > 0.0 {
                    p.exchange / (1.0 + self.ri_alpha_exch * ri_pair).powi(2)
                } else {
                    p.exchange
                };
                let ks = exch_bg
                    + if unstable {
                        p.instability_exchange
                    } else {
                        0.0
                    };
                if ks > 0.0 {
                    let (vk, vb) = (self.area[c][k] * len, self.area[c][k + 1] * len);
                    let (sk, sb) = (self.salt[c][k] / vk, self.salt[c][k + 1] / vb);
                    let e = (ks * bi * len * h).min(MAX_SHARE * vk * vb / (vk + vb));
                    let dm = e * (sb - sk);
                    let dye = e * (self.tracer[c][k + 1] / vb - self.tracer[c][k] / vk);
                    self.salt[c][k] += dm;
                    self.salt[c][k + 1] -= dm;
                    self.tracer[c][k] += dye;
                    self.tracer[c][k + 1] -= dye;
                }
            }
        }
        // Opt-in lateral cavity tidal-prism exchange (zero ops when empty, preserving baseline identity).
        if !self.harbour_pockets.is_empty() && n >= 2 {
            for &(c, area_m2, alpha_h) in &self.harbour_pockets {
                let z_now = cols[c].levels[0];
                let z_prev = self.prev_surface_z[c];
                self.prev_surface_z[c] = z_now;
                if !z_prev.is_finite() || area_m2 <= 0.0 || alpha_h <= 0.0 {
                    continue;
                }
                let q_prism = alpha_h * area_m2 * (z_now - z_prev).abs() / h.max(1e-9);
                if q_prism <= 0.0 {
                    continue;
                }
                let len = self.cells[c].length;
                for k in 0..n - 1 {
                    let (vk, vb) = (self.area[c][k] * len, self.area[c][k + 1] * len);
                    if vk < 1e-9 || vb < 1e-9 {
                        continue;
                    }
                    // Upper-column cavity mouth pumping weighted toward top interface k = 0.
                    let w_k = 1.0 / (1.0 + k as f64);
                    let e = (q_prism * w_k * h).min(MAX_SHARE * vk * vb / (vk + vb));
                    let dm = e * (self.salt[c][k + 1] / vb - self.salt[c][k] / vk);
                    let dye = e * (self.tracer[c][k + 1] / vb - self.tracer[c][k] / vk);
                    self.salt[c][k] += dm;
                    self.salt[c][k + 1] -= dm;
                    self.tracer[c][k] += dye;
                    self.tracer[c][k + 1] -= dye;
                }
            }
        }
        #[cfg(test)]
        if let Some(mut trace) = trace {
            for cell in &mut trace.cells {
                let (c, k) = (cell.cell, cell.layer);
                cell.final_inventory = [
                    self.area[c][k] * self.cells[c].length,
                    self.salt[c][k],
                    self.tracer[c][k],
                ];
            }
            rep.transport_traces.push(trace);
        }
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

/// Diagnostics returned by parallel-lane Richardson-damped transverse exchange.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct TransverseReport {
    pub water_exchanged_m3: f64,
    pub salt_transferred_a_to_b: f64,
    pub dye_transferred_a_to_b: f64,
    pub mean_ri: f64,
    pub max_ri: f64,
    pub mean_et_m2s: f64,
    pub mean_e_eff_m2s: f64,
    pub total_q_mix_m3s: f64,
}

impl Block {
    /// Research prescribed-carrier transport step bypassing momentum, using
    /// the exact shared production kernel (`Block::transport`).
    ///
    /// # Errors
    /// Returns [`BlockError`] if `h` is non-positive or non-finite, or if face/port
    /// array lengths do not match the block topology.
    pub fn step_prescribed_carrier(
        &mut self,
        h: f64,
        q: Vec<Vec<f64>>,
        bounds: &[Boundary],
        boundary_tracer: &[Vec<f64>],
    ) -> Result<Report, BlockError> {
        let n = self.params.layers;
        if !h.is_finite()
            || h <= 0.0
            || q.len() != self.faces.len()
            || bounds.len() != self.ports
            || boundary_tracer.len() != self.ports
        {
            return Err(BlockError("invalid prescribed carrier arguments".into()));
        }
        let cols: Vec<Column> = (0..self.cells.len()).map(|c| self.cell_column(c)).collect();
        let mut pcols: Vec<Option<Column>> = Vec::with_capacity(self.ports);
        for (pi, b) in bounds.iter().enumerate() {
            let fi = self.port_face[pi];
            let face = &self.faces[fi];
            let ((End::Cell(cell), End::Port(_)) | (End::Port(_), End::Cell(cell))) =
                (face.from, face.to)
            else {
                unreachable!()
            };
            let sec = self.cells[cell].section.clone();
            pcols.push(self.port_column(b, &sec));
        }
        let mut rep = Report {
            ports: vec![Totals::default(); self.ports],
            port_layers: vec![vec![Totals::default(); n]; self.ports],
            ..Report::default()
        };
        self.transport(h, bounds, boundary_tracer, &cols, &pcols, q, &mut rep);
        Ok(rep)
    }

    /// Coupled parallel-lane transverse mixing (`#279`):
    /// Fischer `E_t = alpha * h * u_*` (`ref:fischer1979`), Munk-Anderson Richardson damping
    /// `E_eff = E_t * (1 + beta * Ri)^(-n_exp)` (`ref:munk1948`) with `Ri = g' * h / u_*^2`
    /// from EOS-80 (`ref:unesco1981`) plus suspended sediment, lateral exchange flow
    /// `Q_mix = E_eff * h_layer * dx / (W_total / 2)`, and optional water-neutral
    /// gravitational lateral lock-exchange slumping (`lock_exchange_c > 0`).
    ///
    /// # Errors
    /// Returns [`BlockError`] if the two parallel blocks differ in cell or layer count,
    /// or if `dt` or `width_total` is non-positive or non-finite.
    #[allow(
        clippy::too_many_arguments,
        clippy::too_many_lines,
        clippy::cast_precision_loss
    )]
    pub fn transverse_exchange(
        &mut self,
        other: &mut Self,
        dt: f64,
        width_total: f64,
        alpha: f64,
        beta: f64,
        n_exp: f64,
        ssc_self: f64,
        ssc_other: f64,
        lock_exchange_c: f64,
    ) -> Result<TransverseReport, BlockError> {
        let nc = self.cells.len();
        let n = self.params.layers;
        if nc != other.cells.len()
            || n != other.params.layers
            || !dt.is_finite()
            || dt <= 0.0
            || width_total <= 0.0
        {
            return Err(BlockError(
                "mismatched parallel lanes or invalid exchange parameters".into(),
            ));
        }
        let cols_a: Vec<Column> = (0..nc).map(|c| self.cell_column(c)).collect();
        let cols_b: Vec<Column> = (0..nc).map(|c| other.cell_column(c)).collect();
        let mut rep = TransverseReport::default();
        let mut ri_sum = 0.0;
        let mut et_sum = 0.0;
        let mut ee_sum = 0.0;
        let mut samples = 0usize;
        let w_half = 0.5 * width_total;
        let rho_sed = 2650.0;

        for c in 0..nc {
            let dx = self.cells[c].length;
            let ha_tot = (cols_a[c].levels[0] - cols_a[c].levels[n]).max(0.0);
            let hb_tot = (cols_b[c].levels[0] - cols_b[c].levels[n]).max(0.0);
            let h_mean = f64::midpoint(ha_tot, hb_tot);
            if h_mean <= H_MIN {
                continue;
            }
            let a_tot_a: f64 = cols_a[c].area.iter().sum();
            let a_tot_b: f64 = cols_b[c].area.iter().sum();
            let p_tot_a: f64 = cols_a[c].perim.iter().sum::<f64>().max(1e-6);
            let p_tot_b: f64 = cols_b[c].perim.iter().sum::<f64>().max(1e-6);
            let rh_a = (a_tot_a / p_tot_a).max(0.05);
            let rh_b = (a_tot_b / p_tot_b).max(0.05);

            let speed_of = |blk: &Block, col: &Column| -> f64 {
                let faces = &blk.cell_faces[c];
                if faces.is_empty() || col.area.iter().sum::<f64>() <= 0.0 {
                    return 0.0;
                }
                let mut num = 0.0;
                let mut den = 0.0;
                for k in 0..n {
                    let u_k = faces.iter().map(|&fi| blk.u[fi][k].abs()).sum::<f64>()
                        / faces.len() as f64;
                    num += col.area[k] * u_k;
                    den += col.area[k];
                }
                if den > 0.0 {
                    num / den
                } else {
                    0.0
                }
            };
            let ua = speed_of(self, &cols_a[c]);
            let ub = speed_of(other, &cols_b[c]);
            let ustar_a = G.sqrt() * self.params.manning * ua / rh_a.powf(1.0 / 6.0);
            let ustar_b = G.sqrt() * other.params.manning * ub / rh_b.powf(1.0 / 6.0);
            let ustar = f64::midpoint(ustar_a * ustar_a, ustar_b * ustar_b)
                .sqrt()
                .max(1e-4);

            for k in 0..n {
                let va = self.area[c][k] * dx;
                let vb = other.area[c][k] * dx;
                if va < 1e-6 || vb < 1e-6 {
                    continue;
                }
                let ha_k = self.area[c][k] / cols_a[c].width[k].max(1e-6);
                let hb_k = other.area[c][k] / cols_b[c].width[k].max(1e-6);
                let h_int = ha_k.min(hb_k);
                if h_int < H_MIN {
                    continue;
                }
                let sa = self.salt[c][k] / va;
                let sb = other.salt[c][k] / vb;
                let da = self.tracer[c][k] / va;
                let db = other.tracer[c][k] / vb;
                let rw_a = density(sa, self.params.temperature);
                let rw_b = density(sb, other.params.temperature);
                let rho_a = rw_a + ssc_self * (1.0 - rw_a / rho_sed);
                let rho_b = rw_b + ssc_other * (1.0 - rw_b / rho_sed);
                let rho0 = f64::midpoint(rho_a, rho_b);
                let g_prime = G * (rho_a - rho_b).abs() / rho0;
                let ri = g_prime * h_mean / (ustar * ustar);
                let et = alpha * h_mean * ustar;
                let e_eff = if beta > 0.0 {
                    et * (1.0 + beta * ri).powf(-n_exp)
                } else {
                    et
                };
                let q_mix = e_eff * h_int * dx / w_half;
                let v_mix = (q_mix * dt).min(0.25 * (va * vb) / (va + vb));
                let dm_s = v_mix * (sa - sb);
                let dm_d = v_mix * (da - db);
                self.salt[c][k] -= dm_s;
                other.salt[c][k] += dm_s;
                self.tracer[c][k] -= dm_d;
                other.tracer[c][k] += dm_d;

                rep.salt_transferred_a_to_b += dm_s;
                rep.dye_transferred_a_to_b += dm_d;
                rep.total_q_mix_m3s += q_mix;
                rep.max_ri = rep.max_ri.max(ri);
                ri_sum += ri;
                et_sum += et;
                ee_sum += e_eff;
                samples += 1;
            }

            if lock_exchange_c > 0.0 && n >= 2 && a_tot_a > 1e-6 && a_tot_b > 1e-6 {
                let rho_col = |blk: &Block, ssc: f64| -> f64 {
                    let mut m = 0.0;
                    let mut v = 0.0;
                    for k in 0..n {
                        let vk = blk.area[c][k] * dx;
                        if vk > 1e-6 {
                            let s = blk.salt[c][k] / vk;
                            let rw = density(s, blk.params.temperature);
                            let r = rw + ssc * (1.0 - rw / rho_sed);
                            m += vk * r;
                            v += vk;
                        }
                    }
                    if v > 0.0 {
                        m / v
                    } else {
                        1000.0
                    }
                };
                let ra = rho_col(self, ssc_self);
                let rb = rho_col(other, ssc_other);
                let drho = ra - rb;
                if drho.abs() > 1e-5 {
                    let gp = G * drho.abs() / f64::midpoint(ra, rb);
                    let u_le = lock_exchange_c * (gp * h_mean).sqrt();
                    let k_top = 0usize;
                    let k_bot = n - 1;
                    let vat = self.area[c][k_top] * dx;
                    let vbt = other.area[c][k_top] * dx;
                    let vab = self.area[c][k_bot] * dx;
                    let vbb = other.area[c][k_bot] * dx;
                    let h_pair = f64::midpoint(
                        (self.area[c][k_top] / cols_a[c].width[k_top].max(1e-6))
                            .min(other.area[c][k_top] / cols_b[c].width[k_top].max(1e-6)),
                        (self.area[c][k_bot] / cols_a[c].width[k_bot].max(1e-6))
                            .min(other.area[c][k_bot] / cols_b[c].width[k_bot].max(1e-6)),
                    );
                    let dv_max = 0.10 * vat.min(vbt).min(vab).min(vbb);
                    let dv = (u_le * h_pair * dx * dt * (h_mean / w_half)).min(dv_max);
                    if dv > 0.0 {
                        if drho > 0.0 {
                            let sb_a = self.salt[c][k_bot] / vab;
                            let db_a = self.tracer[c][k_bot] / vab;
                            let st_b = other.salt[c][k_top] / vbt;
                            let dt_b = other.tracer[c][k_top] / vbt;
                            self.area[c][k_bot] -= dv / dx;
                            other.area[c][k_bot] += dv / dx;
                            self.salt[c][k_bot] -= dv * sb_a;
                            other.salt[c][k_bot] += dv * sb_a;
                            self.tracer[c][k_bot] -= dv * db_a;
                            other.tracer[c][k_bot] += dv * db_a;

                            other.area[c][k_top] -= dv / dx;
                            self.area[c][k_top] += dv / dx;
                            other.salt[c][k_top] -= dv * st_b;
                            self.salt[c][k_top] += dv * st_b;
                            other.tracer[c][k_top] -= dv * dt_b;
                            self.tracer[c][k_top] += dv * dt_b;

                            rep.salt_transferred_a_to_b += dv * (sb_a - st_b);
                            rep.dye_transferred_a_to_b += dv * (db_a - dt_b);
                        } else {
                            let sb_b = other.salt[c][k_bot] / vbb;
                            let db_b = other.tracer[c][k_bot] / vbb;
                            let st_a = self.salt[c][k_top] / vat;
                            let dt_a = self.tracer[c][k_top] / vat;
                            other.area[c][k_bot] -= dv / dx;
                            self.area[c][k_bot] += dv / dx;
                            other.salt[c][k_bot] -= dv * sb_b;
                            self.salt[c][k_bot] += dv * sb_b;
                            other.tracer[c][k_bot] -= dv * db_b;
                            self.tracer[c][k_bot] += dv * db_b;

                            self.area[c][k_top] -= dv / dx;
                            other.area[c][k_top] += dv / dx;
                            self.salt[c][k_top] -= dv * st_a;
                            other.salt[c][k_top] += dv * st_a;
                            self.tracer[c][k_top] -= dv * dt_a;
                            other.tracer[c][k_top] += dv * dt_a;

                            rep.salt_transferred_a_to_b += dv * (st_a - sb_b);
                            rep.dye_transferred_a_to_b += dv * (dt_a - db_b);
                        }
                        rep.water_exchanged_m3 += 2.0 * dv;
                    }
                }
            }
        }
        if samples > 0 {
            rep.mean_ri = ri_sum / samples as f64;
            rep.mean_et_m2s = et_sum / samples as f64;
            rep.mean_e_eff_m2s = ee_sum / samples as f64;
        }
        Ok(rep)
    }
}

/// A finite, dimensionally valid profile; coincident interfaces allow dry layers.
fn valid_stack(level: f64, interfaces: &[f64], salinity: &[f64], n: usize) -> bool {
    level.is_finite()
        && interfaces.len() + 1 == n
        && salinity.len() == n
        && interfaces.iter().all(|v| v.is_finite())
        && interfaces.windows(2).all(|w| w[0] >= w[1])
        && salinity.iter().all(|v| v.is_finite() && *v >= 0.0)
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

fn ensure_2d(buf: &mut Vec<Vec<f64>>, rows: usize, cols: usize, fill: f64) {
    if buf.len() != rows {
        buf.resize_with(rows, || vec![fill; cols]);
    }
    for row in buf.iter_mut() {
        row.clear();
        row.resize(cols, fill);
    }
}

/// Solve a tridiagonal system over the `wet` rows into pre-allocated scratch buffers:
/// row k is `-lower[k] x[k-1] + diag[k] x[k] - upper[k] x[k+1] = rhs[k]`.
#[allow(clippy::too_many_arguments)]
fn tridiagonal_into(
    lower: &[f64],
    diag: &[f64],
    upper: &[f64],
    rhs: &[f64],
    wet: &[bool],
    c: &mut Vec<f64>,
    d: &mut Vec<f64>,
    x: &mut Vec<f64>,
    order: &mut Vec<usize>,
) {
    let n = diag.len();
    c.clear();
    c.resize(n, 0.0);
    d.clear();
    d.resize(n, 0.0);
    x.clear();
    x.resize(n, 0.0);
    order.clear();
    let mut prev: Option<usize> = None;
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
}

/// Solve a tridiagonal system over the `wet` rows (the others are left at 0):
/// row k is `-lower[k] x[k-1] + diag[k] x[k] - upper[k] x[k+1] = rhs[k]`.
#[allow(dead_code)]
fn tridiagonal(lower: &[f64], diag: &[f64], upper: &[f64], rhs: &[f64], wet: &[bool]) -> Vec<f64> {
    let mut c = Vec::new();
    let mut d = Vec::new();
    let mut x = Vec::new();
    let mut order = Vec::new();
    tridiagonal_into(
        lower, diag, upper, rhs, wet, &mut c, &mut d, &mut x, &mut order,
    );
    x
}

#[cfg(test)]
mod tests;

#[cfg(test)]
mod transport_controls;

#[cfg(all(test, feature = "hydraulic-diagnostics"))]
mod hydraulic_validation;

#[cfg(test)]
mod transport_control_audit;

#[cfg(test)]
mod limited_transport_tests;

#[cfg(test)]
mod transport_trace;

#[cfg(test)]
mod form_drag_tests {
    use super::*;

    #[test]
    fn surveyed_aperture_conserves_salt_and_water_in_both_directions() {
        let mut discharges = Vec::new();
        for reverse in [false, true] {
            let mut magnitudes = Vec::new();
            for width in [None, Some(2000.0), Some(300.0), Some(0.0)] {
                let cells = (0..2)
                    .map(|_| Cell {
                        section: Section::rectangular(-25.0, 1000.0, 30.0),
                        length: 2000.0,
                    })
                    .collect();
                let faces = vec![Face {
                    from: End::Cell(0),
                    to: End::Cell(1),
                    dx: 2000.0,
                    azimuth: 90.0,
                    prev: None,
                    next: None,
                }];
                let mut b = Block::new(
                    Params {
                        layers: 3,
                        dispersion: 320.0,
                        ..Params::default()
                    },
                    cells,
                    faces,
                    0,
                )
                .unwrap();
                b.set_still(0.0, &[-5.0, -14.0], &[2.0, 8.0, 30.0]).unwrap();
                b.set_cell(
                    usize::from(reverse),
                    &[5000.0, 9000.0, 11000.0],
                    &[2.0, 8.0, 10.0],
                )
                .unwrap();
                let held = (b.volume(), b.salt());
                if let Some(w) = width {
                    b.set_face_opening(0, vec![-25.0, -14.0, 0.0], vec![w, w, 2000.0])
                        .unwrap();
                    assert!(b
                        .set_face_opening(0, vec![-1.0, -1.0], vec![1.0, 1.0])
                        .is_err());
                    assert!(b
                        .set_face_opening(0, vec![0.0, 1.0], vec![1.0, f64::NAN])
                        .is_err());
                    assert!(b.set_face_opening(1, vec![], vec![]).is_err());
                }
                b.try_advance(1.0, &[], &[], (0.0, 0.0), (0.0, 0.0))
                    .unwrap();
                magnitudes.push(b.flows()[0][2].abs());
                if width == Some(300.0) {
                    discharges.push(b.flows()[0][2]);
                }
                assert!((b.volume() - held.0).abs() < 1e-9 * held.0);
                assert!((b.salt() - held.1).abs() < 1e-9 * held.1);
                b.set_face_opening(0, vec![], vec![]).unwrap();
                assert!(b.openings[0].is_none());
            }
            assert_eq!(magnitudes[0], magnitudes[1]);
            assert!(magnitudes[2] > 0.0 && magnitudes[2] < magnitudes[0]);
            assert_eq!(magnitudes[3], 0.0);
        }
        assert!(discharges[0] * discharges[1] < 0.0);
        assert!((discharges[0] + discharges[1]).abs() < 1e-10);
    }

    #[test]
    fn intervening_crest_is_symmetric_and_preserves_storage() {
        for reverse in [false, true] {
            let cells = (0..2)
                .map(|_| Cell {
                    section: Section::rectangular(-25.0, 1000.0, 6.0),
                    length: 2000.0,
                })
                .collect();
            let faces = vec![Face {
                from: End::Cell(0),
                to: End::Cell(1),
                dx: 2000.0,
                azimuth: 90.0,
                prev: None,
                next: None,
            }];
            let mut blk = Block::new(
                Params {
                    layers: 3,
                    dispersion: 320.0,
                    ..Params::default()
                },
                cells,
                faces,
                0,
            )
            .unwrap();
            blk.set_still(0.0, &[-5.0, -14.0], &[2.0, 8.0, 30.0])
                .unwrap();
            blk.set_cell(
                usize::from(reverse),
                &[5000.0, 9000.0, 11000.0],
                &[2.0, 8.0, 10.0],
            )
            .unwrap();
            let held = (blk.volume(), blk.salt());
            blk.set_face_crests(&[Some(-12.0)]).unwrap();
            assert!(blk.set_face_crests(&[Some(f64::NAN)]).is_err());
            assert!(blk.set_face_crests(&[None, None]).is_err());
            assert_eq!(blk.aperture_floor(0, -25.0), -12.0);
            assert_eq!(blk.aperture_floor(0, -9.0), -9.0);
            blk.try_advance(5.0, &[], &[], (0.0, 0.0), (0.0, 0.0))
                .unwrap();
            assert_eq!(blk.flows()[0][2], 0.0);
            blk.set_face_crests(&[]).unwrap();
            blk.try_advance(5.0, &[], &[], (0.0, 0.0), (0.0, 0.0))
                .unwrap();
            assert!(blk.flows()[0][2].abs() > 0.0);
            let after = (blk.volume(), blk.salt());
            assert!((after.0 - held.0).abs() < 1e-9 * held.0);
            assert!((after.1 - held.1).abs() < 1e-9 * held.1);
        }
    }

    #[test]
    fn straight_prismatic_channel_has_zero_form_loss() {
        assert!(bend_loss_coeff(75.0, 75.0).abs() < 1e-12);
        assert!(bend_loss_coeff(0.0, 360.0).abs() < 1e-12);
        assert!(area_change_loss_coeff(1200.0, 1200.0).abs() < 1e-12);
        assert!(symmetric_area_loss_coeff(1200.0, 1200.0).abs() < 1e-12);
    }

    #[test]
    fn sharp_bend_and_squeeze_match_borda_carnot_and_idelchik_laws() {
        // 90 deg bend: sin^2(45) = 0.5 -> 2.2 * 0.5 + 1.4 * 0.25 = 1.45
        let kb = bend_loss_coeff(10.0, 280.0);
        assert!((kb - 1.45).abs() < 1e-12);
        // 2:1 expansion: (1 - 0.5)^2 = 0.25
        assert!((area_change_loss_coeff(500.0, 1000.0) - 0.25).abs() < 1e-12);
        // 2:1 contraction: 0.5 * (1 - 0.5) = 0.25
        assert!((area_change_loss_coeff(1000.0, 500.0) - 0.25).abs() < 1e-12);
        assert!((symmetric_area_loss_coeff(500.0, 1000.0) - 0.25).abs() < 1e-12);
    }

    #[test]
    fn substep_floor_prevents_micro_subcycling_and_counts_instability() {
        let cells = vec![Cell {
            section: Section::rectangular(-5.0, 100.0, 10.0),
            length: 10.0,
        }];
        let faces = vec![
            Face {
                from: End::Port(0),
                to: End::Cell(0),
                dx: 1.0,
                azimuth: 90.0,
                prev: None,
                next: Some(1),
            },
            Face {
                from: End::Cell(0),
                to: End::Port(1),
                dx: 1.0,
                azimuth: 170.0,
                prev: Some(0),
                next: None,
            },
        ];
        let mut blk = Block::new(Params::default(), cells, faces, 2).unwrap();
        blk.set_still(0.0, &[-2.5], &[1.0, 30.0]).unwrap();
        let mut unfloored = blk.clone();
        let b = vec![
            Boundary::Level {
                level: 0.2,
                interfaces: vec![-2.5],
                salinity: vec![1.0, 30.0],
            },
            Boundary::Level {
                level: -0.2,
                interfaces: vec![-2.5],
                salinity: vec![1.0, 30.0],
            },
        ];
        let rep_unfloored = unfloored
            .try_advance(1.0, &b, &b, (15.0, 0.0), (15.0, 0.0))
            .unwrap();
        blk.set_form_drag(true);
        blk.set_min_substep(0.25);
        blk.set_ri_braked_exchange(true);
        assert!(blk.form_drag());
        assert!((blk.min_substep() - 0.25).abs() < 1e-12);
        assert!(blk.ri_braked_exchange());
        let rep = blk
            .try_advance(1.0, &b, &b, (15.0, 0.0), (15.0, 0.0))
            .unwrap();
        assert!(rep.substeps < rep_unfloored.substeps);
        assert!(rep.unstable >= 3);
    }

    #[test]
    fn sill_step_aperture_opens_continuously_without_pocket_area_jump() {
        // Deep donor cell (-27.5 m, W = 1000 m) -> shallow sill cell (-14.0 m, W = 1000 m).
        // With donor Layer-2 interface just 0.02 m above the -14.0 m sill crest (-13.98 m),
        // the active overflow aperture is 0.02 * 1000 = 20 m^2 (NOT 13.52 * 1000 = 13,520 m^2).
        let cells = vec![
            Cell {
                section: Section::rectangular(-27.5, 1000.0, 6.0),
                length: 2000.0,
            },
            Cell {
                section: Section::rectangular(-14.0, 1000.0, 6.0),
                length: 2000.0,
            },
        ];
        let faces = vec![Face {
            from: End::Cell(0),
            to: End::Cell(1),
            dx: 2000.0,
            azimuth: 90.0,
            prev: None,
            next: None,
        }];
        let mut blk = Block::new(
            Params {
                layers: 3,
                ..Params::default()
            },
            cells,
            faces,
            0,
        )
        .unwrap();
        blk.set_still(0.0, &[-5.0, -13.98], &[2.0, 10.0, 30.0])
            .unwrap();
        // Make sill cell fresh in L0/L1 and dry in L2:
        blk.set_cell(1, &[5000.0, 9000.0, 0.0], &[2.0, 2.0, 2.0])
            .unwrap();
        let _ = blk
            .try_advance(5.0, &[], &[], (0.0, 0.0), (0.0, 0.0))
            .unwrap();
        let q2 = blk.flows()[0][2];
        // u2 after 5 s of baroclinic push is O(1e-3..1e-1 m/s); with 20 m^2 aperture Q2 must be < 20 m^3/s
        // (whereas the unclipped 13,520 m^2 pocket area produced > 100 m^3/s on a 2 cm film!).
        assert!(
            (0.0..20.0).contains(&q2),
            "unexpected sill-crest jump flow q2 = {q2}"
        );
    }

    #[test]
    fn top_wind_entrainment_mixes_only_surface_interface_and_conserves_salt() {
        let cells = vec![Cell {
            section: Section::rectangular(-12.0, 500.0, 4.0),
            length: 1000.0,
        }];
        let mut calm = Block::new(
            Params {
                layers: 3,
                entrainment: 0.0,
                exchange: 0.0,
                instability_exchange: 0.0,
                ..Params::default()
            },
            cells,
            Vec::new(),
            0,
        )
        .unwrap();
        calm.set_still(0.0, &[-3.0, -8.0], &[1.0, 10.0, 28.0])
            .unwrap();
        let mut windy = calm.clone();
        windy.set_top_wind_entrainment(1.25);
        assert!((windy.top_wind_entrainment() - 1.25).abs() < 1e-12);

        let salt_before: f64 = windy.salinities()[0]
            .iter()
            .zip(&windy.areas()[0])
            .map(|(s, a)| s * a * 1000.0)
            .sum();

        let _ = calm
            .try_advance(60.0, &[], &[], (12.0, 0.0), (12.0, 0.0))
            .unwrap();
        let _ = windy
            .try_advance(60.0, &[], &[], (12.0, 0.0), (12.0, 0.0))
            .unwrap();

        // Top layer entrains salty L1 water under 12 m/s wind; deep L2 stays untouched!
        assert!(windy.salinities()[0][0] > calm.salinities()[0][0] + 1e-3);
        assert!((windy.areas()[0][2] - calm.areas()[0][2]).abs() < 1e-9);
        assert!((windy.salinities()[0][2] - 28.0).abs() < 1e-9);

        let salt_after: f64 = windy.salinities()[0]
            .iter()
            .zip(&windy.areas()[0])
            .map(|(s, a)| s * a * 1000.0)
            .sum();
        assert!((salt_after - salt_before).abs() < 1e-8);
    }
}
