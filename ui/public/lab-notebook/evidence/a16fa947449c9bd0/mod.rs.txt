//! Unsteady flow in a network of channels: the one-dimensional Saint-Venant
//! equations by Preissmann's four-point implicit scheme, as set out by Cunge,
//! Holly and Verwey (1980, ref:cunge1980) and in the USGS's FOURPT
//! (DeLong, Thompson and Lee 1997, ref:delong1997fourpt).
//!
//! In each channel, for flow `Q` (m³/s, positive from its upstream node to
//! its downstream one) and water level `Z` (m), with area `A`, top width `B`
//! and conveyance `K = A R^(2/3) / n` (Manning's n, hydraulic radius R):
//!
//! ```text
//! ∂A/∂t + ∂Q/∂x = 0
//! ∂Q/∂t + ∂(Q²/A)/∂x + g A ∂Z/∂x + g A Q|Q|/K² = 0
//! ```
//!
//! Between two neighbouring points the derivatives are taken as the scheme
//! does: in time, the change at both points averaged; in space, the
//! difference of the two points, weighted `theta` at the new time and
//! `1 - theta` at the old (theta from 0.5 to 1; above 0.5 damps the shortest
//! waves). The reach's other terms (the water it holds, the area under the
//! level's slope, friction) are integrated along it by quadrature, as FOURPT
//! does: at its two ends, half each; or, where the channel gives a section
//! at the reach's middle, at its ends a quarter each and at its middle a
//! half, with the middle's level and flow the mean of the ends' (DSM2's
//! HYDRO, which always uses these three points). Each time step is solved
//! by Newton's method. Every channel's
//! linearised equations are solved first, so that the flows at its two ends
//! are linear in the water levels at its two ends; what remains is a system
//! in the network's node levels and the elements' own unknowns, solved as a
//! banded system in reverse Cuthill-McKee order.
//!
//! Nodes join channels at one water level, and the flows into a node sum to
//! nothing. A node may instead have its level set (a tide), and take a flow
//! from outside (a river, a diversion).
//!
//! Anything else that joins nodes is an [`Element`]: a block with its own
//! unknowns and equations, exchanging flow with the nodes it joins. The
//! solver knows nothing more about it. A [`Pool`] (a flooded island, a
//! forebay) is the first: a basin joined to nodes through openings. A
//! [`Gate`] (a structure of weirs and pipes, as DSM2's gates) is another,
//! and a pool's opening may be one too.

// Authors' names in the documentation (DeLong) are not code.
#![allow(clippy::doc_markdown)]

mod banded;
mod flooded;
mod gate;
mod section;

pub use banded::Singular;
pub use flooded::{Flooded, Layout};
pub use gate::{Device, Gate, Law, Shape, Structure, DEVICE_SETTINGS};
pub use section::{Basin, Props, Section, TableError};

use crate::G;
use banded::{bandwidth, rcm, Banded};
use std::fmt;

/// A channel between two nodes, with a cross-section at each of its
/// computational points, evenly spaced from the upstream end.
#[derive(Debug, Clone)]
pub struct Channel {
    pub up: usize,
    pub down: usize,
    /// m
    pub length: f64,
    /// Manning's n, s/m^(1/3)
    pub manning: f64,
    /// At least two: the first at the upstream end, the last at the downstream end.
    pub sections: Vec<Section>,
    /// None, or one section at the middle of each reach between two points
    /// (one fewer than `sections`): the reach is then integrated at its ends
    /// and its middle (DSM2's virtual cross-sections between its
    /// computational points).
    pub midpoints: Vec<Section>,
}

/// An element's equations, linearised at the iterate: each equation's
/// residual, and its derivatives with respect to the element's own unknowns
/// and to node levels.
#[derive(Debug, Clone, Default)]
pub struct Linear {
    pub residual: Vec<f64>,
    /// (equation, own unknown, derivative)
    pub d_own: Vec<(usize, usize, f64)>,
    /// (equation, node, derivative)
    pub d_node: Vec<(usize, usize, f64)>,
}

/// What an element is given each step: the step's length, the time
/// weighting, and its own parameters at the step's new time (such as a
/// gate's flow when it is replayed, or a gate's opening when it is operated).
#[derive(Clone, Copy)]
pub struct Context<'a> {
    pub dt: f64,
    pub theta: f64,
    pub params: &'a [f64],
    /// A channel end's flow (m³/s, positive downstream) and area (m²) at
    /// the iterate: (channel, end: 0 upstream, 1 downstream).
    pub ends: &'a dyn Fn(usize, usize) -> (f64, f64),
}

/// A block joined to the network's nodes (a pool, a gate, a weir, a pump):
/// its own unknowns, as many equations, and the flows it exchanges with
/// nodes. The solver adds its equations to the node system as they are.
pub trait Element: fmt::Debug {
    /// The nodes it joins.
    fn nodes(&self) -> Vec<usize>;
    /// How many unknowns (and equations) of its own.
    fn size(&self) -> usize;
    /// The flow from each node into the element, as a linear sum of its
    /// unknowns: (node, own unknown, coefficient).
    fn node_flows(&self) -> Vec<(usize, usize, f64)>;
    /// Its unknowns with still water at `level` everywhere.
    fn at_rest(&self, level: f64) -> Vec<f64>;
    /// Its equations at `own` (old values `old`), with node levels `z`.
    fn linearize(
        &self,
        own: &[f64],
        old: &[f64],
        z: &dyn Fn(usize) -> f64,
        ctx: &Context,
        out: &mut Linear,
    );
    /// Water it holds, m³.
    fn volume(&self, own: &[f64]) -> f64;
    /// Once a step, before Newton's iterations, with the node levels at the
    /// step's start and its parameters: work out what the iterations will
    /// need. `own` holds the element's unknowns, then any internal state of
    /// its own (a 2D block's grid), which the solver carries but never
    /// changes. Nothing, unless an element needs it.
    fn predict(&self, _own: &mut [f64], _z: &dyn Fn(usize) -> f64, _dt: f64, _params: &[f64]) {}
    /// Once a step, after the iterations have converged: advance internal
    /// state with the converged unknowns (`own`) and the step's old values
    /// (`old`). Nothing, unless an element needs it.
    fn advance(&self, _own: &mut [f64], _old: &[f64], _dt: f64, _theta: f64, _params: &[f64]) {}
    /// A flooded area's own, for what reads its cells (#174); none for the rest.
    fn as_flooded(&self) -> Option<&Flooded> {
        None
    }
}

/// An opening between a node and a pool: flow `C sqrt(2 g |dh|)` driven by
/// the difference of water levels, with `C` (m²: the opening's area times
/// its discharge coefficient) taken as `coef_in` for flow into the pool and
/// `coef_out` for flow out. 0 closes that direction. Or, with `prescribed`,
/// its flow into the pool is the element's parameter of that index (a gate
/// whose flow is given, such as one replayed from another model). Or, with
/// `structure`, it is a gate: its devices' laws, from the pool to the node.
#[derive(Debug, Clone, PartialEq)]
pub struct Opening {
    pub node: usize,
    pub coef_in: f64,
    pub coef_out: f64,
    pub prescribed: Option<usize>,
    /// The channels whose flow arrives at the opening's node facing it. The
    /// part of their velocity aimed into the opening adds its velocity head
    /// to the node's level in the orifice law: the energy of water that runs
    /// into an opening, rather than past it (#115).
    pub facing: Vec<Facing>,
    /// A gate's devices in place of the orifice law. Each device's flow,
    /// out of the pool, is one more of the pool's unknowns, after all the
    /// openings' flows. A pool's gate always stands (DSM2 refuses to take
    /// one out, too).
    pub structure: Option<Structure>,
}

/// A channel end at an opening's node, and how squarely flow arriving there
/// runs into the opening: the cosine of the angle between them (1 head on,
/// 0 or less side on or away).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Facing {
    pub channel: usize,
    /// 0 the channel's upstream end, 1 its downstream end.
    pub end: usize,
    pub cos: f64,
}

impl Opening {
    /// An opening passing flow by the orifice law.
    #[must_use]
    pub fn orifice(node: usize, coef_in: f64, coef_out: f64) -> Self {
        Self {
            node,
            coef_in,
            coef_out,
            prescribed: None,
            facing: Vec::new(),
            structure: None,
        }
    }

