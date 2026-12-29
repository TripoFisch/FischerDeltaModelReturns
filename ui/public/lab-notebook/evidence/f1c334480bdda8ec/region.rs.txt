//! A region's reaches run together, passing parcels and flow particles across
//! every join, with one mass balance for them all (issue #60).
//!
//! A region is river reaches (`RiverTracer`), channel networks (`NetworkTracer`)
//! and meshes (`MeshTracer`). Each runs on its own; the region steps them
//! together, `EXCHANGE_S` at a time, and after each step hands on what
//! crossed a join:
//!
//! - what passed the end of a river reach is released, one parcel each, where
//!   that river joins the next: part way along another river reach, or at the
//!   head of a network's channel;
//! - what a network pumped out through an outlet enters the network the
//!   outlet feeds (a canal) at its junction;
//! - what left a network for a mesh, at a junction or a cut, enters the mesh
//!   at that crossing's place on the mesh;
//! - what crossed a mesh's handoff edge enters the network that edge hands
//!   to, at the crossing of that join nearest where it crossed;
//! - what crossed a mesh's handoff edge toward another mesh (two meshes
//!   meeting along a line, node for node: a bay and its coast, #113) enters
//!   that mesh at the same point, or within `JOIN_NEAR_M` of it where the
//!   two meshes' coastlines differ at the line's ends.
//!
//! The joins are given as plain data (which reach, which junction, cut or
//! outlet, and where); the region knows nothing of ids or files. Mass handed
//! to a join with nowhere to go is kept on the books as lost at the join,
//! never dropped. Mass passed from one reach to another is counted as released
//! once, in the reach it was first released into.
//! Sediment-bound material keeps its phase between supported networks. A mesh
//! cannot yet transport that phase: its mass is censored as `unsupported_at_join`,
//! never relabelled dissolved. Such a run is incomplete, not a valid bound-tracer
//! forecast; callers must check `RegionBalance::transport_complete`.
//!
//! A parcel that has left a reach (handed on, out to sea, pumped out) is let
//! go of there after each exchange (#188): what it carried is on the books
//! already, and where it first stranded on a mesh's shore is kept. A parcel
//! crossing a join to and fro (in the mouth of a bay, with every tide) is then
//! held once, in the reach it is in, and the reaches hold no more records
//! than there are parcels about.
//!
//! The reaches are shared (`Shared`): the region steps them, and whoever made
//! them (the browser's worker) still reads them to draw.

use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

use fdmr_math::fate::{self, Part, Weathering, BANK_TYPES};

use crate::backtrace::{Arrival, Source};
use crate::mesh::{MeshFate, MeshTracer};
use crate::network::{HandoffError, NetRelease, NetworkTracer, Place, Via};
use crate::RiverTracer;

/// A reach the region steps and its maker reads.
pub type Shared<T> = Rc<RefCell<T>>;

/// One of a region's networks or meshes, by the index it was given.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Reach {
    Network(usize),
    Mesh(usize),
}

/// Reaches pass parcels to each other this often, s of model time. A parcel
/// handed back waits at most this long at the join.
pub const EXCHANGE_S: f64 = 300.0;

/// How far from where it crossed a parcel passing from one mesh to another
/// may enter it, m: the meshes meet node for node along their line, so only
/// at its ends, where each draws its own coastline, is the crossing point
/// off the other mesh (by up to a cell of the coarser one, under 4 km where
/// a 3.9 km coastal grid meets a bay mesh).
pub const JOIN_NEAR_M: f64 = 5000.0;

/// Where what passes the end of a river reach goes.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum RiverEnd {
    /// Nowhere: it stays counted as past the end of the reach.
    Open,
    /// Into river reach `to`, `at_m` m along it.
    River { to: usize, at_m: f64 },
    /// Into network `to`, at the end of the channel incident on the river.
    Network {
        to: usize,
        channel: usize,
        at_m: f64,
    },
    /// Where a river divides in two: a share `share_a` (0 to 1) of what passes
    /// enters river `a` at `a_at_m` m along it, the rest river `b` at `b_at_m`,
    /// each parcel cut in two by mass (the measured split of the water).
    Split {
        a: usize,
        a_at_m: f64,
        b: usize,
        b_at_m: f64,
        share_a: f64,
    },
    /// The river hands on to a reach that is not here: lost at the join.
    Lost,
}

/// Where something enters a network from a mesh.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Entry {
    /// At this junction.
    Junction(usize),
    /// Through this cut (`NetworkTracer::set_cuts`).
    Cut(usize),
}

/// A place on a mesh where a network's join crosses into it.
#[derive(Debug, Clone, Copy, PartialEq)]
struct Crossing {
    mesh: usize,
    x: f64,
    y: f64,
}

struct NetworkReach {
    tracer: Shared<NetworkTracer>,
    /// A canal: what is in it and carried on down it is shown apart.
    canal: bool,
    /// Each outlet's network and junction (`set_outlets` order); None: lost.
    outlets: Vec<Option<(usize, usize)>>,
    /// Junctions where it passes things to a mesh, and where they enter.
    junctions: HashMap<usize, Crossing>,
    /// Each cut's place on the mesh it passes to (`set_cuts` order).
    cuts: Vec<Option<Crossing>>,
}

struct MeshReach {
    tracer: Shared<MeshTracer>,
    /// The network each handoff edge (by id) passes to.
    edges: HashMap<u32, usize>,
    /// The mesh each handoff edge (by id) passes to, where it meets another mesh.
    meshes: HashMap<u32, usize>,
    /// For each network, its crossings into this mesh, in order: what crosses
    /// back goes in at the nearest (the first of equals).
    back: HashMap<usize, Vec<(Entry, f64, f64)>>,
}

/// Every reach's mass together, kg (specification section 8.1).
#[derive(Debug, Clone, Copy, Default, PartialEq)]
pub struct RegionBalance {
    /// Released into the region (mass passed between reaches counted once).
    pub released: f64,
    /// In the water of the rivers, networks (not canals) and meshes.
    pub in_water: f64,
    /// Past the end of a river reach that hands on to nothing.
    pub past_end: f64,
    pub decayed: f64,
    /// Exported from a network (not a canal) and not carried on.
    pub exported: f64,
    pub diverted: f64,
    /// Out to sea from a network.
    pub to_sea: f64,
    /// Out to sea from a mesh.
    pub mesh_to_sea: f64,
    /// In a canal's water.
    pub canal_in_water: f64,
    /// Carried on down a canal, beyond the map.
    pub canal_exported: f64,
    /// Bound to sediment, settled on the bed.
    pub on_bed: f64,
    /// Handed to a join with nowhere to go.
    pub lost_at_join: f64,
    /// Censored at an unsupported phase transfer, kg. Not physically removed,
    /// not counted as dissolved or lost at a geometric join, and not advanced
    /// after this point. Any positive value makes the transport incomplete.
    pub unsupported_at_join: f64,
    /// Evaporated (an oil).
    pub to_air: f64,
    /// Of `in_water`, what floats (an oil's slick).
    pub afloat: f64,
    /// In the water inside a mesh's mouth now, and that has come in (#114).
    pub inside: f64,
    pub entered: f64,
    /// Stranded on a network's banks or a mesh's shores, by bank type.
    pub ashore: [f64; BANK_TYPES],
    /// Taken up where it was, by the kind of place (a network's channels and pools).
    pub uptake: f64,
    /// Settled in a network's pools and buried under the bed.
    pub buried: f64,
    /// Skimmed off the surface (`Region::set_skimming`).
    pub recovered: f64,
}

impl RegionBalance {
    /// Everything that has happened to the released mass: equal to `released`.
    #[must_use]
    pub fn accounted(&self) -> f64 {
        self.in_water
            + self.past_end
            + self.decayed
            + self.exported
            + self.diverted
            + self.to_sea
            + self.mesh_to_sea
            + self.canal_in_water
            + self.canal_exported
            + self.on_bed
            + self.lost_at_join
            + self.unsupported_at_join
            + self.to_air
            + self.ashore.iter().sum::<f64>()
            + self.uptake
            + self.buried
            + self.recovered
    }

    /// Whether all joins represented the transferred material. This only
    /// checks handoff completeness; it is not a forecast-skill certification.
    #[must_use]
    pub fn transport_complete(&self) -> bool {
        self.unsupported_at_join == 0.0 && self.lost_at_join == 0.0
    }
}