    /// An opening whose flow into the pool is the element's parameter `param`.
    #[must_use]
    pub fn prescribed(node: usize, param: usize) -> Self {
        Self {
            node,
            coef_in: 0.0,
            coef_out: 0.0,
            prescribed: Some(param),
            facing: Vec::new(),
            structure: None,
        }
    }

    /// An opening that is a gate: its devices' laws, from the pool to the node.
    #[must_use]
    pub fn gated(node: usize, structure: Structure) -> Self {
        Self {
            node,
            coef_in: 0.0,
            coef_out: 0.0,
            prescribed: None,
            facing: Vec::new(),
            structure: Some(structure),
        }
    }
}

/// A pool: a well-mixed basin joined to nodes through openings. Its
/// unknowns are its level, then each opening's flow into it, then each
/// gated opening's devices' flows out of it.
#[derive(Debug, Clone)]
pub struct Pool {
    pub basin: Basin,
    pub openings: Vec<Opening>,
    /// A flow brought straight into the basin from outside (pumped out,
    /// negative; rain, island drainage): the element's parameter of this
    /// index, m³/s.
    pub inflow: Option<usize>,
}

/// The least flow, m³/s, at which an opening's law is linearised: the law's
/// slope is 0 at no flow, which would stall Newton's method there.
const OPENING_Q_FLOOR: f64 = 1e-3;

impl Element for Pool {
    fn nodes(&self) -> Vec<usize> {
        self.openings.iter().map(|o| o.node).collect()
    }

    fn size(&self) -> usize {
        1 + self.openings.len()
            + self
                .openings
                .iter()
                .filter_map(|o| o.structure.as_ref())
                .map(|s| s.devices.len())
                .sum::<usize>()
    }

    fn node_flows(&self) -> Vec<(usize, usize, f64)> {
        self.openings
            .iter()
            .enumerate()
            .map(|(k, o)| (o.node, 1 + k, 1.0))
            .collect()
    }

    fn at_rest(&self, level: f64) -> Vec<f64> {
        let mut u = vec![0.0; self.size()];
        u[0] = level;
        u
    }

    fn linearize(
        &self,
        own: &[f64],
        old: &[f64],
        z: &dyn Fn(usize) -> f64,
        ctx: &Context,
        out: &mut Linear,
    ) {
        let (dt, theta) = (ctx.dt, ctx.theta);
        let zp = own[0];
        let n_open = self.openings.len();
        let (inflow, inflow_old): (f64, f64) =
            (own[1..=n_open].iter().sum(), old[1..=n_open].iter().sum());
        // Storage: the basin's change in volume is what the openings bring,
        // and any flow brought straight in (at the step's new time).
        let outside = self
            .inflow
            .and_then(|k| ctx.params.get(k))
            .copied()
            .unwrap_or(0.0);
        out.residual.push(
            (self.basin.volume(zp) - self.basin.volume(old[0])) / dt
                - theta * inflow
                - (1.0 - theta) * inflow_old
                - outside,
        );
        out.d_own.push((0, 0, self.basin.surface(zp) / dt));
        for k in 0..n_open {
            out.d_own.push((0, 1 + k, -theta));
        }
        // Where each gated opening's device flows begin among the unknowns,
        // and their equations' residuals, which follow all the openings'.
        let mut device_at = 1 + n_open;
        let mut device_residuals = Vec::new();
        for (k, o) in self.openings.iter().enumerate() {
            let e = 1 + k;
            let q = own[e];
            if let Some(s) = &o.structure {
                // Its flow into the pool is less what its devices pass out.
                let n = s.devices.len();
                let qd = &own[device_at..device_at + n];
                out.residual.push(q + qd.iter().sum::<f64>());
                out.d_own.push((e, e, 1.0));
                for d in 0..n {
                    out.d_own.push((e, device_at + d, 1.0));
                }
                let eqs = s.device_equations(qd, zp, z(o.node), ctx.params);
                for (d, [r, dq, dfrom, dto]) in eqs.into_iter().enumerate() {
                    let row = device_at + d;
                    device_residuals.push(r);
                    out.d_own.push((row, row, dq));
                    out.d_own.push((row, 0, dfrom));
                    out.d_node.push((row, o.node, dto));
                }
                device_at += n;
                continue;
            }
            if let Some(p) = o.prescribed {
                out.residual
                    .push(q - ctx.params.get(p).copied().unwrap_or(0.0));
                out.d_own.push((e, e, 1.0));
                continue;
            }
            // The velocity head of flow arriving into the opening, at the iterate.
            let head = o
                .facing
                .iter()
                .map(|f| {
                    let (q, area) = (ctx.ends)(f.channel, f.end);
                    if area <= 0.0 {
                        return 0.0;
                    }
                    let arriving = if f.end == 1 { q } else { -q } / area;
                    let aimed = (arriving * f.cos).max(0.0);
                    aimed * aimed / (2.0 * G)
                })
                .fold(0.0, f64::max);
            let dh = z(o.node) + head - zp;
            let into = if q == 0.0 { dh > 0.0 } else { q > 0.0 };
            let c = if into { o.coef_in } else { o.coef_out };
            if c <= 0.0 {
                out.residual.push(q);
                out.d_own.push((e, e, 1.0));
                continue;
            }
            // q |q| / C² = 2 g dh
            let c2 = c * c * 2.0 * G;
            out.residual.push(q * q.abs() / c2 - dh);
            out.d_own
                .push((e, e, 2.0 * q.abs().max(OPENING_Q_FLOOR) / c2));
            out.d_own.push((e, 0, 1.0));
            out.d_node.push((e, o.node, -1.0));
        }
        out.residual.extend(device_residuals);
    }

    fn volume(&self, own: &[f64]) -> f64 {
        self.basin.volume(own[0])
    }
}

/// A link carrying a given flow from one node to another: a gate whose flow
/// is known (replayed from another model, or set by an operator), a pump,
/// a transfer. Its one unknown is the flow; its parameter `param` gives it.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Link {
    pub from: usize,
    pub to: usize,
    pub param: usize,
}

impl Element for Link {
    fn nodes(&self) -> Vec<usize> {
        vec![self.from, self.to]
    }

    fn size(&self) -> usize {
        1
    }

    fn node_flows(&self) -> Vec<(usize, usize, f64)> {
        vec![(self.from, 0, 1.0), (self.to, 0, -1.0)]
    }

    fn at_rest(&self, _level: f64) -> Vec<f64> {
        vec![0.0]
    }

    fn linearize(
        &self,
        own: &[f64],
        _old: &[f64],
        _z: &dyn Fn(usize) -> f64,
        ctx: &Context,
        out: &mut Linear,
    ) {
        out.residual
            .push(own[0] - ctx.params.get(self.param).copied().unwrap_or(0.0));
        out.d_own.push((0, 0, 1.0));
    }

    fn volume(&self, _own: &[f64]) -> f64 {
        0.0
    }
}

/// A network that cannot be solved as given.
#[derive(Debug, Clone, PartialEq)]
pub struct NetworkError(pub String);

impl fmt::Display for NetworkError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for NetworkError {}

/// A time step that could not be taken.
#[derive(Debug, Clone, PartialEq)]
pub enum StepError {
    /// A channel point ran dry (no area).
    Dry { channel: usize, point: usize },
    /// Newton's method did not settle within the allowed iterations; `at`
    /// is where the last change was largest.
    NoConvergence {
        iterations: usize,
        change: f64,
        at: Place,
    },
    /// A linear system had no unique solution (in a channel, or the network's).
    Singular,
}

impl fmt::Display for StepError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Dry { channel, point } => write!(f, "channel {channel} ran dry at point {point}"),
            Self::NoConvergence {
                iterations,
                change,
                at,
            } => {
                write!(
                    f,
                    "no convergence in {iterations} iterations (last change {change:.3e}, largest at {at})"
                )
            }
            Self::Singular => f.write_str("a singular system"),
        }
    }
}

impl std::error::Error for StepError {}

/// A place in the network, for saying where a step went wrong.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum Place {
    #[default]
    Nowhere,
    Node(usize),
    Element(usize, usize),
    Channel(usize, usize),
}

impl fmt::Display for Place {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Nowhere => f.write_str("no one place"),
            Self::Node(n) => write!(f, "node {n}"),
            Self::Element(e, k) => write!(f, "element {e} unknown {k}"),
            Self::Channel(c, j) => write!(f, "channel {c} point {j}"),
        }
    }
}

/// How a step is solved.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Settings {
    /// Time weighting, 0.5 to 1.
    pub theta: f64,
    /// Newton has converged when no level changes by more than this, m, and
    /// no flow by more than this times the largest flow (at least 1 m³/s).
    pub tolerance: f64,
    pub max_iterations: usize,
}

impl Default for Settings {
    fn default() -> Self {
        Self {
            theta: 0.6,
            tolerance: 1e-6,
            max_iterations: 30,
        }
    }
}

/// What drives a step, at its new time: each node's set level, if any, and
/// the flow brought to it from outside, m³/s (negative takes water out).
#[derive(Debug, Clone, PartialEq)]
pub struct Forcing {
    pub stage: Vec<Option<f64>>,
    pub inflow: Vec<f64>,
    /// Each element's parameters (`Context::params`); an element without
    /// an entry has none.
    pub params: Vec<Vec<f64>>,
}

impl Forcing {
    /// The forcing a fraction `f` of the way from `a` to `b`: levels, flows
    /// and parameters drawn linearly (a level set in only one is taken as set).
    #[must_use]
    pub fn between(a: &Self, b: &Self, f: f64) -> Self {
        let mix = |x: f64, y: f64| x + f * (y - x);
        Self {
            stage: a
                .stage
                .iter()
                .zip(&b.stage)
                .map(|(x, y)| match (x, y) {
                    (Some(x), Some(y)) => Some(mix(*x, *y)),
                    (None, y) => *y,
                    (x, None) => *x,
                })
                .collect(),
            inflow: a
                .inflow
                .iter()
                .zip(&b.inflow)
                .map(|(x, y)| mix(*x, *y))
                .collect(),
            params: a
                .params
                .iter()
                .zip(&b.params)
                .map(|(pa, pb)| pa.iter().zip(pb).map(|(x, y)| mix(*x, *y)).collect())
                .collect(),
        }
    }

    /// No set levels and no flows from outside, for `nodes` nodes.
    #[must_use]
    pub fn none(nodes: usize) -> Self {
        Self {
            stage: vec![None; nodes],
            inflow: vec![0.0; nodes],
            params: Vec::new(),
        }
    }
}

/// The water at one moment: each channel point's level and flow, each
/// node's level, and each element's own unknowns.
#[derive(Debug, Clone, PartialEq)]
pub struct State {
    pub z: Vec<Vec<f64>>,
    pub q: Vec<Vec<f64>>,
    pub node_z: Vec<f64>,
    pub elements: Vec<Vec<f64>>,
}

/// A channel network with its elements, ready to step.
#[derive(Debug)]
pub struct Network {
    channels: Vec<Channel>,
    nodes: usize,
    has_floods: bool,
    elements: Vec<Box<dyn Element>>,
    /// Global unknown index of each element's first unknown.
    offset: Vec<usize>,
    /// Global unknown -> place in the banded system.
    pos: Vec<usize>,
    band: usize,
    size: usize,
    /// Each node's channel ends, in channel order: (channel, sign, index into
    /// the channel's sweep), +1 at a channel's downstream end, -1 upstream
    /// (a channel with both ends at one node counts its downstream end).
    ends_at: Vec<Vec<(usize, f64, usize)>>,
}

/// Point properties used by the scheme: area, width, conveyance and its slope.
#[derive(Debug, Clone, Copy)]
struct Hyd {
    area: f64,
    width: f64,
    k: f64,
    dk: f64,
}

fn hyd(s: &Section, z: f64, n: f64) -> Hyd {
    let p = s.props(z);
    if p.area <= 0.0 || p.perim <= 0.0 {
        return Hyd {
            area: p.area,
            width: p.width,
            k: 0.0,
            dk: 0.0,
        };
    }
    let k = p.area.powf(5.0 / 3.0) * p.perim.powf(-2.0 / 3.0) / n;
    let dk = k * (5.0 * p.width / (3.0 * p.area) - 2.0 * p.dperim / (3.0 * p.perim));
    Hyd {
        area: p.area,
        width: p.width,
        k,
        dk,
    }
}

/// The weight of each end of a reach with a middle section, in its
/// quadrature: FOURPT's three points, as DSM2's HYDRO sets them
/// (hydrolib/check_fixed_hydro.f90, ref:dsm2). Without a middle section,
/// a half at each end.
const END_WEIGHT: f64 = 0.25;
/// The weight of a reach's middle, in the same quadrature (ref:dsm2).
const MID_WEIGHT: f64 = 0.5;

/// A reach's middle, where its channel gives a section there: the section's
/// properties at the reach's mean level.
fn middle(c: &Channel, j: usize, za: f64, zb: f64) -> Option<Hyd> {
    c.midpoints
        .get(j)
        .map(|s| hyd(s, f64::midpoint(za, zb), c.manning))
}

/// A reach's area by its quadrature, from its ends' areas and its middle's,
/// if it has one, m²: the water it holds per unit length.
fn storage(a: f64, b: f64, m: Option<f64>) -> f64 {
    match m {
        None => f64::midpoint(a, b),
        Some(m) => END_WEIGHT * (a + b) + MID_WEIGHT * m,
    }
}

/// A segment's momentum terms other than the time derivative (the part
/// weighted by theta): advection, the level gradient and friction.
#[allow(clippy::too_many_arguments)]
fn momentum(a: Hyd, b: Hyd, m: Option<Hyd>, qa: f64, qb: f64, za: f64, zb: f64, dx: f64) -> f64 {
    let fa = a.area * qa * qa.abs() / (a.k * a.k);
    let fb = b.area * qb * qb.abs() / (b.k * b.k);
    let advection = (qb * qb / b.area - qa * qa / a.area) / dx;
    match m {
        None => {
            advection + G * f64::midpoint(a.area, b.area) * (zb - za) / dx + 0.5 * G * (fa + fb)
        }
        Some(m) => {
            let qm = f64::midpoint(qa, qb);
            let fm = m.area * qm * qm.abs() / (m.k * m.k);
            advection
                + G * storage(a.area, b.area, Some(m.area)) * (zb - za) / dx
                + G * (END_WEIGHT * (fa + fb) + MID_WEIGHT * fm)
        }
    }
}

impl Network {
    // A donor limit is a constraint on the river, too. Keep a constrained
    // basin's actual water path while solving the other flows and levels
    // again. Each basin can impose this constraint at most once per step.
    fn finish_step(
        &self,
        state: &mut State,
        old: &State,
        dt: f64,
        forcing: &Forcing,
        theta: f64,
        fixed: &mut Vec<usize>,
    ) -> bool {
        if self.has_floods {
            let before = fixed.len();
            for (e, el) in self.elements.iter().enumerate() {
                let Some(area) = el.as_flooded() else {
                    continue;
                };
                if fixed.contains(&e) {
                    continue;
                }
                let params = forcing.params.get(e).map_or(&[][..], Vec::as_slice);
                if area.constrain(&mut state.elements[e], &old.elements[e], dt, theta, params) {
                    fixed.push(e);
                }
            }
            if fixed.len() != before {
                return false;
            }
        }
        // Flooded areas have already routed their water. Advance other
        // elements only after no further river correction is needed.
        for (e, el) in self.elements.iter().enumerate() {
            if self.has_floods && el.as_flooded().is_some() {
                continue;
            }
            let params = forcing.params.get(e).map_or(&[][..], Vec::as_slice);
            el.advance(&mut state.elements[e], &old.elements[e], dt, theta, params);
        }
        true
    }