/// The reaches of a region, run together.
#[derive(Default)]
pub struct Region {
    rivers: Vec<(Shared<RiverTracer>, RiverEnd)>,
    networks: Vec<NetworkReach>,
    meshes: Vec<MeshReach>,
    /// Mass passed into another reach, kg: counted there as released, so taken
    /// off the total once.
    handed_in: f64,
    lost_at_join: f64,
    unsupported_at_join: f64,
    /// Skimmers at work from this time, s, recovering this much, kg/s (`set_skimming`).
    skim_from: f64,
    skim_capacity: f64,
    /// Water traced back to where it came into the region (`step_back_to`,
    /// #196): the reach it came in by, and where and when.
    came_from: Vec<(Reach, Arrival)>,
    /// Keep the records of the parcels that have left (`forget_gone`), to
    /// check that letting go of them changes nothing.
    #[cfg(test)]
    keep_gone: bool,
}

impl Region {
    #[must_use]
    pub fn new() -> Self {
        Self::default()
    }

    /// Add a river reach; returns its index. Add them upstream first: each is
    /// stepped, and hands on what passed its end, in the order added.
    pub fn add_river(&mut self, e: Shared<RiverTracer>) -> usize {
        self.rivers.push((e, RiverEnd::Open));
        self.rivers.len() - 1
    }

    /// Add a network (a canal if `canal`); returns its index.
    pub fn add_network(&mut self, n: Shared<NetworkTracer>, canal: bool) -> usize {
        self.networks.push(NetworkReach {
            tracer: n,
            canal,
            outlets: Vec::new(),
            junctions: HashMap::new(),
            cuts: Vec::new(),
        });
        self.networks.len() - 1
    }

    /// Add a mesh; returns its index.
    pub fn add_mesh(&mut self, m: Shared<MeshTracer>) -> usize {
        self.meshes.push(MeshReach {
            tracer: m,
            edges: HashMap::new(),
            meshes: HashMap::new(),
            back: HashMap::new(),
        });
        self.meshes.len() - 1
    }

    /// Where what passes the end of river `from` goes.
    pub fn set_river_end(&mut self, from: usize, end: RiverEnd) {
        self.rivers[from].1 = end;
    }

    /// Network `net`'s outlet `k` (its `set_outlets` order) feeds network `to` at junction `node`.
    pub fn set_outlet(&mut self, net: usize, k: usize, to: usize, node: usize) {
        let o = &mut self.networks[net].outlets;
        if o.len() <= k {
            o.resize(k + 1, None);
        }
        o[k] = Some((to, node));
    }

    /// What network `net` passes on at junction `node` enters mesh `mesh` at
    /// (x, y), m. The first mesh given for a junction keeps it.
    pub fn set_junction_out(&mut self, net: usize, node: usize, mesh: usize, x: f64, y: f64) {
        self.networks[net]
            .junctions
            .entry(node)
            .or_insert(Crossing { mesh, x, y });
    }

    /// What network `net` passes on through cut `k` enters mesh `mesh` at (x, y), m.
    pub fn set_cut_out(&mut self, net: usize, k: usize, mesh: usize, x: f64, y: f64) {
        let c = &mut self.networks[net].cuts;
        if c.len() <= k {
            c.resize(k + 1, None);
        }
        c[k] = Some(Crossing { mesh, x, y });
    }

    /// Mesh `mesh`'s handoff edge `edge` (its id) passes to network `net`.
    pub fn set_edge(&mut self, mesh: usize, edge: u32, net: usize) {
        self.meshes[mesh].edges.insert(edge, net);
    }

    /// Mesh `mesh`'s handoff edge `edge` (its id) passes to mesh `to`, at the
    /// same point (the two meshes meet along a line, in one plane).
    pub fn set_mesh_edge(&mut self, mesh: usize, edge: u32, to: usize) {
        self.meshes[mesh].meshes.insert(edge, to);
    }

    /// A crossing of the join between network `net` and mesh `mesh`, at (x, y)
    /// on the mesh: what crosses back from the mesh nearest it enters `net` there.
    pub fn add_crossing_back(&mut self, mesh: usize, net: usize, at: Entry, x: f64, y: f64) {
        self.meshes[mesh]
            .back
            .entry(net)
            .or_default()
            .push((at, x, y));
    }

    /// The region's time, s: the earliest of its reaches' (they move together).
    #[must_use]
    pub fn time(&self) -> f64 {
        let r = self.rivers.iter().map(|(e, _)| e.borrow().time());
        let n = self.networks.iter().map(|n| n.tracer.borrow().time());
        let m = self.meshes.iter().map(|m| m.tracer.borrow().time());
        r.chain(n).chain(m).fold(f64::INFINITY, f64::min)
    }

    /// Run every reach on to `to` together, passing parcels across every join.
    /// Inspect `balance().transport_complete()` before using the result:
    /// unsupported phase transfers are censored, not silently approximated.
    pub fn step_to(&mut self, to: f64) {
        let mut now = self.time();
        while now < to {
            let t = to.min(now + EXCHANGE_S);
            self.share_skimming(now, t - now);
            // Rivers first, upstream ones first, each into what it joins.
            for i in 0..self.rivers.len() {
                let out = {
                    let mut e = self.rivers[i].0.borrow_mut();
                    e.step_to(t);
                    e.take_outflow()
                };
                self.hand_out(i, &out);
            }
            // Networks on, then into the canals and meshes they feed.
            for i in 0..self.networks.len() {
                let handed = {
                    let mut n = self.networks[i].tracer.borrow_mut();
                    n.step_to(t);
                    n.take_handed()
                };
                for h in handed {
                    self.receive_from_network(i, h.via, h.t, h.mass, &h.weathering, h.bound);
                }
            }
            // Meshes on, then back into the networks at the nearest crossing.
            for i in 0..self.meshes.len() {
                let handed = {
                    let mut m = self.meshes[i].tracer.borrow_mut();
                    m.step_to(t);
                    m.take_handed()
                };
                for (fate, mass, hl) in handed {
                    if let MeshFate::Handoff { id, x, y, t } = fate {
                        if let Some(&to) = self.meshes[i].meshes.get(&id) {
                            self.mesh_to_mesh(to, x, y, t, mass, &hl);
                        } else {
                            self.receive_from_mesh(i, id, x, y, mass, &hl);
                        }
                    }
                }
            }
            self.exchange_particles();
            self.forget_gone();
            let later = self.time();
            if later <= now {
                break; // a reach that cannot go on would hold the rest forever
            }
            now = later;
        }
    }

    /// Run back in time to `to`, s (< now), the networks and meshes together,
    /// passing parcels back across every join (issue #196,
    /// `crate::backtrace`): where the water now at each parcel was before,
    /// and where it came into the region. Each reach runs on its flow
    /// reversed (`NetworkTracer::step_back_to`, `MeshTracer::step_back_to`);
    /// what crosses a join is handed on through the same crossings as
    /// forward. Water a network takes in from another's pumps (an export
    /// canal's inflow where an outlet feeds it) goes back up the pumps into
    /// that network. The river reaches are not run backward: what a network
    /// takes in from a river is booked at that inflow. Parcels are kept
    /// whole (a conservative tracer), so the water in the reaches, that
    /// traced to its sources (`came_from`) and that lost at a join add up
    /// to what was released.
    pub fn step_back_to(&mut self, to: f64) {
        let n = self.networks.iter().map(|n| n.tracer.borrow().time());
        let m = self.meshes.iter().map(|m| m.tracer.borrow().time());
        let mut now = n.chain(m).fold(f64::NEG_INFINITY, f64::max);
        while now > to {
            let t = to.max(now - EXCHANGE_S);
            for i in 0..self.networks.len() {
                let (handed, came) = {
                    let mut n = self.networks[i].tracer.borrow_mut();
                    n.step_back_to(t);
                    (n.take_handed(), n.take_came_from())
                };
                for h in handed {
                    self.receive_from_network(i, h.via, h.t, h.mass, &h.weathering, h.bound);
                }
                for a in came {
                    self.network_source(i, a);
                }
            }
            for i in 0..self.meshes.len() {
                let (handed, came) = {
                    let mut m = self.meshes[i].tracer.borrow_mut();
                    m.step_back_to(t);
                    (m.take_handed(), m.take_came_from())
                };
                for (fate, mass, hl) in handed {
                    if let MeshFate::Handoff { id, x, y, t } = fate {
                        if let Some(&to) = self.meshes[i].meshes.get(&id) {
                            self.mesh_to_mesh(to, x, y, t, mass, &hl);
                        } else {
                            self.receive_from_mesh(i, id, x, y, mass, &hl);
                        }
                    }
                }
                self.came_from
                    .extend(came.into_iter().map(|a| (Reach::Mesh(i), a)));
            }
            self.forget_gone();
            now = t;
        }
    }