    /// A network of `nodes` nodes, the channels between them and the elements joined to them.
    ///
    /// # Errors
    /// A channel or element naming a node that is not there, a channel from
    /// a node to itself, a channel without two sections, a positive length
    /// and a positive Manning's n.
    pub fn new(
        nodes: usize,
        channels: Vec<Channel>,
        elements: Vec<Box<dyn Element>>,
    ) -> Result<Self, NetworkError> {
        for (i, c) in channels.iter().enumerate() {
            if c.up >= nodes || c.down >= nodes || c.up == c.down {
                return Err(NetworkError(format!(
                    "channel {i}: its nodes must be two different nodes of the network"
                )));
            }
            if c.sections.len() < 2
                || !c.length.is_finite()
                || c.length <= 0.0
                || !c.manning.is_finite()
                || c.manning <= 0.0
            {
                return Err(NetworkError(format!(
                    "channel {i}: needs two sections, a length and a Manning's n"
                )));
            }
            if !c.midpoints.is_empty() && c.midpoints.len() + 1 != c.sections.len() {
                return Err(NetworkError(format!(
                    "channel {i}: a middle section for every reach, or none"
                )));
            }
        }
        let mut offset = Vec::with_capacity(elements.len());
        let mut size = nodes;
        for (i, e) in elements.iter().enumerate() {
            if e.nodes().iter().any(|&n| n >= nodes)
                || e.node_flows()
                    .iter()
                    .any(|&(n, k, _)| n >= nodes || k >= e.size())
            {
                return Err(NetworkError(format!(
                    "element {i}: names a node or unknown that is not there"
                )));
            }
            offset.push(size);
            size += e.size();
        }
        // The node system's structure: nodes joined by channels; an element's
        // unknowns joined to each other and to its nodes.
        let mut adj = vec![Vec::new(); size];
        for c in &channels {
            adj[c.up].push(c.down);
            adj[c.down].push(c.up);
        }
        for (e, off) in elements.iter().zip(&offset) {
            let own: Vec<usize> = (0..e.size()).map(|k| off + k).collect();
            for &u in &own {
                for &v in own.iter().chain(&e.nodes()) {
                    if u != v {
                        adj[u].push(v);
                        adj[v].push(u);
                    }
                }
            }
        }
        for a in &mut adj {
            a.sort_unstable();
            a.dedup();
        }
        let order = rcm(&adj);
        let mut pos = vec![0; size];
        for (new, &old) in order.iter().enumerate() {
            pos[old] = new;
        }
        let band = bandwidth(&adj, &pos);
        let mut ends_at = vec![Vec::new(); nodes];
        for (ci, c) in channels.iter().enumerate() {
            let m = c.sections.len();
            ends_at[c.down].push((ci, 1.0, 2 * (m - 1)));
            if c.up != c.down {
                ends_at[c.up].push((ci, -1.0, 0));
            }
        }
        for list in &mut ends_at {
            list.sort_by_key(|e| e.0); // channel order, as the sums were made before
        }
        Ok(Self {
            channels,
            nodes,
            has_floods: elements.iter().any(|el| el.as_flooded().is_some()),
            elements,
            offset,
            pos,
            band,
            size,
            ends_at,
        })
    }

    #[must_use]
    pub fn nodes(&self) -> usize {
        self.nodes
    }

    #[must_use]
    pub fn channels(&self) -> &[Channel] {
        &self.channels
    }

    /// Element `e`'s unknowns and internal state with still water at `level`.
    #[must_use]
    pub fn element_at_rest(&self, e: usize, level: f64) -> Vec<f64> {
        self.elements[e].at_rest(level)
    }

    /// Each flooded area's element index and the area, in element order (#174).
    #[must_use]
    pub fn flooded_areas(&self) -> Vec<(usize, &Flooded)> {
        self.elements
            .iter()
            .enumerate()
            .filter_map(|(e, el)| el.as_flooded().map(|f| (e, f)))
            .collect()
    }

    /// Each element's unknowns, followed by the water it holds (m³), flattened.
    #[must_use]
    pub fn element_summary(&self, s: &State) -> Vec<f64> {
        self.elements
            .iter()
            .zip(&s.elements)
            .flat_map(|(el, own)| {
                own[..el.size()]
                    .iter()
                    .copied()
                    .chain(std::iter::once(el.volume(own)))
            })
            .collect()
    }

    /// Still water at `level` everywhere, at rest.
    #[must_use]
    pub fn at_rest(&self, level: f64) -> State {
        State {
            z: self
                .channels
                .iter()
                .map(|c| vec![level; c.sections.len()])
                .collect(),
            q: self
                .channels
                .iter()
                .map(|c| vec![0.0; c.sections.len()])
                .collect(),
            node_z: vec![level; self.nodes],
            elements: self.elements.iter().map(|e| e.at_rest(level)).collect(),
        }
    }

    /// The water each channel holds, as the scheme counts it: each segment's
    /// length times its area by the reach's quadrature (the mean of its two
    /// ends' areas, or with a middle section a quarter of each end's and
    /// half the middle's), m³. Its change over a step is exactly the
    /// time-weighted flow in at one end less out at the other.
    #[must_use]
    pub fn channel_volumes(&self, s: &State) -> Vec<f64> {
        self.channels
            .iter()
            .zip(&s.z)
            .map(|(c, z)| {
                let dx = c.length / (c.sections.len() - 1) as f64;
                (0..z.len() - 1)
                    .map(|j| {
                        let m = c.midpoints.get(j);
                        dx * storage(
                            c.sections[j].props(z[j]).area,
                            c.sections[j + 1].props(z[j + 1]).area,
                            m.map(|s| s.props(f64::midpoint(z[j], z[j + 1])).area),
                        )
                    })
                    .sum::<f64>()
            })
            .collect()
    }

    /// Water held in the channels (`channel_volumes`) and the elements, m³.
    #[must_use]
    pub fn volume(&self, s: &State) -> f64 {
        let channels: f64 = self.channel_volumes(s).iter().sum();
        channels
            + self
                .elements
                .iter()
                .zip(&s.elements)
                .map(|(e, u)| e.volume(u))
                .sum::<f64>()
    }

    /// Advance `state` by `dt` seconds under `forcing` (its values at the new
    /// time). Returns the Newton iterations taken.
    ///
    /// # Errors
    /// A channel running dry, a singular system, or no convergence.
    #[allow(clippy::too_many_lines)]
    pub fn step(
        &self,
        state: &mut State,
        dt: f64,
        forcing: &Forcing,
        set: &Settings,
    ) -> Result<usize, StepError> {
        let theta = set.theta;
        let old = state.clone();
        // The old time's momentum terms and stored water, per channel
        // segment: the same through every Newton iteration of the step.
        let mut m_old: Vec<Vec<f64>> = Vec::with_capacity(self.channels.len());
        let mut s_old: Vec<Vec<f64>> = Vec::with_capacity(self.channels.len());
        for (ci, c) in self.channels.iter().enumerate() {
            let dx = c.length / (c.sections.len() - 1) as f64;
            let (z, q) = (&old.z[ci], &old.q[ci]);
            let h: Vec<Hyd> = (0..c.sections.len())
                .map(|j| hyd(&c.sections[j], z[j], c.manning))
                .collect();
            if let Some(j) = h.iter().position(|p| p.area <= 0.0) {
                return Err(StepError::Dry {
                    channel: ci,
                    point: j,
                });
            }
            let mid: Vec<Option<Hyd>> = (0..h.len() - 1)
                .map(|j| middle(c, j, z[j], z[j + 1]))
                .collect();
            s_old.push(
                (0..h.len() - 1)
                    .map(|j| storage(h[j].area, h[j + 1].area, mid[j].map(|m| m.area)))
                    .collect(),
            );
            m_old.push(
                (0..h.len() - 1)
                    .map(|j| momentum(h[j], h[j + 1], mid[j], q[j], q[j + 1], z[j], z[j + 1], dx))
                    .collect(),
            );
        }
        for (e, el) in self.elements.iter().enumerate() {
            let params = forcing.params.get(e).map_or(&[][..], Vec::as_slice);
            let nz = &old.node_z;
            el.predict(&mut state.elements[e], &|n| nz[n], dt, params);
        }
        let mut change = f64::INFINITY;
        let mut fixed = Vec::new();
        let mut worst = Place::Nowhere;
        for iteration in 1..=set.max_iterations {
            // 1. Each channel: every point's change as x0 + xu dZ_up + xd dZ_down.
            let mut sweeps: Vec<[Vec<f64>; 3]> = Vec::with_capacity(self.channels.len());
            for (ci, c) in self.channels.iter().enumerate() {
                sweeps.push(Self::channel_sweep(
                    ci, c, state, &old, &m_old[ci], &s_old[ci], dt, theta,
                )?);
            }
            // 2. The node system: node levels, then the elements' unknowns.
            let mut mat = Banded::new(self.size, self.band, self.band);
            let mut rhs = vec![0.0; self.size];
            let at = |g: usize| self.pos[g];
            // The elements' flows at each node, gathered once (element order).
            let mut flows_at: Vec<Vec<(usize, usize, f64)>> = vec![Vec::new(); self.nodes];
            for (e, el) in self.elements.iter().enumerate() {
                for (node, k, coef) in el.node_flows() {
                    flows_at[node].push((e, k, coef));
                }
            }
            for n in 0..self.nodes {
                if let Some(level) = forcing.stage[n] {
                    mat.add(at(n), at(n), 1.0);
                    rhs[at(n)] = level - state.node_z[n];
                    continue;
                }
                let mut residual = forcing.inflow[n];
                let mut constant = 0.0;
                for &(ci, sign, i) in &self.ends_at[n] {
                    let c = &self.channels[ci];
                    let [x0, xu, xd] = &sweeps[ci];
                    residual += sign * state.q[ci][i / 2];
                    constant += sign * x0[i];
                    mat.add(at(n), at(c.up), sign * xu[i]);
                    mat.add(at(n), at(c.down), sign * xd[i]);
                }
                for &(e, k, coef) in &flows_at[n] {
                    residual -= coef * state.elements[e][k];
                    mat.add(at(n), at(self.offset[e] + k), -coef);
                }
                rhs[at(n)] = -residual - constant;
            }
            let mut lin = Linear::default();
            for (e, el) in self.elements.iter().enumerate() {
                lin.residual.clear();
                lin.d_own.clear();
                lin.d_node.clear();
                let nz = &state.node_z;
                let ends = |c: usize, end: usize| {
                    let ch = &self.channels[c];
                    let j = if end == 0 { 0 } else { ch.sections.len() - 1 };
                    (state.q[c][j], ch.sections[j].props(state.z[c][j]).area)
                };
                let ctx = Context {
                    dt,
                    theta,
                    params: forcing.params.get(e).map_or(&[][..], Vec::as_slice),
                    ends: &ends,
                };
                el.linearize(
                    &state.elements[e],
                    &old.elements[e],
                    &|n| nz[n],
                    &ctx,
                    &mut lin,
                );
                let off = self.offset[e];
                for (k, r) in lin.residual.iter().enumerate() {
                    rhs[at(off + k)] = -r;
                }
                for &(eq, k, v) in &lin.d_own {
                    mat.add(at(off + eq), at(off + k), v);
                }
                for &(eq, n, v) in &lin.d_node {
                    mat.add(at(off + eq), at(n), v);
                }
            }
            let mut sol = vec![rhs];
            mat.solve(&mut sol).map_err(|_| StepError::Singular)?;
            let d = |g: usize| sol[0][at(g)];
            // 3. Update, and measure the change.
            let mut dz_max: f64 = 0.0;
            let mut dq_max: f64 = 0.0;
            let mut q_max: f64 = 1.0;
            let (mut big_z, mut big_q) = ((0.0, Place::Nowhere), (0.0, Place::Nowhere));
            for (n, z) in state.node_z.iter_mut().enumerate() {
                *z += d(n);
                dz_max = dz_max.max(d(n).abs());
                if d(n).abs() > big_z.0 {
                    big_z = (d(n).abs(), Place::Node(n));
                }
            }
            for (e, el) in self.elements.iter().enumerate() {
                for (k, u) in state.elements[e].iter_mut().enumerate().take(el.size()) {
                    let v = d(self.offset[e] + k);
                    *u += v;
                    dq_max = dq_max.max(v.abs());
                    if v.abs() > big_q.0 {
                        big_q = (v.abs(), Place::Element(e, k));
                    }
                }
            }
            for (ci, c) in self.channels.iter().enumerate() {
                let (du, dd) = (d(c.up), d(c.down));
                let [x0, xu, xd] = &sweeps[ci];
                for j in 0..c.sections.len() {
                    let dq = x0[2 * j] + xu[2 * j] * du + xd[2 * j] * dd;
                    let dz = x0[2 * j + 1] + xu[2 * j + 1] * du + xd[2 * j + 1] * dd;
                    state.q[ci][j] += dq;
                    state.z[ci][j] += dz;
                    dq_max = dq_max.max(dq.abs());
                    dz_max = dz_max.max(dz.abs());
                    q_max = q_max.max(state.q[ci][j].abs());
                    if dz.abs() > big_z.0 {
                        big_z = (dz.abs(), Place::Channel(ci, j));
                    }
                    if dq.abs() > big_q.0 {
                        big_q = (dq.abs(), Place::Channel(ci, j));
                    }
                }
                // The ends stand at their nodes' levels exactly.
                let m = c.sections.len();
                state.z[ci][0] = state.node_z[c.up];
                state.z[ci][m - 1] = state.node_z[c.down];
            }
            change = dz_max.max(dq_max / q_max);
            worst = if dz_max >= dq_max / q_max {
                big_z.1
            } else {
                big_q.1
            };
            if dz_max < set.tolerance
                && dq_max < set.tolerance * q_max
                && self.finish_step(state, &old, dt, forcing, theta, &mut fixed)
            {
                return Ok(iteration);
            }
        }
        Err(StepError::NoConvergence {
            iterations: set.max_iterations,
            change,
            at: worst,
        })
    }

    /// Advance `state` by `dt`, as `step`, but when a step fails (no
    /// convergence, a dry point or a singular system) take it again as two
    /// half steps, the forcing drawn linearly between `before` (its values at
    /// the old time) and `after`, halving again up to `halvings` times. A
    /// standard remedy for a step too long for a sharp change, such as a gate
    /// shutting (#120). Returns the steps taken.
    ///
    /// # Errors
    /// The step's error, if it fails even cut into 2^`halvings` parts.
    pub fn step_adaptive(
        &self,
        state: &mut State,
        dt: f64,
        before: &Forcing,
        after: &Forcing,
        set: &Settings,
        halvings: u32,
    ) -> Result<usize, StepError> {
        let saved = state.clone();
        match self.step(state, dt, after, set) {
            Ok(_) => Ok(1),
            Err(e) if halvings == 0 => Err(e),
            Err(_) => {
                *state = saved;
                let mid = Forcing::between(before, after, 0.5);
                let a = self.step_adaptive(state, dt / 2.0, before, &mid, set, halvings - 1)?;
                let b = self.step_adaptive(state, dt / 2.0, &mid, after, set, halvings - 1)?;
                Ok(a + b)
            }
        }
    }