    /// A parcel traced back to an inflow of network `net`, or its sea: booked
    /// there, unless another network's pumps feed that inflow, when it goes
    /// back into that network where they take their water.
    fn network_source(&mut self, net: usize, a: Arrival) {
        if let Source::Inflow(node) = a.source {
            let fed = self.networks.iter().enumerate().find_map(|(j, n)| {
                let k = n.outlets.iter().position(|o| *o == Some((net, node)))?;
                Some((j, n.tracer.borrow().outlet_place(k)?))
            });
            if let Some((j, at)) = fed {
                let mut w = Weathering::default();
                w.visits.tag = a.tag;
                self.networks[j]
                    .tracer
                    .borrow_mut()
                    .take_parcel_at(at, a.mass, w);
                self.handed_in += a.mass;
                return;
            }
        }
        self.came_from.push((Reach::Network(net), a));
    }

    /// The water traced back to where it came into the region so far
    /// (`step_back_to`): the reach, and where and when it came in.
    #[must_use]
    pub fn came_from(&self) -> &[(Reach, Arrival)] {
        &self.came_from
    }

    /// The mass of the parcels in the water of the networks and meshes,
    /// whenever released, kg: with `came_from` and the mass lost at a join,
    /// all that was released into them (traced backward, `step_back_to`).
    #[must_use]
    pub fn mass_in_water_back(&self) -> f64 {
        let n: f64 = self
            .networks
            .iter()
            .map(|n| n.tracer.borrow().mass_in_water())
            .sum();
        let m: f64 = self
            .meshes
            .iter()
            .map(|m| m.tracer.borrow().mass_in_water())
            .sum();
        n + m
    }

    /// Every reach lets go of the records of the parcels that have left it
    /// (#188), now that what they carried has been handed on.
    fn forget_gone(&mut self) {
        #[cfg(test)]
        if self.keep_gone {
            return;
        }
        for (e, _) in &self.rivers {
            e.borrow_mut().forget_gone();
        }
        for n in &self.networks {
            n.tracer.borrow_mut().forget_gone();
        }
        for m in &self.meshes {
            m.tracer.borrow_mut().forget_gone();
        }
    }

    /// Drift every reach's flow particles `dt` s on the flow of the moment,
    /// time held (the page's still view), passing particles across the joins.
    pub fn drift_frozen(&mut self, dt: f64) {
        for (e, _) in &self.rivers {
            e.borrow_mut().drift_frozen(dt);
        }
        for n in &self.networks {
            n.tracer.borrow_mut().drift_frozen(dt);
        }
        for m in &self.meshes {
            m.tracer.borrow_mut().drift_frozen(dt);
        }
        self.exchange_particles();
    }

    /// Hand what passed the end of river `from` on to where it joins.
    fn hand_out(&mut self, from: usize, out: &[(f64, f64, Weathering)]) {
        let end = self.rivers[from].1;
        for &(t, mass, hl) in out {
            match end {
                RiverEnd::Open => {}
                RiverEnd::Lost => self.lost_at_join += mass,
                RiverEnd::River { to, at_m } => {
                    // A parcel of its own, never a release looped over every step (#84).
                    self.rivers[to]
                        .0
                        .borrow_mut()
                        .take_parcel(at_m, t, mass, hl);
                    self.handed_in += mass;
                }
                RiverEnd::Split {
                    a,
                    a_at_m,
                    b,
                    b_at_m,
                    share_a,
                } => {
                    let f = share_a.clamp(0.0, 1.0);
                    for (to, at_m, m) in [(a, a_at_m, mass * f), (b, b_at_m, mass * (1.0 - f))] {
                        if m > 0.0 {
                            self.rivers[to].0.borrow_mut().take_parcel(at_m, t, m, hl);
                        }
                    }
                    self.handed_in += mass;
                }
                RiverEnd::Network { to, channel, at_m } => {
                    self.networks[to]
                        .tracer
                        .borrow_mut()
                        .add_release(NetRelease {
                            at: Place::Channel(channel, at_m),
                            start: t,
                            duration: 0.0,
                            mass,
                            weathering: hl,
                            parcels: 1,
                        });
                    self.handed_in += mass;
                }
            }
        }
    }

    /// Where something network `net` passed on at `via` enters a mesh.
    fn crossing_out(&self, net: usize, via: Via) -> Option<Crossing> {
        let n = &self.networks[net];
        match via {
            Via::Junction(j) => n.junctions.get(&j).copied(),
            Via::Cut(k) => n.cuts.get(k).copied().flatten(),
            Via::Outlet(_) => None,
        }
    }

    fn record_network_handoff(&mut self, received: Result<(), HandoffError>, mass: f64) {
        match received {
            Ok(()) => self.handed_in += mass,
            Err(HandoffError::NoEntry) => self.lost_at_join += mass,
            Err(HandoffError::UnsupportedBoundTransport) => self.unsupported_at_join += mass,
        }
    }

    fn receive_from_network(
        &mut self,
        net: usize,
        via: Via,
        t: f64,
        mass: f64,
        hl: &Weathering,
        bound: bool,
    ) {
        if let Via::Outlet(k) = via {
            match self.networks[net].outlets.get(k).copied().flatten() {
                Some((to, node)) => {
                    let received = self.networks[to]
                        .tracer
                        .borrow_mut()
                        .take_parcel_in_phase(node, mass, *hl, bound);
                    self.record_network_handoff(received, mass);
                }
                None => self.lost_at_join += mass,
            }
            return;
        }
        let Some(c) = self.crossing_out(net, via) else {
            self.lost_at_join += mass;
            return;
        };
        // Mesh transport has no sediment-bound phase. Keep this mass censored
        // and visible in the region ledger instead of creating a dissolved parcel.
        if bound {
            self.unsupported_at_join += mass;
            return;
        }
        let taken = self.meshes[c.mesh]
            .tracer
            .borrow_mut()
            .take_parcel(c.x, c.y, mass, t, *hl);
        if taken {
            self.handed_in += mass;
        } else {
            self.lost_at_join += mass;
        }
    }

    /// The network, and where in it, for something that left mesh `mesh` by
    /// handoff edge `edge` at (x, y): the nearest crossing of that join.
    fn crossing_in(&self, mesh: usize, edge: u32, x: f64, y: f64) -> Option<(usize, Entry)> {
        let m = &self.meshes[mesh];
        let net = *m.edges.get(&edge)?;
        let mut best = None;
        let mut d = f64::INFINITY;
        for &(at, cx, cy) in m.back.get(&net)? {
            let dd = (cx - x).powi(2) + (cy - y).powi(2);
            if dd < d {
                d = dd;
                best = Some((net, at));
            }
        }
        best
    }

    fn receive_from_mesh(
        &mut self,
        mesh: usize,
        edge: u32,
        x: f64,
        y: f64,
        mass: f64,
        hl: &Weathering,
    ) {
        let Some((net, at)) = self.crossing_in(mesh, edge, x, y) else {
            self.lost_at_join += mass;
            return;
        };
        let received = {
            let mut n = self.networks[net].tracer.borrow_mut();
            match at {
                Entry::Cut(k) => n.take_parcel_at_cut_in_phase(k, mass, *hl, false),
                Entry::Junction(j) => n.take_parcel_in_phase(j, mass, *hl, false),
            }
        };
        self.record_network_handoff(received, mass);
    }

    /// What crossed from one mesh into mesh `to` at (x, y), at time t: there,
    /// or at the nearest place on it within `JOIN_NEAR_M`; else lost at the join.
    fn mesh_to_mesh(&mut self, to: usize, x: f64, y: f64, t: f64, mass: f64, hl: &Weathering) {
        let taken = {
            let mut m = self.meshes[to].tracer.borrow_mut();
            match m.locate_near(x, y, JOIN_NEAR_M) {
                Some((_, px, py)) => m.take_parcel(px, py, mass, t, *hl),
                None => false,
            }
        };
        if taken {
            self.handed_in += mass;
        } else {
            self.lost_at_join += mass;
        }
    }