    /// One channel's linearised equations, solved for its points' changes
    /// as linear functions of its two end levels' changes: `[x0, xu, xd]`,
    /// each laid out `(dQ_0, dZ_0, dQ_1, dZ_1, ...)`.
    #[allow(clippy::too_many_arguments)]
    fn channel_sweep(
        ci: usize,
        c: &Channel,
        s: &State,
        old: &State,
        m_old: &[f64],
        storage_old: &[f64],
        dt: f64,
        theta: f64,
    ) -> Result<[Vec<f64>; 3], StepError> {
        let m = c.sections.len();
        let dx = c.length / (m - 1) as f64;
        let (z, q, qo) = (&s.z[ci], &s.q[ci], &old.q[ci]);
        let h: Vec<Hyd> = (0..m)
            .map(|j| hyd(&c.sections[j], z[j], c.manning))
            .collect();
        if let Some(j) = h.iter().position(|p| p.area <= 0.0 || p.k <= 0.0) {
            return Err(StepError::Dry {
                channel: ci,
                point: j,
            });
        }
        let n = 2 * m;
        let mut mat = Banded::new(n, 2, 2);
        let (mut r0, mut ru, mut rd) = (vec![0.0; n], vec![0.0; n], vec![0.0; n]);
        // The end levels' changes are the parameters.
        mat.add(0, 1, 1.0);
        ru[0] = 1.0;
        mat.add(n - 1, n - 1, 1.0);
        rd[n - 1] = 1.0;
        let df_dz = |p: Hyd, qq: f64| {
            qq * qq.abs() * (p.width / (p.k * p.k) - 2.0 * p.area * p.dk / (p.k * p.k * p.k))
        };
        let df_dq = |p: Hyd, qq: f64| 2.0 * p.area * qq.abs() / (p.k * p.k);
        for j in 0..m - 1 {
            let (a, b) = (h[j], h[j + 1]);
            let (qa, qb, za, zb) = (q[j], q[j + 1], z[j], z[j + 1]);
            let mid = middle(c, j, za, zb);
            if let Some(p) = mid {
                if p.area <= 0.0 || p.k <= 0.0 {
                    return Err(StepError::Dry {
                        channel: ci,
                        point: j,
                    });
                }
            }
            // Each end's weight in the reach's quadrature, and the middle's
            // (its level and flow each half the one end's, half the other's).
            let (w_end, w_mid) = if mid.is_some() {
                (END_WEIGHT, MID_WEIGHT)
            } else {
                (0.5, 0.0)
            };
            let (row1, row2) = (2 * j + 1, 2 * j + 2);
            let (cqa, cza, cqb, czb) = (2 * j, 2 * j + 1, 2 * j + 2, 2 * j + 3);
            // Continuity.
            let s_new = storage(a.area, b.area, mid.map(|p| p.area));
            let mid_width = mid.map_or(0.0, |p| p.width);
            let (ds_dza, ds_dzb) = (
                w_end * a.width + w_mid * 0.5 * mid_width,
                w_end * b.width + w_mid * 0.5 * mid_width,
            );
            let f1 = (s_new - storage_old[j]) / dt
                + (theta * (qb - qa) + (1.0 - theta) * (qo[j + 1] - qo[j])) / dx;
            mat.add(row1, cqa, -theta / dx);
            mat.add(row1, cza, ds_dza / dt);
            mat.add(row1, cqb, theta / dx);
            mat.add(row1, czb, ds_dzb / dt);
            r0[row1] = -f1;
            // Momentum.
            let f2 = (qa + qb - qo[j] - qo[j + 1]) / (2.0 * dt)
                + theta * momentum(a, b, mid, qa, qb, za, zb, dx)
                + (1.0 - theta) * m_old[j];
            // The middle's friction, and how it moves with either end's flow and level.
            let (mid_dq, mid_dz) = mid.map_or((0.0, 0.0), |p| {
                let qm = f64::midpoint(qa, qb);
                (0.5 * df_dq(p, qm), 0.5 * df_dz(p, qm))
            });
            let dm_dqa = -2.0 * qa / (a.area * dx) + G * (w_end * df_dq(a, qa) + w_mid * mid_dq);
            let dm_dqb = 2.0 * qb / (b.area * dx) + G * (w_end * df_dq(b, qb) + w_mid * mid_dq);
            let dm_dza = qa * qa * a.width / (a.area * a.area * dx) + G * ds_dza * (zb - za) / dx
                - G * s_new / dx
                + G * (w_end * df_dz(a, qa) + w_mid * mid_dz);
            let dm_dzb = -qb * qb * b.width / (b.area * b.area * dx)
                + G * ds_dzb * (zb - za) / dx
                + G * s_new / dx
                + G * (w_end * df_dz(b, qb) + w_mid * mid_dz);
            mat.add(row2, cqa, 1.0 / (2.0 * dt) + theta * dm_dqa);
            mat.add(row2, cza, theta * dm_dza);
            mat.add(row2, cqb, 1.0 / (2.0 * dt) + theta * dm_dqb);
            mat.add(row2, czb, theta * dm_dzb);
            r0[row2] = -f2;
        }
        let mut rhs = vec![r0, ru, rd];
        mat.solve(&mut rhs).map_err(|_| StepError::Singular)?;
        let [x0, xu, xd]: [Vec<f64>; 3] = rhs.try_into().expect("three right-hand sides");
        Ok([x0, xu, xd])
    }
}

/// Reusable zero-allocation scratch workspace for [`Network::step_fast`] and
/// [`Network::step_adaptive_fast`].
#[derive(Debug, Clone)]
pub struct Workspace {
    pub old: State,
    m_old: Vec<Vec<f64>>,
    s_old: Vec<Vec<f64>>,
    /// Per channel: interleaved `[x0_0, xu_0, xd_0, x0_1, xu_1, xd_1, ...]` of length `6 * m`.
    sweeps: Vec<Vec<f64>>,
    chan_h: Vec<Vec<Hyd>>,
    chan_mat: Vec<Banded>,
    node_mat: Banded,
    node_rhs: Vec<f64>,
    flows_at: Vec<Vec<(usize, usize, f64)>>,
    lin: Linear,
}

impl State {
    /// Copy all values from `src` into `self` without heap allocation when shapes match.
    pub fn copy_from(&mut self, src: &State) {
        if self.z.len() != src.z.len() {
            *self = src.clone();
            return;
        }
        for (dst, s) in self.z.iter_mut().zip(&src.z) {
            if dst.len() == s.len() {
                dst.copy_from_slice(s);
            } else {
                dst.clone_from(s);
            }
        }
        for (dst, s) in self.q.iter_mut().zip(&src.q) {
            if dst.len() == s.len() {
                dst.copy_from_slice(s);
            } else {
                dst.clone_from(s);
            }
        }
        if self.node_z.len() == src.node_z.len() {
            self.node_z.copy_from_slice(&src.node_z);
        } else {
            self.node_z.clone_from(&src.node_z);
        }
        if self.elements.len() == src.elements.len() {
            for (dst, s) in self.elements.iter_mut().zip(&src.elements) {
                if dst.len() == s.len() {
                    dst.copy_from_slice(s);
                } else {
                    dst.clone_from(s);
                }
            }
        } else {
            self.elements.clone_from(&src.elements);
        }
    }
}

impl Network {
    /// Allocate a reusable [`Workspace`] sized for this network and `template` state.
    #[must_use]
    pub fn workspace(&self, template: &State) -> Workspace {
        let zero_hyd = Hyd {
            area: 0.0,
            width: 0.0,
            k: 0.0,
            dk: 0.0,
        };
        let mut m_old = Vec::with_capacity(self.channels.len());
        let mut s_old = Vec::with_capacity(self.channels.len());
        let mut sweeps = Vec::with_capacity(self.channels.len());
        let mut chan_h = Vec::with_capacity(self.channels.len());
        let mut chan_mat = Vec::with_capacity(self.channels.len());
        for c in &self.channels {
            let m = c.sections.len();
            m_old.push(vec![0.0; m - 1]);
            s_old.push(vec![0.0; m - 1]);
            sweeps.push(vec![0.0; 6 * m]);
            chan_h.push(vec![zero_hyd; m]);
            chan_mat.push(Banded::new(2 * m, 2, 2));
        }
        let mut flows_at = vec![Vec::new(); self.nodes];
        for (e, el) in self.elements.iter().enumerate() {
            for (node, k, coef) in el.node_flows() {
                flows_at[node].push((e, k, coef));
            }
        }
        Workspace {
            old: template.clone(),
            m_old,
            s_old,
            sweeps,
            chan_h,
            chan_mat,
            node_mat: Banded::new(self.size, self.band, self.band),
            node_rhs: vec![0.0; self.size],
            flows_at,
            lin: Linear::default(),
        }
    }

    #[allow(clippy::too_many_arguments)]
    fn precompute_channel_old(
        ci: usize,
        c: &Channel,
        z: &[f64],
        q: &[f64],
        h: &mut [Hyd],
        s_out: &mut [f64],
        m_out: &mut [f64],
    ) -> Result<(), StepError> {
        let m = c.sections.len();
        let dx = c.length / (m - 1) as f64;
        for j in 0..m {
            h[j] = hyd(&c.sections[j], z[j], c.manning);
            if h[j].area <= 0.0 {
                return Err(StepError::Dry {
                    channel: ci,
                    point: j,
                });
            }
        }
        for j in 0..m - 1 {
            let mid = middle(c, j, z[j], z[j + 1]);
            s_out[j] = storage(h[j].area, h[j + 1].area, mid.map(|p| p.area));
            m_out[j] = momentum(h[j], h[j + 1], mid, q[j], q[j + 1], z[j], z[j + 1], dx);
        }
        Ok(())
    }