    /// Flow particles that crossed a join carry on in the other reach, one for
    /// one, through the same crossing as water does (each reach gives up its
    /// oldest to take one in, so its number stays the same): what leaves the
    /// Delta carries on as a plume in the Bay, and the other way.
    fn exchange_particles(&mut self) {
        for i in 0..self.networks.len() {
            let handed = self.networks[i].tracer.borrow_mut().take_handed_particles();
            for via in handed {
                if let Via::Outlet(k) = via {
                    if let Some((to, node)) = self.networks[i].outlets.get(k).copied().flatten() {
                        self.networks[to].tracer.borrow_mut().take_particle(node);
                    }
                } else if let Some(c) = self.crossing_out(i, via) {
                    self.meshes[c.mesh]
                        .tracer
                        .borrow_mut()
                        .take_particle(c.x, c.y);
                }
            }
        }
        for i in 0..self.meshes.len() {
            let handed = self.meshes[i].tracer.borrow_mut().take_handed_particles();
            for (edge, x, y) in handed {
                if let Some(&to) = self.meshes[i].meshes.get(&edge) {
                    let mut m = self.meshes[to].tracer.borrow_mut();
                    if let Some((_, px, py)) = m.locate_near(x, y, JOIN_NEAR_M) {
                        m.take_particle(px, py);
                    }
                    continue;
                }
                let Some((net, at)) = self.crossing_in(i, edge, x, y) else {
                    continue;
                };
                let mut n = self.networks[net].tracer.borrow_mut();
                match at {
                    Entry::Cut(k) => n.take_particle_at_cut(k),
                    Entry::Junction(j) => n.take_particle(j),
                };
            }
        }
    }

    /// How many parcel records the reaches hold together (#188): about the
    /// parcels there are, however often they have crossed a join.
    #[must_use]
    pub fn records(&self) -> usize {
        let r: usize = self.rivers.iter().map(|(e, _)| e.borrow().records()).sum();
        let n: usize = self
            .networks
            .iter()
            .map(|n| n.tracer.borrow().records())
            .sum();
        let m: usize = self
            .meshes
            .iter()
            .map(|m| m.tracer.borrow().records())
            .sum();
        r + n + m
    }

    /// Each mesh's strandings (`MeshTracer::strandings`, #114): per mesh, in
    /// the order added, its count, then x, y, t and kg of each.
    #[must_use]
    pub fn strandings(&self) -> Vec<f64> {
        let mut out = Vec::new();
        for m in &self.meshes {
            let s = m.tracer.borrow().strandings();
            #[allow(clippy::cast_precision_loss)]
            out.push(s.len() as f64);
            for (x, y, t, kg) in s {
                out.extend([x, y, t, kg]);
            }
        }
        out
    }

    /// The parcels' visits to each area (`fdmr_math::visits`), every reach
    /// together, by area: each parcel once, in the reach it is in now or
    /// the one it left the region from. Residence times not yet ended are
    /// counted to the region's time.
    #[must_use]
    pub fn visits(&self) -> Vec<fdmr_math::visits::VisitTally> {
        use fdmr_math::visits::{VisitTally, AREAS};
        let now = self.time();
        let mut out = vec![VisitTally::default(); AREAS];
        let mut add = |v: &fdmr_math::visits::Visits, open: bool| {
            for (k, t) in out.iter_mut().enumerate() {
                t.add(v, k, now, open);
            }
        };
        for n in &self.networks {
            for (v, open) in n.tracer.borrow().visits() {
                add(v, open);
            }
        }
        for m in &self.meshes {
            for (v, open) in m.tracer.borrow().visits() {
                add(v, open);
            }
        }
        out
    }

    /// Everything that has happened to the released mass, every reach together.
    #[must_use]
    pub fn balance(&self) -> RegionBalance {
        let mut b = RegionBalance {
            released: -self.handed_in,
            lost_at_join: self.lost_at_join,
            unsupported_at_join: self.unsupported_at_join,
            ..RegionBalance::default()
        };
        for (e, end) in &self.rivers {
            let r = e.borrow().mass_balance();
            b.released += r.released;
            b.in_water += r.in_water;
            // Handed on (or lost at the join), it is counted there instead.
            if *end == RiverEnd::Open {
                b.past_end += r.past_end;
            }
            b.decayed += r.decayed;
            b.to_air += r.to_air;
            b.afloat += r.afloat;
            b.recovered += r.recovered;
        }
        for n in &self.networks {
            let r = n.tracer.borrow().balance();
            b.released += r.released;
            b.decayed += r.decayed;
            b.on_bed += r.on_bed;
            b.to_air += r.to_air;
            b.uptake += r.uptake;
            b.buried += r.buried;
            b.recovered += r.recovered;
            for (k, m) in r.ashore.iter().enumerate() {
                b.ashore[k] += m;
            }
            if !n.canal {
                b.afloat += r.afloat;
            }
            if n.canal {
                b.canal_in_water += r.in_water;
                b.canal_exported += r.exported;
            } else {
                b.in_water += r.in_water;
                b.exported += r.exported;
            }
            b.diverted += r.diverted;
            b.to_sea += r.to_sea;
        }
        for m in &self.meshes {
            let r = m.tracer.borrow().balance();
            b.released += r.released;
            b.in_water += r.in_water;
            b.decayed += r.decayed;
            b.mesh_to_sea += r.to_sea;
            b.to_air += r.to_air;
            b.afloat += r.afloat;
            for (k, a) in r.ashore.iter().enumerate() {
                b.ashore[k] += a;
            }
            b.inside += r.inside;
            b.entered += r.entered;
            b.recovered += r.recovered;
        }
        b
    }

    /// How much of `part` of what was released is in the water of the
    /// rivers, networks (not canals) and meshes now (kg, or a count).
    #[must_use]
    pub fn in_water_part(&self, part: Part) -> f64 {
        let r: f64 = self
            .rivers
            .iter()
            .map(|(e, _)| e.borrow().in_water_part(part))
            .sum();
        let n: f64 = self
            .networks
            .iter()
            .filter(|n| !n.canal)
            .map(|n| n.tracer.borrow().in_water_part(part))
            .sum();
        let m: f64 = self
            .meshes
            .iter()
            .map(|m| m.tracer.borrow().in_water_part(part))
            .sum();
        r + n + m
    }

    /// Skimmers recover floating oil from `start`, s, at `capacity` kg/s (0 for
    /// none) wherever it is afloat: each exchange window, what the capacity can
    /// take is shared over the whole slick (`fdmr_math::fate::skim_rate`).
    pub fn set_skimming(&mut self, start: f64, capacity: f64) {
        self.skim_from = start;
        self.skim_capacity = if capacity.is_finite() {
            capacity.max(0.0)
        } else {
            0.0
        };
    }

    /// Set every reach's skimming rate for the window from `now`, `dt` s long.
    fn share_skimming(&mut self, now: f64, dt: f64) {
        let rate = if self.skim_capacity > 0.0 && now >= self.skim_from {
            fate::skim_rate(self.skim_capacity, self.balance().afloat, dt)
        } else {
            0.0
        };
        for (e, _) in &self.rivers {
            e.borrow_mut().set_skim(rate);
        }
        for n in &self.networks {
            n.tracer.borrow_mut().set_skim(rate);
        }
        for m in &self.meshes {
            m.tracer.borrow_mut().set_skim(rate);
        }
    }

    /// Every reach shows `part` of what was released.
    pub fn set_shown(&mut self, part: Part) {
        for (e, _) in &self.rivers {
            e.borrow_mut().set_shown(part);
        }
        for n in &self.networks {
            n.tracer.borrow_mut().set_shown(part);
        }
        for m in &self.meshes {
            m.tracer.borrow_mut().set_shown(part);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::mesh::{MeshRelease, MeshTopology};
    use crate::network::Topology;
    use crate::Release;
    use fdmr_format::{Encoding, Field, FieldFile};

    fn shared<T>(v: T) -> Shared<T> {
        Rc::new(RefCell::new(v))
    }

    fn file(
        reach: &str,
        dims: u8,
        step_s: u32,
        steps: u32,
        elements: u32,
        fields: Vec<(&str, Vec<f32>)>,
    ) -> Vec<u8> {
        let f = FieldFile {
            reach: reach.into(),
            dims,
            elements,
            layers: 1,
            steps,
            t0: 0,
            step_s,
            fields: fields
                .into_iter()
                .map(|(n, v)| Field {
                    name: n.into(),
                    unit: String::new(),
                    encoding: Encoding::F32,
                    values: v,
                })
                .collect(),
        };
        let mut b = Vec::new();
        f.write_to(&mut b).unwrap();
        b
    }

    /// Each value held for every step.
    fn held(v: &[f32], steps: u32) -> Vec<f32> {
        v.iter()
            .copied()
            .cycle()
            .take(v.len() * steps as usize)
            .collect()
    }

    /// A river of five 1 km elements at 1 m/s.
    fn river() -> RiverTracer {
        let els: Vec<(f64, f64)> = (0..5)
            .map(|i| (f64::from(i) * 1000.0, f64::from(i + 1) * 1000.0))
            .collect();
        let mut e = RiverTracer::new(&els, 0.0, 11);
        let n = 5 * 96;
        e.load_day(&file(
            "river",
            1,
            900,
            96,
            5,
            vec![
                ("velocity", vec![1.0; n]),
                ("volume", vec![100_000.0; n]),
                ("dispersion", vec![5.0; n]),
            ],
        ))
        .unwrap();
        e
    }

    /// Network flows `q` per channel, area 10, over 400 steps of 900 s.
    fn network(topo: Topology, q: &[f32], seed: u64) -> NetworkTracer {
        let mut t = NetworkTracer::new(topo, 0.0, seed, 0.0);
        let len = u32::try_from(q.len()).unwrap();
        t.load_channels(&file(
            "net",
            1,
            900,
            400,
            len,
            vec![
                ("flow_up", held(q, 400)),
                ("flow_down", held(q, 400)),
                ("area", held(&vec![10.0; q.len()], 400)),
            ],
        ))
        .unwrap();
        t
    }

    /// The Delta: channel 0 (junction 0 to 1) splits into channel 1 (to
    /// junction 2, pumped out there to a canal) and channel 2 (to junction 3,
    /// tracked by the Bay).
    fn delta() -> NetworkTracer {
        let mut t = network(
            Topology {
                up: vec![0, 1, 1],
                down: vec![1, 2, 3],
                length: vec![1000.0; 3],
                nodes: 4,
                sea: vec![],
                pools: 0,
                link_pool: vec![],
                link_node: vec![],
            },
            &[40.0, 30.0, 10.0],
            5,
        );
        t.load_nodes(&file(
            "net",
            1,
            900,
            400,
            4,
            vec![
                ("export", held(&[0.0, 0.0, 30.0, 0.0], 400)),
                ("withdrawal", held(&[0.0; 4], 400)),
                ("volume", held(&[f32::NAN; 4], 400)),
            ],
        ))
        .unwrap();
        t.set_handoff(&[2]);
        t.set_outlets(&[2]);
        t
    }

    /// A canal: one channel to the sea.
    fn canal() -> NetworkTracer {
        network(
            Topology {
                up: vec![0],
                down: vec![1],
                length: vec![1000.0],
                nodes: 2,
                sea: vec![1],
                pools: 0,
                link_pool: vec![],
                link_node: vec![],
            },
            &[30.0],
            6,
        )
    }

    /// A bay: a channel 1000 m long and 200 m wide in triangles, land along
    /// its sides, the sea at x = 1000 and a handoff edge (id 7) at x = 0,
    /// with a uniform current u.
    fn bay(u: f32) -> MeshTracer {
        let (nx, ny) = (11usize, 3usize);
        let (mut x, mut y) = (Vec::new(), Vec::new());
        for j in 0..ny {
            for i in 0..nx {
                #[allow(clippy::cast_precision_loss)]
                {
                    x.push(i as f64 * 100.0);
                    y.push(j as f64 * 100.0);
                }
            }
        }
        let id = |i: usize, j: usize| j * nx + i;
        let mut tri = Vec::new();
        for j in 0..ny - 1 {
            for i in 0..nx - 1 {
                tri.push([id(i, j), id(i + 1, j), id(i + 1, j + 1)]);
                tri.push([id(i, j), id(i + 1, j + 1), id(i, j + 1)]);
            }
        }
        let n = x.len();
        let topo = MeshTopology {
            depth: vec![5.0; n],
            x,
            y,
            tri,
            open: (0..ny - 1)
                .map(|j| (id(nx - 1, j), id(nx - 1, j + 1)))
                .collect(),
            handoff: (0..ny - 1).map(|j| (id(0, j), id(0, j + 1), 7)).collect(),
        };
        let mut m = MeshTracer::new(topo, 0.0, 3, 0.0);
        let steps = 25;
        let len = n * steps as usize;
        m.load_day(&file(
            "bay",
            2,
            3600,
            steps,
            u32::try_from(n).unwrap(),
            vec![
                ("u", vec![u; len]),
                ("v", vec![0.0; len]),
                ("level", vec![0.0; len]),
            ],
        ))
        .unwrap();
        m
    }

    /// A strip of water 1000 m long and 200 m wide from x0, land along its
    /// sides, a uniform current u; its west end (x0) a handoff edge `west` or
    /// land, its east end a handoff edge `east` or the open sea.
    fn strip(x0: f64, u: f32, west: Option<u32>, east: Option<u32>) -> MeshTracer {
        strip_with(x0, &|_| u, west, east, east.is_none())
    }

    /// `strip`, its current `u(k)` at hour k (25 hours), its east end the
    /// open sea where `sea`, else handoff edge `east` or land.
    fn strip_with(
        x0: f64,
        u: &dyn Fn(u32) -> f32,
        west: Option<u32>,
        east: Option<u32>,
        sea: bool,
    ) -> MeshTracer {
        let (nx, ny) = (11usize, 3usize);
        let (mut x, mut y) = (Vec::new(), Vec::new());
        for j in 0..ny {
            for i in 0..nx {
                #[allow(clippy::cast_precision_loss)]
                {
                    x.push(x0 + i as f64 * 100.0);
                    y.push(j as f64 * 100.0);
                }
            }
        }
        let id = |i: usize, j: usize| j * nx + i;
        let mut tri = Vec::new();
        for j in 0..ny - 1 {
            for i in 0..nx - 1 {
                tri.push([id(i, j), id(i + 1, j), id(i + 1, j + 1)]);
                tri.push([id(i, j), id(i + 1, j + 1), id(i, j + 1)]);
            }
        }
        let n = x.len();
        let side = |i: usize| (0..ny - 1).map(move |j| (id(i, j), id(i, j + 1)));
        let mut handoff: Vec<(usize, usize, u32)> = Vec::new();
        if let Some(w) = west {
            handoff.extend(side(0).map(|(a, b)| (a, b, w)));
        }
        if let Some(e) = east {
            handoff.extend(side(nx - 1).map(|(a, b)| (a, b, e)));
        }
        let topo = MeshTopology {
            depth: vec![5.0; n],
            x,
            y,
            tri,
            open: if sea { side(nx - 1).collect() } else { vec![] },
            handoff,
        };
        let mut m = MeshTracer::new(topo, 0.0, 3, 0.0);
        let steps = 25;
        let len = n * steps as usize;
        let us: Vec<f32> = (0..steps).flat_map(|k| vec![u(k); n]).collect();
        m.load_day(&file(
            "strip",
            2,
            3600,
            steps,
            u32::try_from(n).unwrap(),
            vec![("u", us), ("v", vec![0.0; len]), ("level", vec![0.0; len])],
        ))
        .unwrap();
        m
    }

    #[test]
    fn a_parcel_crosses_from_one_mesh_to_the_other_and_back() {
        // Out: a bay strip hands on east to a coastal strip that ends at the
        // sea. The coast's west end lies half a metre off the bay's east end,
        // as rounding can leave it: it still takes everything in.
        let (bay, coast) = (
            shared(strip(0.0, 0.1, None, Some(5))),
            shared(strip(1000.5, 0.1, Some(9), None)),
        );
        bay.borrow_mut().add_release(MeshRelease {
            x: 500.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 40,
        });
        let mut region = Region::new();
        let bi = region.add_mesh(bay.clone());
        let ci = region.add_mesh(coast.clone());
        region.set_mesh_edge(bi, 5, ci);
        region.set_mesh_edge(ci, 9, bi);
        region.step_to(30_000.0);
        let bal = region.balance();
        assert!(
            close(bal.released, 1.0) && close(bal.accounted(), 1.0),
            "{bal:?}"
        );
        assert!(
            close(bal.mesh_to_sea, 1.0) && bal.lost_at_join.abs() < 1e-12,
            "{bal:?}"
        );
        assert!(close(coast.borrow().balance().released, 1.0));
        // Back: the current turned, what the coast holds crosses into the bay,
        // whose west end is shore: it stays there.
        let (bay, coast) = (
            shared(strip(0.0, -0.1, None, Some(5))),
            shared(strip(1000.0, -0.1, Some(9), None)),
        );
        coast.borrow_mut().add_release(MeshRelease {
            x: 1500.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 2.0,
            weathering: Weathering::default(),
            parcels: 40,
        });
        let mut region = Region::new();
        let bi = region.add_mesh(bay.clone());
        let ci = region.add_mesh(coast.clone());
        region.set_mesh_edge(bi, 5, ci);
        region.set_mesh_edge(ci, 9, bi);
        region.step_to(30_000.0);
        let bal = region.balance();
        assert!(
            close(bal.released, 2.0) && close(bal.accounted(), 2.0),
            "{bal:?}"
        );
        assert!(
            close(bal.in_water, 2.0) && close(bay.borrow().balance().released, 2.0),
            "{bal:?}"
        );
    }

    fn close(a: f64, b: f64) -> bool {
        (a - b).abs() < 1e-9
    }

    /// A tide by the join: 0.3 m/s at its strongest, turning every two hours.
    fn tide(k: u32) -> f32 {
        [0.0, 0.3, 0.0, -0.3][(k % 4) as usize]
    }

    /// A bay (x 0 to 1000) and a coast (1000 to 2000) meeting at x = 1000,
    /// their other ends land, with the tide: a release in the bay at x = 500
    /// over two hours, 200 parcels of `w`, crosses the join to and fro.
    fn bouncing(keep_gone: bool, w: &Weathering) -> (Region, Shared<MeshTracer>) {
        let bay = shared(strip_with(0.0, &tide, None, Some(5), false));
        let coast = shared(strip_with(1000.0, &tide, Some(9), None, false));
        bay.borrow_mut().add_release(MeshRelease {
            x: 500.0,
            y: 100.0,
            start: 0.0,
            duration: 7200.0,
            mass: 1.0,
            weathering: *w,
            parcels: 200,
        });
        let mut region = Region::new();
        region.keep_gone = keep_gone;
        let bi = region.add_mesh(bay.clone());
        let ci = region.add_mesh(coast);
        region.set_mesh_edge(bi, 5, ci);
        region.set_mesh_edge(ci, 9, bi);
        (region, bay)
    }

    #[test]
    fn a_parcel_that_leaves_for_the_coast_and_comes_back_is_counted_in_once() {
        // #162: the bay's water west of x = 800 is inside its mouth. The tide
        // carries the release (x = 500) out past the join at x = 1000 into
        // the coast and back, again and again: each parcel's mass is counted
        // as come in once, though most cross the mouth many times.
        let (mut region, bay) = bouncing(false, &Weathering::default());
        let inside: Vec<bool> = {
            let b = bay.borrow();
            (0..b.triangle_count())
                .map(|t| b.triangle_centre(t).0 < 800.0)
                .collect()
        };
        bay.borrow_mut().set_inside(inside);
        region.step_to(86_400.0);
        let bal = region.balance();
        assert!(close(bal.released, 1.0), "{bal:?}");
        assert!(close(bal.entered, 1.0), "{bal:?}");
        // The same crossings give each parcel's time scales in the bay (area 0).
        let v = &region.visits()[0];
        assert_eq!(v.parcels, 200);
        assert!(v.left > 150 && v.returned > 100, "{v:?}");
        let r = v.return_coefficient().unwrap();
        assert!(r > 0.2 && r < 1.0, "{r}");
        let res = v.residence_quantile(0.5).unwrap();
        let exp = v.exposure_quantile(0.5).unwrap();
        assert!(exp > res, "{res} {exp}");
    }

    #[test]
    fn parcels_crossing_a_join_to_and_fro_do_not_pile_up_records() {
        // #188: each crossing made a new record in the other mesh and left
        // the old one behind; now only the parcels about are held.
        let w = Weathering::decaying(Some(50_000.0));
        let (mut kept, _) = bouncing(true, &w);
        let (mut region, bay) = bouncing(false, &w);
        let mut most = 0;
        for k in 1..=48 {
            let t = f64::from(k) * 1800.0;
            kept.step_to(t);
            region.step_to(t);
            most = most.max(region.records());
            assert!(region.records() <= 200, "{t}: {}", region.records());
            // Letting go changes nothing: the same run, the same books.
            assert_eq!(region.balance(), kept.balance(), "{t}");
            // The mass balance closes on every reading, and once all is
            // released (two hours in), on the same total.
            let bal = region.balance();
            assert!(close(bal.accounted(), bal.released), "{t}: {bal:?}");
            assert!(t < 7200.0 || close(bal.released, 1.0), "{t}: {bal:?}");
        }
        let bal = region.balance();
        assert!(bal.decayed > 0.5 && bal.in_water > 0.1, "{bal:?}");
        assert!(bal.lost_at_join.abs() < 1e-12, "{bal:?}");
        // They did cross, again and again: what the bay handed on was many
        // times what was released (less what broke down on the way).
        assert!(bay.borrow().balance().handed_on > 2.0, "{bal:?}");
        // Kept, the records grow with every crossing; let go, they stay at
        // the parcels released.
        assert!(kept.records() > 2000, "{}", kept.records());
        assert_eq!(most, 200);
    }

    #[test]
    fn mass_is_conserved_from_the_river_through_the_delta_to_the_bay_and_the_canal() {
        let kept = the_river_through_the_delta_to_the_bay_and_the_canal(true);
        let let_go = the_river_through_the_delta_to_the_bay_and_the_canal(false);
        // Letting go of the parcels that left a reach (#188) changes nothing
        // but the records held: no more than the 400 parcels released.
        for ((a, na), (b, nb)) in kept.iter().zip(&let_go) {
            assert_eq!(a, b);
            assert!(*nb <= 400 && na >= nb, "{na} {nb}");
        }
        assert!(kept[2].1 > let_go[2].1 + 400, "{kept:?} {let_go:?}");
    }

    #[test]
    fn a_river_can_feed_the_far_end_of_a_reversed_tidal_channel() {
        // Like the Dese at Palude di Cona, the model channel is numbered
        // from the lagoon towards the river. The flow is towards x = 0.
        let receiver = shared(network(
            Topology {
                up: vec![0],
                down: vec![1],
                length: vec![1000.0],
                nodes: 2,
                sea: vec![0],
                pools: 0,
                link_pool: vec![],
                link_node: vec![],
            },
            &[-10.0],
            7,
        ));
        let mut region = Region::new();
        let ri = region.add_river(shared(river()));
        let to = region.add_network(receiver.clone(), false);
        region.set_river_end(
            ri,
            RiverEnd::Network {
                to,
                channel: 0,
                at_m: 1000.0,
            },
        );
        region.hand_out(ri, &[(0.0, 1.0, Weathering::decaying(None))]);
        region.step_to(100.0);
        let (elements, fractions) = receiver.borrow().parcels();
        assert_eq!(elements, vec![0]);
        assert!((fractions[0] - 0.9).abs() < 1e-4, "{fractions:?}");
        assert_eq!(region.balance().lost_at_join, 0.0);
    }

    /// The run of `mass_is_conserved_from_the_river_through_the_delta_to_the_bay_and_the_canal`,
    /// keeping the records of the parcels that left a reach or not: each
    /// reading's balance and the records held.
    fn the_river_through_the_delta_to_the_bay_and_the_canal(
        keep_gone: bool,
    ) -> Vec<(RegionBalance, usize)> {
        let mut out = Vec::new();
        let r = shared(river());
        r.borrow_mut().add_release(Release {
            x: 500.0,
            start: 0.0,
            duration: 600.0,
            mass: 1.0,
            weathering: Weathering::decaying(Some(50_000.0)),
            parcels: 400,
        });
        let (d, c, b) = (shared(delta()), shared(canal()), shared(bay(0.1)));
        let mut region = Region::new();
        region.keep_gone = keep_gone;
        let ri = region.add_river(r.clone());
        let di = region.add_network(d.clone(), false);
        let ci = region.add_network(c.clone(), true);
        let bi = region.add_mesh(b.clone());
        region.set_river_end(
            ri,
            RiverEnd::Network {
                to: di,
                channel: 0,
                at_m: 0.0,
            },
        );
        region.set_outlet(di, 0, ci, 0);
        region.set_junction_out(di, 1, bi, 1.0, 100.0);
        region.set_edge(bi, 7, di);
        region.add_crossing_back(bi, di, Entry::Junction(1), 1.0, 100.0);
        for (t, check) in [(3_000.0, false), (9_000.0, false), (40_000.0, true)] {
            region.step_to(t);
            let bal = region.balance();
            assert!(close(bal.released, 1.0), "{bal:?}");
            assert!(close(bal.accounted(), bal.released), "{t}: {bal:?}");
            assert!(bal.lost_at_join.abs() < 1e-12, "{bal:?}");
            if check {
                // It got everywhere: out of the Bay to sea, and down the canal to sea.
                assert!(
                    bal.mesh_to_sea > 0.05 && bal.to_sea > 0.3 && bal.decayed > 0.0,
                    "{bal:?}"
                );
                assert!(close(
                    r.borrow().mass_balance().past_end,
                    d.borrow().balance().released
                ));
            }
            out.push((bal, region.records()));
        }
        assert!(close(region.time(), 40_000.0));
        // The reaches are the maker's to read as well.
        assert!(c.borrow().balance().released > 0.0 && b.borrow().balance().released > 0.0);
        out
    }

    #[test]
    fn what_the_bay_hands_back_enters_the_delta_at_the_nearest_crossing() {
        let (d, b) = (shared(delta()), shared(bay(-0.1)));
        b.borrow_mut().add_release(MeshRelease {
            x: 500.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 2.0,
            weathering: Weathering::default(),
            parcels: 50,
        });
        let mut region = Region::new();
        let di = region.add_network(d.clone(), false);
        let bi = region.add_mesh(b.clone());
        region.set_edge(bi, 7, di);
        // Two crossings; everything crosses at y = 0..200, nearer junction 1's.
        region.add_crossing_back(bi, di, Entry::Junction(3), 0.0, 5_000.0);
        region.add_crossing_back(bi, di, Entry::Junction(1), 0.0, 100.0);
        region.step_to(8_000.0);
        let bal = region.balance();
        assert!(
            close(bal.released, 2.0) && close(bal.accounted(), 2.0),
            "{bal:?}"
        );
        let back = d.borrow().balance();
        assert!(
            close(back.released, b.borrow().balance().handed_on) && back.released > 1.9,
            "{back:?}"
        );
        // In at junction 1, it goes on down channel 1 (channel 2 is the Bay's)
        // and is pumped out at junction 2, with no canal loaded: lost at that join.
        assert!(
            bal.lost_at_join > 0.0 && close(bal.lost_at_join, back.handed_on),
            "{bal:?}"
        );
    }

    #[test]
    fn a_join_with_nowhere_to_go_keeps_its_mass_as_lost_and_counts_it_once() {
        let r = shared(river());
        r.borrow_mut().add_release(Release {
            x: 500.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 100,
        });
        let mut region = Region::new();
        let ri = region.add_river(r.clone());
        region.set_river_end(ri, RiverEnd::Lost);
        region.step_to(20_000.0);
        let bal = region.balance();
        assert!(
            close(bal.lost_at_join, 1.0) && bal.past_end.abs() < 1e-12,
            "{bal:?}"
        );
        assert!(close(bal.accounted(), bal.released), "{bal:?}");
    }

    /// A 1 km channel, 1 m deep, whose outlet can feed another reach.
    /// Negligible settling isolates phase preservation from stochastic settling.
    fn sediment_network(seed: u64) -> NetworkTracer {
        let mut n = network(
            Topology {
                up: vec![0],
                down: vec![1],
                length: vec![1000.0],
                nodes: 2,
                sea: vec![],
                pools: 0,
                link_pool: vec![],
                link_node: vec![],
            },
            &[10.0],
            seed,
        );
        n.set_widths(&[10.0]);
        n.set_settling(1e-20);
        n.load_quality(&file(
            "net",
            1,
            900,
            400,
            1,
            vec![
                ("ssc", vec![100.0; 400]),
                ("bed_mud", vec![1.0; 400]),
                ("erosion", vec![0.0; 400]),
            ],
        ))
        .unwrap();
        n.load_nodes(&file(
            "net",
            1,
            900,
            400,
            2,
            vec![
                ("export", held(&[0.0, 10.0], 400)),
                ("withdrawal", held(&[0.0, 0.0], 400)),
                ("volume", held(&[f32::NAN; 2], 400)),
            ],
        ))
        .unwrap();
        n.set_outlets(&[1]);
        n
    }

    fn half_bound_release(n: &mut NetworkTracer) {
        let share = n.add_bound_release(
            NetRelease {
                at: Place::Channel(0, 10.0),
                start: 0.0,
                duration: 0.0,
                mass: 10.0,
                weathering: Weathering::default(),
                parcels: 40,
            },
            1e4,
        );
        assert_eq!(share, 0.5);
    }

    #[test]
    fn repeated_network_handoffs_preserve_bound_and_dissolved_mass() {
        let a = shared(sediment_network(31));
        let b = shared(sediment_network(32));
        half_bound_release(&mut a.borrow_mut());
        let mut region = Region::new();
        let ai = region.add_network(a.clone(), false);
        let bi = region.add_network(b.clone(), false);
        region.set_outlet(ai, 0, bi, 0);
        region.set_outlet(bi, 0, ai, 0);
        for k in 1..=20 {
            region.step_to(f64::from(k) * 600.0);
            let bal = region.balance();
            assert!(
                close(bal.released, 10.0) && close(bal.accounted(), 10.0),
                "{bal:?}"
            );
            assert!(bal.transport_complete(), "{bal:?}");
            assert!(close(region.in_water_part(Part::Carrier), 10.0));
            assert!(close(region.in_water_part(Part::Dissolved), 5.0));
            assert!(region.records() <= 40);
        }
        assert!(a.borrow().balance().handed_on > 30.0);
        assert!(b.borrow().balance().handed_on > 30.0);
    }

    #[test]
    fn unsupported_bound_material_is_censored_once_at_the_mesh_join() {
        let n = shared(sediment_network(33));
        n.borrow_mut().set_cuts(&[(0, 0.5, true)]);
        half_bound_release(&mut n.borrow_mut());
        let m = shared(bay(0.1));
        let mut region = Region::new();
        let ni = region.add_network(n, false);
        let mi = region.add_mesh(m.clone());
        region.set_cut_out(ni, 0, mi, 0.1, 100.0);
        for end in [2000.0, 20_000.0] {
            region.step_to(end);
            let bal = region.balance();
            assert!(
                close(bal.released, 10.0) && close(bal.accounted(), 10.0),
                "{bal:?}"
            );
            assert!(close(bal.unsupported_at_join, 5.0), "{bal:?}");
            assert_eq!(bal.lost_at_join, 0.0);
            assert!(!bal.transport_complete());
            assert!(close(m.borrow().balance().released, 5.0));
        }
    }

    #[test]
    fn missing_receiver_sediment_inputs_are_censored_without_relabelling() {
        let a = shared(sediment_network(34));
        let b = shared(canal());
        half_bound_release(&mut a.borrow_mut());
        let mut region = Region::new();
        let ai = region.add_network(a, false);
        let bi = region.add_network(b.clone(), false);
        region.set_outlet(ai, 0, bi, 0);
        region.step_to(5000.0);
        let bal = region.balance();
        assert!(
            close(bal.released, 10.0) && close(bal.accounted(), 10.0),
            "{bal:?}"
        );
        assert!(close(bal.unsupported_at_join, 5.0), "{bal:?}");
        assert_eq!(bal.lost_at_join, 0.0);
        assert!(!bal.transport_complete());
        assert!(close(b.borrow().balance().released, 5.0));
    }

    #[test]
    fn one_river_hands_on_part_way_along_another() {
        let (trib, main) = (shared(river()), shared(river()));
        trib.borrow_mut().add_release(Release {
            x: 0.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 100,
        });
        let mut region = Region::new();
        let ti = region.add_river(trib.clone());
        let mi = region.add_river(main.clone());
        region.set_river_end(
            ti,
            RiverEnd::River {
                to: mi,
                at_m: 2_500.0,
            },
        );
        region.step_to(6_000.0);
        let bal = region.balance();
        assert!(
            close(bal.released, 1.0) && close(bal.accounted(), 1.0),
            "{bal:?}"
        );
        let m = main.borrow().mass_balance();
        assert!(close(m.released, trib.borrow().mass_balance().past_end) && m.released > 0.5);
        // Released 2.5 km along, at 1 m/s nothing has reached the main river's end yet.
        assert!(m.past_end < 1e-12, "{m:?}");
        let _ = mi;
    }

    #[test]
    fn a_river_divides_by_its_measured_share() {
        let (up, a, b) = (shared(river()), shared(river()), shared(river()));
        up.borrow_mut().add_release(Release {
            x: 0.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 100,
        });
        let mut region = Region::new();
        let ui = region.add_river(up.clone());
        let ai = region.add_river(a.clone());
        let bi = region.add_river(b.clone());
        region.set_river_end(
            ui,
            RiverEnd::Split {
                a: ai,
                a_at_m: 0.0,
                b: bi,
                b_at_m: 0.0,
                share_a: 0.65,
            },
        );
        region.step_to(6_000.0);
        let bal = region.balance();
        assert!(close(bal.accounted(), 1.0), "{bal:?}");
        let passed = up.borrow().mass_balance().past_end;
        let (ma, mb) = (a.borrow().mass_balance(), b.borrow().mass_balance());
        assert!(passed > 0.5, "{passed}");
        assert!(
            close(ma.released, 0.65 * passed) && close(mb.released, 0.35 * passed),
            "{ma:?} {mb:?}"
        );
    }

    /// The parcels on a mesh in the water now: their x.
    fn xs_in_water(m: &Shared<MeshTracer>) -> Vec<f64> {
        m.borrow()
            .parcel_states()
            .iter()
            .filter(|s| s.2 == -1)
            .map(|s| s.0)
            .collect()
    }

    #[allow(clippy::cast_precision_loss)]
    fn mean(v: &[f64]) -> f64 {
        v.iter().sum::<f64>() / v.len() as f64
    }

    /// When most of a forward cloud on mesh `m` is within `within` m of x =
    /// `at`, stepping `region` on in exchanges until `until`.
    fn peak_at(
        region: &mut Region,
        m: &Shared<MeshTracer>,
        at: f64,
        within: f64,
        until: f64,
    ) -> f64 {
        let (mut best, mut when) = (0, f64::NAN);
        while region.time() < until {
            region.step_to(region.time() + EXCHANGE_S);
            let n = xs_in_water(m)
                .iter()
                .filter(|x| (*x - at).abs() < within)
                .count();
            if n > best {
                (best, when) = (n, region.time());
            }
        }
        when
    }

    #[test]
    fn a_cloud_traced_back_from_a_station_finds_its_release_point_and_time() {
        // Round trip (#196): released at x = 200 m at 1 h in a 0.1 m/s current
        // with K 2 m²/s, the cloud passes a station at x = 600 m about 4,000 s
        // later. Traced back from the station when it was there, to the
        // release's time, the water is about the release point, spread as the
        // cloud was (√(2 K t), 126 m), and the shares add up to the whole.
        let k = 2.0;
        let fwd = shared(strip(0.0, 0.1, None, None));
        fwd.borrow_mut().set_node_diffusivity(vec![k; 33]);
        fwd.borrow_mut().add_release(MeshRelease {
            x: 200.0,
            y: 100.0,
            start: 3600.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 2000,
        });
        let mut region = Region::new();
        region.add_mesh(fwd.clone());
        let seen = peak_at(&mut region, &fwd, 600.0, 50.0, 3600.0 + 8000.0);
        assert!((seen - 7600.0).abs() <= EXCHANGE_S, "seen at {seen}");
        let back = shared(strip(0.0, 0.1, None, None));
        back.borrow_mut().set_node_diffusivity(vec![k; 33]);
        back.borrow_mut().set_time(seen);
        back.borrow_mut().add_release(MeshRelease {
            x: 600.0,
            y: 100.0,
            start: seen,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 2000,
        });
        let mut region = Region::new();
        region.add_mesh(back.clone());
        region.step_back_to(3600.0);
        let xs = xs_in_water(&back);
        let centre = mean(&xs);
        let spread = mean(&xs.iter().map(|x| (x - centre).powi(2)).collect::<Vec<_>>()).sqrt();
        let expected = (2.0 * k * (seen - 3600.0)).sqrt();
        assert!((centre - 200.0).abs() < 30.0, "came from about {centre}");
        assert!(
            (spread / expected - 1.0).abs() < 0.15,
            "spread {spread} against {expected}"
        );
        let total = region.mass_in_water_back()
            + region.came_from().iter().map(|c| c.1.mass).sum::<f64>()
            + region.balance().lost_at_join;
        assert!(close(total, 1.0), "the shares add up to {total}");
    }

    /// The Delta of `delta`, with a river of 40 m³/s coming in at junction 0
    /// and no canal: what the pumps take leaves the model.
    fn river_into_the_delta() -> NetworkTracer {
        let mut d = network(
            Topology {
                up: vec![0, 1, 1],
                down: vec![1, 2, 3],
                length: vec![1000.0; 3],
                nodes: 4,
                sea: vec![],
                pools: 0,
                link_pool: vec![],
                link_node: vec![],
            },
            &[40.0, 30.0, 10.0],
            5,
        );
        d.load_nodes(&file(
            "net",
            1,
            900,
            400,
            4,
            vec![
                ("inflow", held(&[40.0, 0.0, 0.0, 0.0], 400)),
                ("export", held(&[0.0, 0.0, 30.0, 0.0], 400)),
                ("withdrawal", held(&[0.0; 4], 400)),
                ("volume", held(&[f32::NAN; 4], 400)),
            ],
        ))
        .unwrap();
        d.set_handoff(&[2]);
        d
    }

    #[test]
    fn water_in_the_bay_is_traced_back_through_the_delta_to_its_river() {
        // A river (40 m³/s) comes into the Delta at junction 0; a quarter of
        // it runs into the Bay at junction 1, the rest to the pumps. Released
        // at the river's inflow at 600 s, the water is in the Bay 500 m out
        // about 5,850 s; traced back from there, all of it came in by the
        // river, about when it was released.
        let make = |d: NetworkTracer| {
            let (d, b) = (shared(d), shared(bay(0.1)));
            let mut region = Region::new();
            let di = region.add_network(d.clone(), false);
            let bi = region.add_mesh(b.clone());
            region.set_junction_out(di, 1, bi, 1.0, 100.0);
            region.set_edge(bi, 7, di);
            region.add_crossing_back(bi, di, Entry::Junction(1), 1.0, 100.0);
            (region, d, b)
        };
        let mut d = river_into_the_delta();
        d.add_release(NetRelease {
            at: Place::Channel(0, 0.0),
            start: 600.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 400,
        });
        let (mut region, _, b) = make(d);
        let seen = peak_at(&mut region, &b, 500.0, 15.0, 9000.0);
        assert!((seen - 5850.0).abs() <= EXCHANGE_S, "seen at {seen}");
        let (mut region, d, b) = make(river_into_the_delta());
        d.borrow_mut().set_time(seen);
        b.borrow_mut().set_time(seen);
        b.borrow_mut().add_release(MeshRelease {
            x: 500.0,
            y: 100.0,
            start: seen,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 400,
        });
        region.step_back_to(0.0);
        let came = region.came_from();
        let from_river: Vec<f64> = came
            .iter()
            .filter(|(r, a)| *r == Reach::Network(0) && a.source == Source::Inflow(0))
            .map(|(_, a)| a.t)
            .collect();
        let total = region.mass_in_water_back()
            + came.iter().map(|c| c.1.mass).sum::<f64>()
            + region.balance().lost_at_join;
        assert!(close(total, 1.0), "the shares add up to {total}");
        assert_eq!(from_river.len(), 400, "{came:?}");
        let when = mean(&from_river);
        assert!((when - 600.0).abs() < 2.0 * EXCHANGE_S, "came in at {when}");
    }
}