    #[allow(clippy::too_many_arguments)]
    fn channel_sweep_into(
        ci: usize,
        c: &Channel,
        z: &[f64],
        q: &[f64],
        qo: &[f64],
        m_old: &[f64],
        storage_old: &[f64],
        dt: f64,
        theta: f64,
        h: &mut [Hyd],
        mat: &mut Banded,
        out: &mut [f64],
    ) -> Result<(), StepError> {
        let m = c.sections.len();
        let dx = c.length / (m - 1) as f64;
        for j in 0..m {
            h[j] = hyd(&c.sections[j], z[j], c.manning);
            if h[j].area <= 0.0 || h[j].k <= 0.0 {
                return Err(StepError::Dry {
                    channel: ci,
                    point: j,
                });
            }
        }
        let n = 2 * m;
        mat.clear();
        out.fill(0.0);
        // End-level boundary rows: row 0 -> dZ_0 = 1*dZ_up, row n-1 -> dZ_{m-1} = 1*dZ_down.
        mat.add(0, 1, 1.0);
        out[1] = 1.0; // ru[0] = 1.0
        mat.add(n - 1, n - 1, 1.0);
        out[(n - 1) * 3 + 2] = 1.0; // rd[n - 1] = 1.0

        let df_dz = |p: Hyd, qq: f64| {
            qq * qq.abs() * (p.width / (p.k * p.k) - 2.0 * p.area * p.dk / (p.k * p.k * p.k))
        };
        let df_dq = |p: Hyd, qq: f64| 2.0 * p.area * qq.abs() / (p.k * p.k);

        for j in 0..m - 1 {
            let (a, b) = (h[j], h[j + 1]);
            let (qa, qb, za, zb) = (q[j], q[j + 1], z[j], z[j + 1]);
            let mid = middle(c, j, za, zb);
            if let Some(p) = mid {
                if p.area <= 0.0 || p.k <= 0.0 {
                    return Err(StepError::Dry {
                        channel: ci,
                        point: j,
                    });
                }
            }
            let (w_end, w_mid) = if mid.is_some() {
                (END_WEIGHT, MID_WEIGHT)
            } else {
                (0.5, 0.0)
            };
            let (row1, row2) = (2 * j + 1, 2 * j + 2);
            let (cqa, cza, cqb, czb) = (2 * j, 2 * j + 1, 2 * j + 2, 2 * j + 3);
            let s_new = storage(a.area, b.area, mid.map(|p| p.area));
            let mid_width = mid.map_or(0.0, |p| p.width);
            let (ds_dza, ds_dzb) = (
                w_end * a.width + w_mid * 0.5 * mid_width,
                w_end * b.width + w_mid * 0.5 * mid_width,
            );
            let f1 = (s_new - storage_old[j]) / dt
                + (theta * (qb - qa) + (1.0 - theta) * (qo[j + 1] - qo[j])) / dx;
            mat.add(row1, cqa, -theta / dx);
            mat.add(row1, cza, ds_dza / dt);
            mat.add(row1, cqb, theta / dx);
            mat.add(row1, czb, ds_dzb / dt);
            out[row1 * 3] = -f1;

            let f2 = (qa + qb - qo[j] - qo[j + 1]) / (2.0 * dt)
                + theta * momentum(a, b, mid, qa, qb, za, zb, dx)
                + (1.0 - theta) * m_old[j];
            let (mid_dq, mid_dz) = mid.map_or((0.0, 0.0), |p| {
                let qm = f64::midpoint(qa, qb);
                (0.5 * df_dq(p, qm), 0.5 * df_dz(p, qm))
            });
            let dm_dqa = -2.0 * qa / (a.area * dx) + G * (w_end * df_dq(a, qa) + w_mid * mid_dq);
            let dm_dqb = 2.0 * qb / (b.area * dx) + G * (w_end * df_dq(b, qb) + w_mid * mid_dq);
            let dm_dza = qa * qa * a.width / (a.area * a.area * dx) + G * ds_dza * (zb - za) / dx
                - G * s_new / dx
                + G * (w_end * df_dz(a, qa) + w_mid * mid_dz);
            let dm_dzb = -qb * qb * b.width / (b.area * b.area * dx)
                + G * ds_dzb * (zb - za) / dx
                + G * s_new / dx
                + G * (w_end * df_dz(b, qb) + w_mid * mid_dz);
            mat.add(row2, cqa, 1.0 / (2.0 * dt) + theta * dm_dqa);
            mat.add(row2, cza, theta * dm_dza);
            mat.add(row2, cqb, 1.0 / (2.0 * dt) + theta * dm_dqb);
            mat.add(row2, czb, theta * dm_dzb);
            out[row2 * 3] = -f2;
        }
        mat.solve_interleaved(out, 3)
            .map_err(|_| StepError::Singular)
    }

    /// Optionally multi-threaded and step-damped Newton advance. When
    /// `max_dz <= 0.0`, produces the same iterates as [`Network::step`].
    /// The channel sweeps reuse workspace storage. Flooded areas allocate
    /// their own grids and, on a limited withdrawal, a list of fixed areas.
    ///
    /// # Errors
    /// A channel running dry, a singular system, or no convergence within `set.max_iterations`.
    ///
    /// # Panics
    /// If a scoped worker thread panics during a parallel channel sweep.
    #[allow(clippy::too_many_lines, clippy::too_many_arguments)]
    pub fn step_fast(
        &self,
        state: &mut State,
        ws: &mut Workspace,
        dt: f64,
        forcing: &Forcing,
        set: &Settings,
        max_dz: f64,
        threads: usize,
    ) -> Result<usize, StepError> {
        let theta = set.theta;
        ws.old.copy_from(state);
        for (ci, c) in self.channels.iter().enumerate() {
            Self::precompute_channel_old(
                ci,
                c,
                &ws.old.z[ci],
                &ws.old.q[ci],
                &mut ws.chan_h[ci],
                &mut ws.s_old[ci],
                &mut ws.m_old[ci],
            )?;
        }
        for (e, el) in self.elements.iter().enumerate() {
            let params = forcing.params.get(e).map_or(&[][..], Vec::as_slice);
            let nz = &ws.old.node_z;
            el.predict(&mut state.elements[e], &|n| nz[n], dt, params);
        }

        let n_chan = self.channels.len();
        let mut change = f64::INFINITY;
        let mut fixed = Vec::new();
        let mut worst = Place::Nowhere;

        for iteration in 1..=set.max_iterations {
            if threads > 1 && n_chan >= 16 {
                let chunk = n_chan.div_ceil(threads);
                let channels = self.channels.as_slice();
                let sz = state.z.as_slice();
                let sq = state.q.as_slice();
                let oq = ws.old.q.as_slice();
                let mo = ws.m_old.as_slice();
                let so = ws.s_old.as_slice();
                let mut h_rem = ws.chan_h.as_mut_slice();
                let mut mat_rem = ws.chan_mat.as_mut_slice();
                let mut sw_rem = ws.sweeps.as_mut_slice();
                let mut err_slot: Result<(), StepError> = Ok(());
                std::thread::scope(|scope| {
                    let mut handles = Vec::with_capacity(threads);
                    let mut start = 0;
                    while start < n_chan {
                        let len = chunk.min(n_chan - start);
                        let (h_c, h_rest) = h_rem.split_at_mut(len);
                        let (m_c, m_rest) = mat_rem.split_at_mut(len);
                        let (w_c, w_rest) = sw_rem.split_at_mut(len);
                        h_rem = h_rest;
                        mat_rem = m_rest;
                        sw_rem = w_rest;
                        let base = start;
                        handles.push(scope.spawn(move || -> Result<(), StepError> {
                            for k in 0..len {
                                let ci = base + k;
                                Self::channel_sweep_into(
                                    ci,
                                    &channels[ci],
                                    &sz[ci],
                                    &sq[ci],
                                    &oq[ci],
                                    &mo[ci],
                                    &so[ci],
                                    dt,
                                    theta,
                                    &mut h_c[k],
                                    &mut m_c[k],
                                    &mut w_c[k],
                                )?;
                            }
                            Ok(())
                        }));
                        start += len;
                    }
                    for h in handles {
                        if let Err(e) = h.join().expect("channel_sweep thread panicked") {
                            if err_slot.is_ok() {
                                err_slot = Err(e);
                            }
                        }
                    }
                });
                err_slot?;
            } else {
                for (ci, c) in self.channels.iter().enumerate() {
                    Self::channel_sweep_into(
                        ci,
                        c,
                        &state.z[ci],
                        &state.q[ci],
                        &ws.old.q[ci],
                        &ws.m_old[ci],
                        &ws.s_old[ci],
                        dt,
                        theta,
                        &mut ws.chan_h[ci],
                        &mut ws.chan_mat[ci],
                        &mut ws.sweeps[ci],
                    )?;
                }
            }

            ws.node_mat.clear();
            ws.node_rhs.fill(0.0);
            let at = |g: usize| self.pos[g];

            for n in 0..self.nodes {
                if let Some(level) = forcing.stage[n] {
                    ws.node_mat.add(at(n), at(n), 1.0);
                    ws.node_rhs[at(n)] = level - state.node_z[n];
                    continue;
                }
                let mut residual = forcing.inflow[n];
                let mut constant = 0.0;
                for &(ci, sign, i) in &self.ends_at[n] {
                    let c = &self.channels[ci];
                    let sw = &ws.sweeps[ci];
                    residual += sign * state.q[ci][i / 2];
                    constant += sign * sw[i * 3];
                    ws.node_mat.add(at(n), at(c.up), sign * sw[i * 3 + 1]);
                    ws.node_mat.add(at(n), at(c.down), sign * sw[i * 3 + 2]);
                }
                for &(e, k, coef) in &ws.flows_at[n] {
                    residual -= coef * state.elements[e][k];
                    ws.node_mat.add(at(n), at(self.offset[e] + k), -coef);
                }
                ws.node_rhs[at(n)] = -residual - constant;
            }

            for (e, el) in self.elements.iter().enumerate() {
                ws.lin.residual.clear();
                ws.lin.d_own.clear();
                ws.lin.d_node.clear();
                let nz = &state.node_z;
                let ends = |c: usize, end: usize| {
                    let ch = &self.channels[c];
                    let j = if end == 0 { 0 } else { ch.sections.len() - 1 };
                    (state.q[c][j], ch.sections[j].props(state.z[c][j]).area)
                };
                let ctx = Context {
                    dt,
                    theta,
                    params: forcing.params.get(e).map_or(&[][..], Vec::as_slice),
                    ends: &ends,
                };
                el.linearize(
                    &state.elements[e],
                    &ws.old.elements[e],
                    &|n| nz[n],
                    &ctx,
                    &mut ws.lin,
                );
                let off = self.offset[e];
                for (k, r) in ws.lin.residual.iter().enumerate() {
                    ws.node_rhs[at(off + k)] = -r;
                }
                for &(eq, k, v) in &ws.lin.d_own {
                    ws.node_mat.add(at(off + eq), at(off + k), v);
                }
                for &(eq, n, v) in &ws.lin.d_node {
                    ws.node_mat.add(at(off + eq), at(n), v);
                }
            }

            ws.node_mat
                .solve_interleaved(&mut ws.node_rhs, 1)
                .map_err(|_| StepError::Singular)?;

            let mut raw_dz: f64 = 0.0;
            if max_dz > 0.0 {
                for n in 0..self.nodes {
                    raw_dz = raw_dz.max(ws.node_rhs[at(n)].abs());
                }
                for (ci, c) in self.channels.iter().enumerate() {
                    let du = ws.node_rhs[at(c.up)];
                    let dd = ws.node_rhs[at(c.down)];
                    let sw = &ws.sweeps[ci];
                    for j in 0..c.sections.len() {
                        let r = 2 * j + 1;
                        let dz = sw[r * 3] + sw[r * 3 + 1] * du + sw[r * 3 + 2] * dd;
                        raw_dz = raw_dz.max(dz.abs());
                    }
                }
            }
            let damped = max_dz > 0.0 && raw_dz > max_dz;
            let alpha = if damped { max_dz / raw_dz } else { 1.0 };

            let mut dz_max: f64 = 0.0;
            let mut dq_max: f64 = 0.0;
            let mut q_max: f64 = 1.0;
            let (mut big_z, mut big_q) = ((0.0, Place::Nowhere), (0.0, Place::Nowhere));

            for (n, z) in state.node_z.iter_mut().enumerate() {
                let dn = ws.node_rhs[at(n)];
                *z += alpha * dn;
                dz_max = dz_max.max(dn.abs());
                if dn.abs() > big_z.0 {
                    big_z = (dn.abs(), Place::Node(n));
                }
            }
            for (e, el) in self.elements.iter().enumerate() {
                for (k, u) in state.elements[e].iter_mut().enumerate().take(el.size()) {
                    let v = ws.node_rhs[at(self.offset[e] + k)];
                    *u += alpha * v;
                    dq_max = dq_max.max(v.abs());
                    if v.abs() > big_q.0 {
                        big_q = (v.abs(), Place::Element(e, k));
                    }
                }
            }
            for (ci, c) in self.channels.iter().enumerate() {
                let (du, dd) = (ws.node_rhs[at(c.up)], ws.node_rhs[at(c.down)]);
                let sw = &ws.sweeps[ci];
                for j in 0..c.sections.len() {
                    let rq = 2 * j;
                    let rz = 2 * j + 1;
                    let dq = sw[rq * 3] + sw[rq * 3 + 1] * du + sw[rq * 3 + 2] * dd;
                    let dz = sw[rz * 3] + sw[rz * 3 + 1] * du + sw[rz * 3 + 2] * dd;
                    state.q[ci][j] += alpha * dq;
                    state.z[ci][j] += alpha * dz;
                    dq_max = dq_max.max(dq.abs());
                    dz_max = dz_max.max(dz.abs());
                    q_max = q_max.max(state.q[ci][j].abs());
                    if dz.abs() > big_z.0 {
                        big_z = (dz.abs(), Place::Channel(ci, j));
                    }
                    if dq.abs() > big_q.0 {
                        big_q = (dq.abs(), Place::Channel(ci, j));
                    }
                }
                let m = c.sections.len();
                state.z[ci][0] = state.node_z[c.up];
                state.z[ci][m - 1] = state.node_z[c.down];
            }
            change = dz_max.max(dq_max / q_max);
            worst = if dz_max >= dq_max / q_max {
                big_z.1
            } else {
                big_q.1
            };
            if !damped
                && dz_max < set.tolerance
                && dq_max < set.tolerance * q_max
                && self.finish_step(state, &ws.old, dt, forcing, theta, &mut fixed)
            {
                return Ok(iteration);
            }
        }
        Err(StepError::NoConvergence {
            iterations: set.max_iterations,
            change,
            at: worst,
        })
    }

    /// Adaptive step using [`Workspace`] without pre-cloning `State` on normal steps:
    /// `ws.old` preserves the pre-step state and only clones when a step halves.
    /// Returns `(substeps_taken, total_newton_iterations)`.
    ///
    /// # Errors
    /// The step's error, if it fails even cut into `2^halvings` parts.
    #[allow(clippy::too_many_arguments)]
    pub fn step_adaptive_fast(
        &self,
        state: &mut State,
        ws: &mut Workspace,
        dt: f64,
        before: &Forcing,
        after: &Forcing,
        set: &Settings,
        halvings: u32,
        max_dz: f64,
        threads: usize,
    ) -> Result<(usize, usize), StepError> {
        self.step_adaptive_fast_observed(
            state,
            ws,
            dt,
            before,
            after,
            set,
            halvings,
            max_dz,
            threads,
            &mut |_, _| {},
        )
    }

    /// As [`Self::step_adaptive_fast`], visiting each accepted interval in time
    /// order. A whole step that is retried contributes nothing to the integral.
    /// Only use the recorded intervals after the entire step succeeds.
    ///
    /// # Errors
    /// As for [`Self::step_adaptive_fast`].
    #[allow(clippy::too_many_arguments)]
    pub fn step_adaptive_fast_observed(
        &self,
        state: &mut State,
        ws: &mut Workspace,
        dt: f64,
        before: &Forcing,
        after: &Forcing,
        set: &Settings,
        halvings: u32,
        max_dz: f64,
        threads: usize,
        accepted: &mut impl FnMut(f64, &State),
    ) -> Result<(usize, usize), StepError> {
        match self.step_fast(state, ws, dt, after, set, max_dz, threads) {
            Ok(iters) => {
                accepted(dt, state);
                Ok((1, iters))
            }
            Err(e) if halvings == 0 => Err(e),
            Err(_) => {
                let saved = ws.old.clone();
                state.copy_from(&saved);
                let mid = Forcing::between(before, after, 0.5);
                let (a_steps, a_it) = self.step_adaptive_fast_observed(
                    state,
                    ws,
                    dt / 2.0,
                    before,
                    &mid,
                    set,
                    halvings - 1,
                    max_dz,
                    threads,
                    accepted,
                )?;
                let (b_steps, b_it) = self.step_adaptive_fast_observed(
                    state,
                    ws,
                    dt / 2.0,
                    &mid,
                    after,
                    set,
                    halvings - 1,
                    max_dz,
                    threads,
                    accepted,
                )?;
                Ok((a_steps + b_steps, a_it + b_it))
            }
        }
    }
}

#[cfg(test)]
mod tests;
