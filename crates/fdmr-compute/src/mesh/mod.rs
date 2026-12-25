//! Tracking on a 2D triangular mesh (docs/format.md, 2D reaches;
//! specification 7.3 and 8.1).
//!
//! A mesh reach publishes, at its nodes, depth-averaged velocity `u`, `v`
//! (m/s, east and north) and water level `level` (m, on the same datum as the
//! still-water `depth`). Within a triangle every field is linear (barycentric
//! interpolation); between published steps, linear in time.
//!
//! A parcel moves by the random-walk form of the depth-averaged
//! advection-diffusion equation for a horizontal diffusivity K:
//!
//! dX = (u + ∇K + K ∇H / H) dt + √(2K) dW
//!
//! where H is the total water depth. The ∇K + K ∇H / H term, ∇(K H) / H, is
//! what keeps parcels from collecting in shallow water or where K is low,
//! where a plain random walk would leave them (the well-mixed condition:
//! Dimou and Adams 1993, Estuarine, Coastal and Shelf Science 37:99-110,
//! ref:dimou1993; Visser 1997, Marine Ecology Progress Series 158:275-281,
//! ref:visser1997). K is one value everywhere, or one per node, linear within
//! each triangle (`set_node_diffusivity`). The flow part is taken with a midpoint (second-order
//! Runge-Kutta) step.
//!
//! A move is followed in a straight line through the triangles it crosses.
//! A land edge reflects it; an open-sea edge takes the parcel out of the
//! system; a handoff edge passes it to another reach, with where it crossed.
//! Where the water is too shallow to move (a drying mudflat) a parcel waits.

use fdmr_format::{FieldFile, FormatError};
use fdmr_math::fate::{self, Part, Weathering};
use fdmr_math::{parcel, rng::Rng};

use crate::particles::{FlowParticles, NetFlow};
use crate::{series::Series, MAX_DT};

mod adaptive;
mod geometry;
mod storage;
mod transport;
pub use adaptive::AdvectionDiagnostics;
use geometry::{edge, key, random_in_triangle, tri_gradient, Grid};
pub use geometry::{MeshTopology, Side};
pub use storage::StorageUnit;

/// Water shallower than this, m, does not move parcels (dry or drying).
pub const MIN_DEPTH: f64 = 0.1;

/// Where a parcel is: in a triangle at a point, or gone.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum MeshPlace {
    In(usize, f64, f64),
    Gone(MeshFate),
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum MeshFate {
    ToSea,
    /// Crossed a handoff edge, at (x, y) on it, at time t.
    Handoff {
        id: u32,
        x: f64,
        y: f64,
        t: f64,
    },
}

/// Where a move first met the land: the triangle, the point on its edge,
/// and the land edge's nodes.
#[derive(Debug, Clone, Copy)]
pub(super) struct ShoreHit {
    pub(super) t: usize,
    pub(super) x: f64,
    pub(super) y: f64,
    pub(super) a: usize,
    pub(super) b: usize,
}

/// What moves a floating parcel besides the current (issue #114), at the
/// nodes at one moment: the wind at 10 m and the waves' surface Stokes drift, m/s.
struct Drift {
    wind_u: Vec<f64>,
    wind_v: Vec<f64>,
    stokes_u: Vec<f64>,
    stokes_v: Vec<f64>,
}

/// The waves' surface Stokes drift through time, the same over the nodes it
/// reaches (`set_stokes`).
#[derive(Default)]
struct Stokes {
    t: Vec<f64>,
    u: Vec<f64>,
    v: Vec<f64>,
    nodes: Vec<bool>,
}

/// Which of the mesh's currents over the depth a parcel moves in (docs/format.md,
/// a mesh reach's `views`, issue #111): the depth mean (the day file's `u`,
/// `v`), or the surface or near-bed view where the reach publishes them and
/// they cover the time; past them, the depth mean.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum View {
    #[default]
    Mean,
    Surface,
    Bed,
}

impl View {
    /// The view a substance moves in unless told otherwise: what floats in the
    /// surface view, the rest in the depth mean.
    #[must_use]
    pub fn of(w: &Weathering) -> Self {
        if w.floats {
            Self::Surface
        } else {
            Self::Mean
        }
    }

    /// The layer of the views file it is (surface first), or None for the depth mean.
    fn layer(self) -> Option<usize> {
        match self {
            Self::Mean => None,
            Self::Surface => Some(0),
            Self::Bed => Some(1),
        }
    }
}

#[derive(Debug, Clone, Copy)]
pub struct MeshRelease {
    pub x: f64,
    pub y: f64,
    pub start: f64,
    /// s; 0 releases everything at once.
    pub duration: f64,
    pub mass: f64,
    /// Its breakdown, evaporation and companions (`fdmr_math::fate`).
    pub weathering: Weathering,
    pub parcels: usize,
}

#[derive(Debug, Clone, Copy)]
struct Parcel {
    place: MeshPlace,
    mass: f64,
    born: f64,
    weathering: Weathering,
    /// Counted in the balance's `released` yet.
    counted: bool,
    /// The currents it moves in.
    view: View,
    /// Exchanges vertically across Surface / Mean / Bed views by turbulent mixing `ε_v` = 0.067 H u* (ref:fischer1979).
    vertical_mix: bool,
    /// When it left the mesh (to sea or handed on), s; NaN while it is in the water.
    left: f64,
    /// Stranded on a shore of this bank type (a floating substance, #114).
    ashore: Option<u8>,
    /// The share of the wind it moves with, drawn from its substance's range.
    windage: f32,
    /// Where and when it first stranded (x, y, t), if it has.
    first_ashore: Option<(f64, f64, f64)>,
    /// In this unit of storage beside the mesh (#134), at its mouth.
    stored: Option<u16>,
}

/// [released, in the water, out to sea, handed on, broken down], kg.
#[derive(Debug, Clone, Copy, Default, PartialEq)]
pub struct MeshBalance {
    pub released: f64,
    pub in_water: f64,
    pub to_sea: f64,
    pub handed_on: f64,
    pub decayed: f64,
    /// Evaporated (an oil).
    pub to_air: f64,
    /// Of `in_water`, what floats (an oil's slick).
    pub afloat: f64,
    /// Stranded on the mesh's shores, by bank type (#114).
    pub ashore: [f64; fdmr_math::fate::BANK_TYPES],
    /// In the water inside the mouth now (`set_inside`; #114: in the Bay).
    pub inside: f64,
    /// That has come inside the mouth since it was released, each parcel's
    /// mass counted once, when it first did: in this reach or any other
    /// before it (its `Weathering::visits`, #162), so a parcel that leaves
    /// for another reach and comes back is not counted again.
    pub entered: f64,
    /// Skimmed off the surface (`set_skim`).
    pub recovered: f64,
}

/// Fields at the nodes at one moment.
struct Now {
    u: Vec<f64>,
    v: Vec<f64>,
    /// Total depth, m.
    h: Vec<f64>,
    /// Divergence-free added depth transport (m²/s), constant per triangle.
    transport: Option<Vec<[f64; 2]>>,
}

/// The flow at a point: velocity, total depth and its gradient.
struct Sample {
    u: f64,
    v: f64,
    h: f64,
    hx: f64,
    hy: f64,
}

/// Parcels and flow particles moving on a mesh reach.
pub struct MeshTracer {
    topo: MeshTopology,
    sides: Vec<[Side; 3]>,
    /// Twice each triangle's area, m².
    area2: Vec<f64>,
    grid: Grid,
    fields: Series,
    /// A tidally filtered copy of the fields, which the flow particles move on
    /// in net-flow mode; built by `set_net_flow`.
    net: NetFlow<Series>,
    /// Water-quality fields at the nodes (`<day>.quality.fdf`), loaded to be shown.
    quality: Series,
    /// The same per layer (`<day>.layers.fdf`), each layer its own field
    /// (`series::layer_name`), loaded to be shown.
    layered: Series,
    /// The currents in views over the depth (`<day>.views.fdf`), each view's
    /// `u` and `v` a field of its own (`series::layer_name`), surface first.
    views: Series,
    /// The view the flow particles move in.
    particle_view: View,
    /// The wind at 10 m (`<day>.wind.fdf`: `wind_u`, `wind_v` at the nodes), for windage.
    wind: Series,
    stokes: Stokes,
    /// The bank type of each land edge that has one, by its sorted node pair (`set_shores`).
    shores: std::collections::HashMap<(usize, usize), u8>,
    /// The areas each triangle lies in (`fdmr_math::visits`), as a bit mask:
    /// bit 0 inside the mouth (`set_inside`), the others `set_areas`; empty for none.
    areas: Vec<u8>,
    diffusivity: f64,
    /// K at each node, m²/s, where it varies over the mesh (`set_node_diffusivity`).
    node_k: Option<Vec<f64>>,
    /// Research-only deterministic refinement; the production default is legacy.
    advection_tolerance: Option<f64>,
    advection_diagnostics: AdvectionDiagnostics,
    time: f64,
    rng: Rng,
    parcels: Vec<Parcel>,
    /// Where and when each parcel whose record was let go (`forget_gone`)
    /// first stranded, with its mass when it left: (x, y, t, kg).
    left_strandings: Vec<(f64, f64, f64, f64)>,
    /// The visits of each parcel out to sea whose record was let go
    /// (`forget_gone`) and that had been in an area.
    left_visits: Vec<fdmr_math::visits::Visits>,
    /// The flow particles: each one's place, age and life, s (`crate::PARTICLE_LIFE_S`).
    flow: FlowParticles<MeshPlace>,
    /// Flow particles that crossed a handoff edge: (handoff id, x, y).
    handed_particles: Vec<(u32, f64, f64)>,
    balance: MeshBalance,
    /// Crossed a handoff edge: where, with mass and weathering.
    handed: Vec<(MeshFate, f64, Weathering)>,
    /// What the concentrations are of (`set_shown`).
    shown: Part,
    /// Skimming of what floats, 1/s (`set_skim`).
    skim: f64,
    /// Parcels traced back out by the open sea (`step_back_to`, #196), not
    /// yet taken (`take_came_from`).
    came_from: Vec<crate::backtrace::Arrival>,
    /// Tidal marsh and flats beside the mesh (`set_storage`, #134).
    storage: Vec<StorageUnit>,
}

impl MeshTracer {
    /// `diffusivity`, m²/s, is the horizontal diffusivity K everywhere.
    ///
    /// # Panics
    /// If a triangle is not counter-clockwise (or is degenerate).
    #[must_use]
    pub fn new(topo: MeshTopology, start_time: f64, seed: u64, diffusivity: f64) -> Self {
        use std::collections::HashMap;
        let mut owner: HashMap<(usize, usize), (usize, usize)> = HashMap::new();
        let mut sides = vec![[Side::Land; 3]; topo.tri.len()];
        for (i, t) in topo.tri.iter().enumerate() {
            for e in 0..3 {
                let (a, b) = edge(t, e);
                if let Some((j, f)) = owner.remove(&key(a, b)) {
                    sides[i][e] = Side::Tri(j);
                    sides[j][f] = Side::Tri(i);
                } else {
                    owner.insert(key(a, b), (i, e));
                }
            }
        }
        for &(a, b) in &topo.open {
            if let Some(&(i, e)) = owner.get(&key(a, b)) {
                sides[i][e] = Side::Sea;
            }
        }
        for &(a, b, id) in &topo.handoff {
            if let Some(&(i, e)) = owner.get(&key(a, b)) {
                sides[i][e] = Side::Handoff(id);
            }
        }
        let area2: Vec<f64> = topo
            .tri
            .iter()
            .map(|t| {
                let a2 = (topo.x[t[1]] - topo.x[t[0]]) * (topo.y[t[2]] - topo.y[t[0]])
                    - (topo.x[t[2]] - topo.x[t[0]]) * (topo.y[t[1]] - topo.y[t[0]]);
                assert!(a2 > 0.0, "triangles must be counter-clockwise");
                a2
            })
            .collect();
        let grid = Grid::new(&topo);
        Self {
            topo,
            sides,
            area2,
            grid,
            fields: Series::default(),
            net: NetFlow::default(),
            quality: Series::default(),
            layered: Series::default(),
            views: Series::default(),
            particle_view: View::Mean,
            wind: Series::default(),
            stokes: Stokes::default(),
            shores: std::collections::HashMap::new(),
            areas: Vec::new(),
            diffusivity,
            node_k: None,
            advection_tolerance: None,
            advection_diagnostics: AdvectionDiagnostics::default(),
            time: start_time,
            rng: Rng::new(seed),
            parcels: Vec::new(),
            left_strandings: Vec::new(),
            left_visits: Vec::new(),
            flow: FlowParticles::default(),
            handed_particles: Vec::new(),
            balance: MeshBalance::default(),
            handed: Vec::new(),
            shown: Part::Carrier,
            skim: 0.0,
            came_from: Vec::new(),
            storage: Vec::new(),
        }
    }

    /// Load one day's file (`u`, `v`, `level` at the nodes).
    ///
    /// # Errors
    /// If the file is not a field file for this mesh.
    pub fn load_day(&mut self, bytes: &[u8]) -> Result<(), FormatError> {
        let f = FieldFile::read_from(&mut &bytes[..])?;
        transport::validate(&f, &self.topo, &self.fields)?;
        self.fields
            .insert_checked(f, &["u", "v", "level"], self.topo.x.len())?;
        self.net.invalidate();
        Ok(())
    }

    /// Let go of the day files that end at or before `t`, s (#182): the water
    /// quality's, layers', views' and wind's always, the flow's where `flow`
    /// (not where what is shown needs every day held: net flow, or the level
    /// less its mean).
    pub fn forget_before(&mut self, t: f64, flow: bool) {
        if flow && self.fields.forget_before(t) {
            self.net.invalidate();
        }
        for s in [
            &mut self.quality,
            &mut self.layered,
            &mut self.views,
            &mut self.wind,
        ] {
            s.forget_before(t);
        }
    }

    #[must_use]
    pub fn time(&self) -> f64 {
        self.time
    }

    #[must_use]
    pub fn balance(&self) -> MeshBalance {
        let mut b = self.balance;
        let held = |p: &&Parcel| p.born <= self.time && matches!(p.place, MeshPlace::In(..));
        b.in_water = self
            .parcels
            .iter()
            .filter(held)
            .filter(|p| p.ashore.is_none())
            .map(|p| p.mass)
            .sum();
        b.afloat = self
            .parcels
            .iter()
            .filter(held)
            .filter(|p| p.weathering.floats && p.ashore.is_none())
            .map(|p| p.mass)
            .sum();
        b.inside = self
            .parcels
            .iter()
            .filter(held)
            .filter(|p| p.ashore.is_none() && self.in_mouth(p.place))
            .map(|p| p.mass)
            .sum();
        b.ashore = [0.0; fdmr_math::fate::BANK_TYPES];
        for p in self.parcels.iter().filter(held) {
            if let Some(ty) = p.ashore {
                b.ashore[usize::from(ty)] += p.mass;
            }
        }
        b
    }

    /// The water at (x, y) at `t`, for working out a release's rates: its
    /// depth-averaged speed, m/s, its depth, m, and its temperature, °C, and
    /// salinity where the quality fields are loaded. NaN for what is not known.
    #[must_use]
    pub fn water_at(&self, x: f64, y: f64, t: f64) -> [f64; 4] {
        let mut out = [f64::NAN; 4];
        let Some(tri) = self.locate(x, y) else {
            return out;
        };
        if let Some(now) = self.conditions(t) {
            let s = self.sample(&now, tri, x, y);
            out[0] = s.u.hypot(s.v);
            out[1] = s.h;
        }
        let n = self.topo.tri[tri];
        let l = self.bary(tri, x, y);
        for (k, name) in [(2, "temperature"), (3, "salinity")] {
            if let Some(v) = self.quality.at(t, name) {
                out[k] = l[0] * v[n[0]] + l[1] * v[n[1]] + l[2] * v[n[2]];
            }
        }
        out
    }

    /// How much of `part` is in the water now (kg, or a count): each
    /// parcel's carrier times its share (`Weathering::share`).
    #[must_use]
    pub fn in_water_part(&self, part: Part) -> f64 {
        self.parcels
            .iter()
            .filter(|p| p.born <= self.time && matches!(p.place, MeshPlace::In(..)))
            .map(|p| p.mass * p.weathering.share(part, self.time))
            .sum()
    }

    /// Skimming of what floats, 1/s, until set again (`fdmr_math::fate::skim_rate`).
    pub fn set_skim(&mut self, rate: f64) {
        self.skim = if rate.is_finite() { rate.max(0.0) } else { 0.0 };
    }

    /// The depth-averaged speed at a parcel's place, m/s (0 where it is gone).
    /// The water a parcel is in now (#137): `water_here` where any parcel's
    /// rates follow the water (`along`), and the wind where an oil that
    /// forms an emulsion floats.
    fn water_of(
        &self,
        now: &Now,
        p: &Parcel,
        along: Option<&[Option<Vec<f64>>; 3]>,
        drift: Option<&Drift>,
    ) -> fate::Water {
        let mut water = along.map_or(fate::Water::UNKNOWN, |q| self.water_here(now, p.place, q));
        if let (Some(_), Some(d), MeshPlace::In(tri, x, y)) =
            (p.weathering.emulsion, drift, p.place)
        {
            let n = self.topo.tri[tri];
            let l = self.bary(tri, x, y);
            let at = |v: &[f64]| l[0] * v[n[0]] + l[1] * v[n[1]] + l[2] * v[n[2]];
            water.wind = at(&d.wind_u).hypot(at(&d.wind_v));
        }
        water
    }

    /// The water where a parcel is now, for the rates along its path
    /// (#137): its depth and speed, and the temperature, salinity and
    /// suspended sediment of `q` (each node's, now) at its place in its
    /// triangle. NaN for what is not known.
    fn water_here(&self, now: &Now, place: MeshPlace, q: &[Option<Vec<f64>>; 3]) -> fate::Water {
        let MeshPlace::In(tri, x, y) = place else {
            return fate::Water::UNKNOWN;
        };
        let s = self.sample(now, tri, x, y);
        let n = self.topo.tri[tri];
        let l = self.bary(tri, x, y);
        let at = |v: &Option<Vec<f64>>| {
            v.as_ref().map_or(f64::NAN, |v| {
                l[0] * v[n[0]] + l[1] * v[n[1]] + l[2] * v[n[2]]
            })
        };
        fate::Water {
            temperature: at(&q[0]),
            salinity: at(&q[1]),
            ssc: at(&q[2]),
            depth: s.h,
            speed: s.u.hypot(s.v),
            wind: f64::NAN,
            dissolved_oxygen: f64::NAN,
        }
    }

    fn speed_of(&self, now: &Now, place: MeshPlace) -> f64 {
        match place {
            MeshPlace::In(t, x, y) => {
                let s = self.sample(now, t, x, y);
                s.u.hypot(s.v)
            }
            MeshPlace::Gone(_) => 0.0,
        }
    }

    /// Each node's concentration of `part` now, kg/m³ (a count per m³ for
    /// bacteria): the highest of the triangles around it, each the mass in it
    /// over its water. Nothing on a mesh is bound, so `Part::Dissolved` is all of it.
    #[must_use]
    pub fn element_concentration(&self, part: Part) -> Vec<f64> {
        let mut out = vec![0.0; self.topo.x.len()];
        let Some(now) = self.conditions(self.time) else {
            return out;
        };
        let mut mass = vec![0.0; self.topo.tri.len()];
        for p in self.parcels.iter().filter(|p| p.born <= self.time) {
            if let MeshPlace::In(t, ..) = p.place {
                mass[t] += p.mass * p.weathering.share(part, self.time);
            }
        }
        for (t, m) in mass.iter().enumerate() {
            if *m <= 0.0 {
                continue;
            }
            let n = self.topo.tri[t];
            let h = (now.h[n[0]] + now.h[n[1]] + now.h[n[2]]) / 3.0;
            let c = m / (self.area2[t] / 2.0 * h.max(MIN_DEPTH));
            for &k in &n {
                out[k] = f64::max(out[k], c);
            }
        }
        out
    }

    /// Show `part` of what was released: the parcels' concentrations are then of it.
    pub fn set_shown(&mut self, part: Part) {
        self.shown = part;
    }

    /// Add a release at a point, in the view its substance takes (`View::of`).
    /// Returns false (and adds nothing) if the point is not on the mesh.
    pub fn add_release(&mut self, r: MeshRelease) -> bool {
        self.add_release_in(r, View::of(&r.weathering))
    }

    /// Add a release at a point, moving in `view`. Returns false (and adds
    /// nothing) if the point is not on the mesh.
    pub fn add_release_in(&mut self, r: MeshRelease, view: View) -> bool {
        self.add_release_inner(&r, view, false)
    }

    /// Add a dissolved column release distributed across Surface, Mean and Bed
    /// views with vertical turbulent eddy exchange `ε_v` = 0.067 H u* (Fischer et al.
    /// 1979, ref:fischer1979) whenever layered views cover the time. When no
    /// views are loaded, every parcel falls back cleanly to the depth mean.
    pub fn add_release_column(&mut self, r: MeshRelease) -> bool {
        if r.weathering.floats {
            return self.add_release_inner(&r, View::Surface, false);
        }
        self.add_release_inner(&r, View::Mean, true)
    }

    fn add_release_inner(&mut self, r: &MeshRelease, view: View, vertical_mix: bool) -> bool {
        const LAYERS: [View; 3] = [View::Surface, View::Mean, View::Bed];
        let Some(t) = self.locate(r.x, r.y) else {
            return false;
        };
        let n = r.parcels.max(1);
        #[allow(clippy::cast_precision_loss)]
        let each = r.mass / n as f64;
        let [lo, hi] = r.weathering.windage;
        for i in 0..n {
            #[allow(clippy::cast_precision_loss)]
            let born = r.start + r.duration * (i as f64 + 0.5) / n as f64;
            // Each parcel its own windage within the substance's range (as NOAA's GNOME draws it, ref:zelenke2012).
            #[allow(clippy::cast_possible_truncation)]
            let windage = if r.weathering.floats {
                lo + (hi - lo) * self.rng.uniform() as f32
            } else {
                0.0
            };
            let parcel_view = if vertical_mix { LAYERS[i % 3] } else { view };
            self.parcels.push(Parcel {
                place: MeshPlace::In(t, r.x, r.y),
                mass: each,
                born,
                weathering: r.weathering.released_at(born),
                counted: false,
                view: parcel_view,
                vertical_mix,
                left: f64::NAN,
                ashore: None,
                windage,
                first_ashore: None,
                stored: None,
            });
        }
        true
    }

    /// Take in one unbound parcel handed over from another reach, at a point on this mesh.
    /// Meshes have no sediment-bound transport; `Region` censors that unsupported
    /// phase before calling this method, rather than relabelling it dissolved.
    /// Returns false if the point is not on the mesh.
    pub fn take_parcel(
        &mut self,
        x: f64,
        y: f64,
        mass: f64,
        born: f64,
        weathering: Weathering,
    ) -> bool {
        let Some(t) = self.locate(x, y) else {
            return false;
        };
        self.balance.released += mass;
        self.parcels.push(Parcel {
            place: MeshPlace::In(t, x, y),
            mass,
            // It moves from when it crossed (never before now).
            born: born.max(self.time),
            weathering: weathering.released_at(born),
            counted: true,
            view: View::of(&weathering),
            vertical_mix: !weathering.floats,
            left: f64::NAN,
            ashore: None,
            windage: f32::midpoint(weathering.windage[0], weathering.windage[1]),
            first_ashore: None,
            stored: None,
        });
        true
    }

    /// Parcels that crossed a handoff edge since the last call, with their mass.
    pub fn take_handed(&mut self) -> Vec<(MeshFate, f64, Weathering)> {
        std::mem::take(&mut self.handed)
    }

    pub fn clear_releases(&mut self) {
        self.parcels.clear();
        self.left_strandings.clear();
        self.left_visits.clear();
        self.handed.clear();
        self.balance = MeshBalance::default();
    }

    /// Let go of the records of the parcels that have left the mesh, out to
    /// sea or handed on (#188). What each carried is already on the books
    /// (`balance` keeps its totals apart from the records), and where one
    /// first stranded is kept (`strandings`). A region calls this after each
    /// exchange, so that a parcel crossing a join to and fro is held once, in
    /// the reach it is in, and not once for every crossing. The parcels still
    /// here keep their order, and the run is the same as without it.
    pub fn forget_gone(&mut self) {
        let left = &mut self.left_strandings;
        let visits = &mut self.left_visits;
        self.parcels.retain(|p| {
            let gone = matches!(p.place, MeshPlace::Gone(_));
            if gone {
                if let Some((x, y, t)) = p.first_ashore {
                    left.push((x, y, t, p.mass));
                }
                // Out to sea, its visits are final; handed on, they go on in the next reach.
                if matches!(p.place, MeshPlace::Gone(MeshFate::ToSea))
                    && p.weathering.visits.ever != 0
                {
                    visits.push(p.weathering.visits);
                }
            }
            !gone
        });
    }

    /// How many parcel records the mesh holds: those here, those still to
    /// be released, and those that have left and not been let go (`forget_gone`).
    #[must_use]
    pub fn records(&self) -> usize {
        self.parcels.len()
    }

    /// The fields at `t`, or `None` outside the days held: past the end of the
    /// published forecast nothing moves, rather than moving on a frozen tide.
    fn conditions(&self, t: f64) -> Option<Now> {
        self.conditions_in(t, &self.fields)
    }

    /// The horizontal diffusivity K at each node, m²/s, where it varies over
    /// the mesh (Okubo's eddies at each node's own scale plus Elder's shear at
    /// its depth and current), in place of the one value given to `new`.
    ///
    /// # Panics
    /// If `k` does not have one value per node.
    pub fn set_node_diffusivity(&mut self, k: Vec<f64>) {
        assert_eq!(k.len(), self.topo.x.len(), "one diffusivity per node");
        self.node_k = Some(k);
    }

    /// How many nodes the mesh has.
    #[must_use]
    pub fn node_count(&self) -> usize {
        self.topo.x.len()
    }

    /// How many triangles the mesh has.
    #[must_use]
    pub fn triangle_count(&self) -> usize {
        self.topo.tri.len()
    }

    /// Triangle `t`'s centre (x, y), m.
    #[must_use]
    pub fn triangle_centre(&self, t: usize) -> (f64, f64) {
        let [a, b, c] = self.topo.tri[t];
        let (x, y) = (&self.topo.x, &self.topo.y);
        ((x[a] + x[b] + x[c]) / 3.0, (y[a] + y[b] + y[c]) / 3.0)
    }

    /// K and its gradient (∂K/∂x, ∂K/∂y) at a point of triangle `t`: the node
    /// values, linear within the triangle; or the one value everywhere.
    fn diffusivity_at(&self, t: usize, x: f64, y: f64) -> (f64, f64, f64) {
        let Some(k) = &self.node_k else {
            return (self.diffusivity, 0.0, 0.0);
        };
        let l = self.bary(t, x, y);
        let n = self.topo.tri[t];
        let (xs, ys) = (&self.topo.x, &self.topo.y);
        let (kx, ky) = tri_gradient(xs, ys, n, k, self.area2[t]);
        let here = (l[0] * k[n[0]] + l[1] * k[n[1]] + l[2] * k[n[2]]).max(0.0);
        (here, kx, ky)
    }

    /// Show the flow as net flow (`true`: the flow particles move on the
    /// fields with the tides filtered out) or moment by moment (`false`).
    /// Parcels always move with the real, instant flow. The filtered copy is
    /// built on first use and again after more days are loaded.
    pub fn set_net_flow(&mut self, on: bool) {
        let fields = &self.fields;
        self.net.set(on, || fields.tidal_mean());
    }

    /// The conditions the flow particles move in: the real fields, or in
    /// net-flow mode the tidally filtered ones.
    fn particle_conditions(&self, t: f64) -> Option<Now> {
        match self.net.active() {
            Some(net) => self.conditions_in(t, net),
            None => self.conditions_for(t, self.particle_view),
        }
    }

    /// The fields at `t` in a view: the depth mean's, with the view's
    /// currents where the views are loaded and cover `t`.
    fn conditions_for(&self, t: f64, view: View) -> Option<Now> {
        let mut now = self.conditions(t)?;
        if let Some(k) = view.layer() {
            let covered = self.views.start().is_some_and(|a| a <= t)
                && self.views.end().is_some_and(|b| t <= b);
            if covered {
                let name = |f: &str| crate::series::layer_name(f, k);
                if let (Some(u), Some(v)) =
                    (self.views.at(t, &name("u")), self.views.at(t, &name("v")))
                {
                    let nan0 = |x: f64| if x.is_nan() { 0.0 } else { x };
                    now.u = u.into_iter().map(nan0).collect();
                    now.v = v.into_iter().map(nan0).collect();
                }
            }
        }
        Some(now)
    }

    /// Load one day's views file (`<day>.views.fdf`: a 3D field file, its
    /// layers the surface view then the near-bed view, holding `u` and `v`).
    ///
    /// # Errors
    /// If the file is not a node file for this mesh with `u` and `v` in two views.
    pub fn load_views(&mut self, bytes: &[u8]) -> Result<(), FormatError> {
        let f = FieldFile::read_from(&mut &bytes[..])?;
        if f.elements as usize != self.topo.x.len()
            || f.layers != 2
            || f.field("u").is_none()
            || f.field("v").is_none()
        {
            return Err(FormatError::Invalid(
                "views file does not match the mesh".into(),
            ));
        }
        self.views.insert(crate::series::split_layers(&f));
        Ok(())
    }

    /// Load one day's wind file (`<day>.wind.fdf`: `wind_u`, `wind_v`, m/s, at
    /// 10 m at the nodes), for what floats (#114).
    ///
    /// # Errors
    /// If the file is not a node file for this mesh with the wind.
    pub fn load_wind(&mut self, bytes: &[u8]) -> Result<(), FormatError> {
        self.wind
            .load_day(bytes, &["wind_u", "wind_v"], self.topo.x.len())?;

        Ok(())
    }

    /// The waves' surface Stokes drift (m/s, east and north) at times `t`
    /// (ascending), the same at every node flagged in `nodes` (the open
    /// coast's, where the swell is), none elsewhere (#114).
    pub fn set_stokes(&mut self, t: Vec<f64>, u: Vec<f64>, v: Vec<f64>, nodes: Vec<bool>) {
        self.stokes = Stokes { t, u, v, nodes };
    }

    /// The bank type of each typed land edge: node pairs and types (an index
    /// below `BANK_TYPES` into a floating substance's shores).
    pub fn set_shores(&mut self, edges: &[(usize, usize, u8)]) {
        self.shores = edges
            .iter()
            .map(|&(a, b, ty)| ((a.min(b), a.max(b)), ty))
            .collect();
    }

    /// Which triangles lie inside the mouth (#114: the estuary's side of a line
    /// across it), one flag per triangle: the balance then counts what is
    /// inside now and what has come in.
    pub fn set_inside(&mut self, flags: Vec<bool>) {
        self.areas.resize(flags.len().max(self.areas.len()), 0);
        for (a, f) in self.areas.iter_mut().zip(flags) {
            *a = (*a & !1) | u8::from(f);
        }
    }

    /// The areas each triangle lies in besides the mouth's (bit 0, which
    /// this leaves as it is), one bit mask per triangle (`fdmr_math::visits`):
    /// each parcel keeps its residence and exposure time in each (#197).
    pub fn set_areas(&mut self, masks: &[u8]) {
        self.areas.resize(masks.len().max(self.areas.len()), 0);
        for (a, m) in self.areas.iter_mut().zip(masks) {
            *a = (*a & 1) | (m & !1);
        }
    }

    /// The areas a place lies in; none once gone.
    fn areas_at(&self, place: MeshPlace) -> u8 {
        match place {
            MeshPlace::In(t, _, _) => self.areas.get(t).copied().unwrap_or(0),
            MeshPlace::Gone(_) => 0,
        }
    }

    /// Each parcel's visits to the areas, with whether it is still in the
    /// region's water (false once out to sea), for the time scales (#197).
    /// Parcels handed on are left out: they are in the next reach's.
    pub fn visits(&self) -> impl Iterator<Item = (&fdmr_math::visits::Visits, bool)> {
        self.parcels
            .iter()
            .filter(|p| p.born <= self.time)
            .filter_map(|p| match p.place {
                MeshPlace::In(..) => Some((&p.weathering.visits, true)),
                MeshPlace::Gone(MeshFate::ToSea) => Some((&p.weathering.visits, false)),
                MeshPlace::Gone(MeshFate::Handoff { .. }) => None,
            })
            .chain(self.left_visits.iter().map(|v| (v, false)))
    }

    /// A parcel's visits after a step of `dt` s ending at `end` in `place`;
    /// its mass is counted as come in the first time it is inside the mouth.
    fn visit(&mut self, w: &mut Weathering, place: MeshPlace, mass: f64, end: f64, dt: f64) {
        let first = w.visits.at(self.areas_at(place), end, dt);
        if first & 1 != 0 {
            self.balance.entered += mass;
        }
    }

    /// Each parcel that has stranded, where and when it first did, with its
    /// mass now (or when it left the mesh): (x, y, t, kg). Those whose
    /// records were let go (`forget_gone`) first, in the order they were,
    /// then those still held.
    #[must_use]
    pub fn strandings(&self) -> Vec<(f64, f64, f64, f64)> {
        let held = self
            .parcels
            .iter()
            .filter_map(|p| p.first_ashore.map(|(x, y, t)| (x, y, t, p.mass)));
        self.left_strandings.iter().copied().chain(held).collect()
    }

    fn in_mouth(&self, place: MeshPlace) -> bool {
        self.areas_at(place) & 1 != 0
    }

    /// The wind and the waves' drift at the nodes at `t`; zero where either is not known.
    fn drift(&self, t: f64) -> Drift {
        let n = self.topo.x.len();
        let covered =
            self.wind.start().is_some_and(|a| a <= t) && self.wind.end().is_some_and(|b| t <= b);
        let w = |name: &str| {
            covered
                .then(|| self.wind.at(t, name))
                .flatten()
                .map_or_else(
                    || vec![0.0; n],
                    |v| {
                        v.into_iter()
                            .map(|x| if x.is_nan() { 0.0 } else { x })
                            .collect()
                    },
                )
        };
        let (wind_u, wind_v) = (w("wind_u"), w("wind_v"));
        let s = &self.stokes;
        let (su, sv) = if s.t.len() >= 2 && t >= s.t[0] && t <= s.t[s.t.len() - 1] {
            let k = s.t.partition_point(|&x| x <= t).clamp(1, s.t.len() - 1);
            let f = (t - s.t[k - 1]) / (s.t[k] - s.t[k - 1]).max(1e-9);
            (
                s.u[k - 1] + f * (s.u[k] - s.u[k - 1]),
                s.v[k - 1] + f * (s.v[k] - s.v[k - 1]),
            )
        } else {
            (0.0, 0.0)
        };
        let on = |i: usize| s.nodes.get(i).copied().unwrap_or(false);
        Drift {
            wind_u,
            wind_v,
            stokes_u: (0..n).map(|i| if on(i) { su } else { 0.0 }).collect(),
            stokes_v: (0..n).map(|i| if on(i) { sv } else { 0.0 }).collect(),
        }
    }

    /// The view the flow particles move in (in net-flow mode they keep to the
    /// depth mean's tidal mean).
    pub fn set_particle_view(&mut self, view: View) {
        self.particle_view = view;
    }

    /// The last time the views cover, s; None without them.
    #[must_use]
    pub fn views_end(&self) -> Option<f64> {
        self.views.end()
    }

    fn conditions_in(&self, t: f64, fields: &Series) -> Option<Now> {
        if t > fields.end()? {
            return None;
        }
        let u = fields.at(t, "u")?;
        let v = fields.at(t, "v")?;
        let level = fields.at(t, "level")?;
        let h = self
            .topo
            .depth
            .iter()
            .zip(&level)
            .map(|(d, l)| if l.is_nan() { *d } else { d + l })
            .collect();
        let nan0 = |w: Vec<f64>| {
            w.into_iter()
                .map(|x| if x.is_nan() { 0.0 } else { x })
                .collect()
        };
        Some(Now {
            u: nan0(u),
            v: nan0(v),
            h,
            transport: if fields.has("transport_psi_hi") {
                let psi = fields.transport_at(t)?;
                Some(
                    self.topo
                        .tri
                        .iter()
                        .enumerate()
                        .map(|(i, &[a, b, c])| {
                            // Remove the arbitrary streamfunction gauge before forming
                            // gradients; shared-edge differences carry the transport.
                            let (pb, pc) = (psi[b] - psi[a], psi[c] - psi[a]);
                            let (xb, xc) = (
                                self.topo.x[b] - self.topo.x[a],
                                self.topo.x[c] - self.topo.x[a],
                            );
                            let (yb, yc) = (
                                self.topo.y[b] - self.topo.y[a],
                                self.topo.y[c] - self.topo.y[a],
                            );
                            [
                                (xb * pc - xc * pb) / self.area2[i],
                                (yb * pc - yc * pb) / self.area2[i],
                            ]
                        })
                        .collect(),
                )
            } else {
                None
            },
        })
    }

    fn sample(&self, now: &Now, t: usize, x: f64, y: f64) -> Sample {
        self.sample_at(now, t, self.bary(t, x, y))
    }

    /// `sample` at a point of triangle `t` given by its barycentric weights.
    fn sample_at(&self, now: &Now, t: usize, l: [f64; 3]) -> Sample {
        let n = self.topo.tri[t];
        let at = |f: &[f64]| l[0] * f[n[0]] + l[1] * f[n[1]] + l[2] * f[n[2]];
        let h = at(&now.h);
        // The gradient of the linear depth over the triangle.
        let (xs, ys, hs) = (&self.topo.x, &self.topo.y, &now.h);
        let (hx, hy) = tri_gradient(xs, ys, n, hs, self.area2[t]);
        if h < MIN_DEPTH {
            return Sample {
                u: 0.0,
                v: 0.0,
                h,
                hx: 0.0,
                hy: 0.0,
            };
        }
        let (u, v) = if let Some(q) = &now.transport {
            (at(&now.u) + q[t][0] / h, at(&now.v) + q[t][1] / h)
        } else {
            (at(&now.u), at(&now.v))
        };
        Sample { u, v, h, hx, hy }
    }

    /// Parcel step with uniform diffusivity unless the mesh supplies node values.
    fn advance(&mut self, place: MeshPlace, dt: f64, now: &Now, k: f64, time: f64) -> MeshPlace {
        self.advance_floating(place, dt, now, Some(k), time, None, &mut None, None)
    }

    /// `advance`, for a floating parcel moving with `windage` of the wind and
    /// the waves' drift besides the current (`drift`), noting where it first
    /// met the land (`hit`).
    #[allow(clippy::too_many_arguments)]
    fn advance_floating(
        &mut self,
        place: MeshPlace,
        dt: f64,
        now: &Now,
        parcel_k: Option<f64>,
        time: f64,
        drift: Option<(&Drift, f64, bool)>,
        hit: &mut Option<ShoreHit>,
        advection: Option<(f64, f64)>,
    ) -> MeshPlace {
        let extra = |s: &Self, t: usize, x: f64, y: f64| -> (f64, f64) {
            let Some((d, windage, waves)) = drift else {
                return (0.0, 0.0);
            };
            let waves = if waves { 1.0 } else { 0.0 };
            let l = s.bary(t, x, y);
            let n = s.topo.tri[t];
            let at = |f: &[f64]| l[0] * f[n[0]] + l[1] * f[n[1]] + l[2] * f[n[2]];
            (
                windage * at(&d.wind_u) + waves * at(&d.stokes_u),
                windage * at(&d.wind_v) + waves * at(&d.stokes_v),
            )
        };
        let MeshPlace::In(t, x, y) = place else {
            return place;
        };
        let mut s1 = self.sample(now, t, x, y);
        if s1.h < MIN_DEPTH {
            return place;
        }
        let (e1u, e1v) = extra(self, t, x, y);
        s1.u += e1u;
        s1.v += e1v;
        let (mut dx, mut dy) = if let Some(displacement) = advection {
            displacement
        } else {
            let half = self.walk(t, x, y, s1.u * dt / 2.0, s1.v * dt / 2.0, time);
            let (u, v) = match half {
                MeshPlace::In(t2, x2, y2) => {
                    let s2 = self.sample(now, t2, x2, y2);
                    let (e2u, e2v) = extra(self, t2, x2, y2);
                    (s2.u + e2u, s2.v + e2v)
                }
                MeshPlace::Gone(_) => (s1.u, s1.v),
            };
            (u * dt, v * dt)
        };
        // Flow markers follow currents only. A parcel with zero fallback K
        // still needs the mesh's local K, so zero cannot signal a marker.
        if let Some(k) = parcel_k {
            let (k, kx, ky) = if self.node_k.is_some() {
                self.diffusivity_at(t, x, y)
            } else {
                (k, 0.0, 0.0)
            };
            if k > 0.0 {
                let (rx, ry) = parcel::step_2d(k, kx, ky, s1.h, s1.hx, s1.hy, dt, &mut self.rng);
                dx += rx;
                dy += ry;
            }
        }
        self.walk_hit(t, x, y, dx, dy, time, hit)
    }

    /// What a forward step needs besides the depth mean, made once a step
    /// and only where some parcel needs it: the surface and near-bed currents
    /// (#111), and the wind and the waves for what floats (#114).
    fn step_fields(&self, mid: f64) -> (Option<Now>, Option<Now>, Option<Drift>) {
        let live = |f: &dyn Fn(&Parcel) -> bool| {
            self.parcels
                .iter()
                .any(|p| f(p) && matches!(p.place, MeshPlace::In(..)))
        };
        let surface = if live(&|p| p.view == View::Surface) {
            self.conditions_for(mid, View::Surface)
        } else {
            None
        };
        let bed = if live(&|p| p.view == View::Bed) {
            self.conditions_for(mid, View::Bed)
        } else {
            None
        };
        let drift = live(&|p| p.weathering.floats).then(|| self.drift(mid));
        (surface, bed, drift)
    }

    /// Whether what floats, meeting the land at `h`, strands there: with the
    /// share its substance gives the edge's bank type (`set_shores`); its type
    /// and place if it does.
    fn strands(&mut self, w: &Weathering, h: ShoreHit) -> Option<(u8, MeshPlace)> {
        let &ty = self.shores.get(&(h.a.min(h.b), h.a.max(h.b)))?;
        let stick = f64::from(w.shores[usize::from(ty)].stick.clamp(0.0, 1.0));
        (stick > 0.0 && self.rng.uniform() < stick).then_some((ty, MeshPlace::In(h.t, h.x, h.y)))
    }

    /// A parcel after its step, ending at `end` in `place` with `mass`,
    /// stranded (`ashore`) or not: booked out if it left, counted in if it
    /// came inside the mouth for the first time, and where it first stranded kept.
    fn settle(
        &mut self,
        p: &Parcel,
        place: MeshPlace,
        mass: f64,
        ashore: Option<u8>,
        end: f64,
    ) -> Parcel {
        let first_ashore = p.first_ashore.or(match (ashore, place) {
            (Some(_), MeshPlace::In(_, x, y)) => Some((x, y, end)),
            _ => None,
        });
        // Handed on, it keeps the windage it was given: the next reach draws none (#114).
        let w = Weathering {
            windage: [p.windage; 2],
            ..p.weathering
        };
        self.book_exit(place, mass, &w);
        let left = if matches!(place, MeshPlace::Gone(_)) && p.left.is_nan() {
            end
        } else {
            p.left
        };
        Parcel {
            place,
            mass,
            left,
            ashore,
            first_ashore,
            ..*p
        }
    }

    /// A parcel that left the mesh this step, booked out to sea or handed on.
    fn book_exit(&mut self, place: MeshPlace, mass: f64, w: &Weathering) {
        match place {
            MeshPlace::Gone(MeshFate::ToSea) => self.balance.to_sea += mass,
            MeshPlace::Gone(fate @ MeshFate::Handoff { .. }) => {
                self.balance.handed_on += mass;
                self.handed.push((fate, mass, *w));
            }
            MeshPlace::In(..) => {}
        }
    }

    /// Run on to time `t`, in steps of at most a minute.
    #[allow(clippy::too_many_lines)]
    pub fn step_to(&mut self, t: f64) {
        while self.time < t {
            let dt = (t - self.time).min(MAX_DT);
            let Some(now) = self.conditions(self.time + dt / 2.0) else {
                self.time += dt;
                continue;
            };
            let mid = self.time + dt / 2.0;
            let (surface, bed, drift) = self.step_fields(mid);
            let k = self.diffusivity;
            // The water at the nodes, where any parcel's rates follow it (#137).
            let along = self
                .parcels
                .iter()
                .any(|p| matches!(p.place, MeshPlace::In(..)) && p.weathering.laws.any())
                .then(|| ["temperature", "salinity", "ssc"].map(|name| self.quality.at(mid, name)));
            // Storage beside the mesh (#134): what each unit takes in or gives back over the step.
            let ex = if self.storage.is_empty() {
                Vec::new()
            } else {
                self.storage_exchange(self.time, self.time + dt, &now)
            };
            for i in 0..self.parcels.len() {
                let p = self.parcels[i];
                if p.born > self.time + dt || !matches!(p.place, MeshPlace::In(..)) {
                    continue;
                }
                let step = (self.time + dt - p.born.max(self.time)).max(0.0);
                let water = self.water_of(&now, &p, along.as_ref(), drift.as_ref());
                let mut weathering = p.weathering;
                let loss = weathering.advance(p.mass, p.born.max(self.time), step, &water);
                self.balance.decayed += loss.decayed;
                self.balance.to_air += loss.to_air;
                let mut mass = loss.kept;
                if p.weathering.floats {
                    let skimmed = fate::taken(mass, self.skim, step);
                    self.balance.recovered += skimmed;
                    mass -= skimmed;
                }
                let counted = p.counted || {
                    self.balance.released += p.mass;
                    true
                };
                // Stranded on a shore (#114): it stays until the water takes it
                // back, at its bank type's refloat half-life.
                let end = self.time + dt;
                if let Some(ty) = p.ashore {
                    let r = p.weathering.shores[usize::from(ty)].refloat_rate();
                    let back = r > 0.0 && self.rng.uniform() < 1.0 - (-r * step).exp();
                    self.visit(&mut weathering, p.place, mass, end, step);
                    self.parcels[i] = Parcel {
                        mass,
                        weathering,
                        counted,
                        ashore: if back { None } else { Some(ty) },
                        ..p
                    };
                    continue;
                }
                // In a marsh beside the mesh (#134) it waits until the falling tide
                // brings it back out at the mouth; near a filling one's mouth it may go in.
                if !ex.is_empty() {
                    if let Some(u) = p.stored {
                        let stays = self.stays_stored(usize::from(u), &ex, step);
                        self.visit(&mut weathering, p.place, mass, end, step);
                        self.parcels[i] = Parcel {
                            mass,
                            weathering,
                            counted,
                            stored: stays.then_some(u),
                            ..p
                        };
                        continue;
                    }
                    if let Some(u) = self.goes_into_storage(p.place, &ex, step) {
                        let place = self.mouth(u);
                        self.visit(&mut weathering, place, mass, end, step);
                        self.parcels[i] = Parcel {
                            place,
                            mass,
                            weathering,
                            counted,
                            stored: u16::try_from(u).ok(),
                            ..p
                        };
                        continue;
                    }
                }
                // Held by a boom where it was released while the current stays
                // below the boom's speed; once it escapes, free for good.
                if weathering.boom > 0.0 {
                    if weathering.held(self.speed_of(&now, p.place)) {
                        self.visit(&mut weathering, p.place, mass, end, step);
                        self.parcels[i] = Parcel {
                            mass,
                            weathering,
                            counted,
                            ..p
                        };
                        continue;
                    }
                    weathering.boom = 0.0;
                }
                let mut p_view = p.view;
                if p.vertical_mix && (surface.is_some() || bed.is_some()) {
                    if let MeshPlace::In(tri, px, py) = p.place {
                        let s = self.sample(&now, tri, px, py);
                        let h_col = s.h.max(0.5);
                        let u_star = (0.05 * s.u.hypot(s.v)).max(0.005);
                        // Fischer et al. (1979, ref:fischer1979) depth-mean vertical eddy diffusivity ε_v = 0.067 H u*.
                        let kz = (0.067 * h_col * u_star).clamp(1e-4, 0.12);
                        let rate_z = 2.0 * kz / (h_col * h_col);
                        if self.rng.uniform() < 1.0 - (-rate_z * step).exp() {
                            const LAYERS: [View; 3] = [View::Surface, View::Mean, View::Bed];
                            let pick = (self.rng.uniform() * 3.0).floor() as usize;
                            p_view = LAYERS[pick.min(2)];
                        }
                    }
                }
                let here = match p_view {
                    View::Surface => surface.as_ref().unwrap_or(&now),
                    View::Bed => bed.as_ref().unwrap_or(&now),
                    View::Mean => &now,
                };
                let mut hit = None;
                let mut place = match (p.weathering.floats, drift.as_ref()) {
                    (true, Some(d)) => self.advance_floating(
                        p.place,
                        step,
                        here,
                        Some(k),
                        self.time + dt,
                        Some((d, f64::from(p.windage), !p.weathering.leeway)),
                        &mut hit,
                        None,
                    ),
                    (false, _) if p_view == View::Mean && self.advection_tolerance.is_some() => {
                        self.advance_adaptive(p.place, step, here, k, self.time + dt)
                    }
                    _ => self.advance(p.place, step, here, k, self.time + dt),
                };
                // Meeting a typed shore, what floats strands there (#114).
                let ashore = hit.and_then(|h| self.strands(&p.weathering, h));
                if let Some((_, at)) = ashore {
                    place = at;
                }
                let ashore = ashore.map(|(ty, _)| ty);
                self.visit(&mut weathering, place, mass, end, step);
                let p = Parcel {
                    weathering,
                    view: p_view,
                    ..p
                };
                self.parcels[i] = self.settle(&p, place, mass, ashore, end);
                self.parcels[i].weathering = weathering;
                self.parcels[i].counted = counted;
            }
            if self.net.is_on() || self.particle_view != View::Mean {
                if let Some(pnow) = self.particle_conditions(self.time + dt / 2.0) {
                    self.move_particles(dt, &pnow);
                }
            } else {
                self.move_particles(dt, &now);
            }
            self.time += dt;
        }
    }

    /// Run back in time to `t` (< now), in steps of at most a minute: where
    /// the water at each parcel was before (issue #110, the flood's catchment
    /// and the water's age). Each parcel moves on the current reversed; the
    /// random walk keeps its drift terms (∇K and K∇H/H) as they are, for
    /// time reversal of a diffusion flips only the advection: the reversed
    /// process of dX = a dt + √(2K) dW, whose water is well mixed at density
    /// H, has drift −a + (2/H)∇(KH) = −u + ∇K + K∇H/H (Anderson 1982,
    /// ref:anderson1982; the well-mixed condition, Thomson 1987,
    /// ref:thomson1987; backward-time dispersion models, Flesch, Wilson and
    /// Yee 1995, ref:flesch1995). A parcel that leaves by the open sea came
    /// from the sea; by a handoff edge, from that reach. Weathering and the
    /// balance are not kept backward; each parcel's `left` is when it left.
    pub fn step_back_to(&mut self, t: f64) {
        while self.time > t {
            let dt = (self.time - t).min(MAX_DT);
            let mid = self.time - dt / 2.0;
            let reversed = |n: Option<Now>| {
                n.map(|mut n| {
                    n.u.iter_mut().for_each(|x| *x = -*x);
                    n.v.iter_mut().for_each(|x| *x = -*x);
                    if let Some(q) = &mut n.transport {
                        for v in q {
                            v[0] = -v[0];
                            v[1] = -v[1];
                        }
                    }
                    n
                })
            };
            let Some(now) = reversed(self.conditions(mid)) else {
                self.time -= dt;
                continue;
            };
            let in_view = |v: View| {
                self.parcels
                    .iter()
                    .any(|p| p.view == v && matches!(p.place, MeshPlace::In(..)))
            };
            let surface = if in_view(View::Surface) {
                reversed(self.conditions_for(mid, View::Surface))
            } else {
                None
            };
            let bed = if in_view(View::Bed) {
                reversed(self.conditions_for(mid, View::Bed))
            } else {
                None
            };
            let k = self.diffusivity;
            for i in 0..self.parcels.len() {
                let p = self.parcels[i];
                if !matches!(p.place, MeshPlace::In(..)) {
                    continue;
                }
                let here = match p.view {
                    View::Surface => surface.as_ref().unwrap_or(&now),
                    View::Bed => bed.as_ref().unwrap_or(&now),
                    View::Mean => &now,
                };
                let end = self.time - dt;
                let place = self.advance(p.place, dt, here, k, end);
                // Out by the open sea it came from the sea (#196); by a
                // handoff edge, from that reach: handed on, as forward.
                match place {
                    MeshPlace::Gone(MeshFate::ToSea) => {
                        self.came_from.push(crate::backtrace::Arrival {
                            source: crate::backtrace::Source::Sea,
                            t: end,
                            mass: p.mass,
                            tag: p.weathering.visits.tag,
                        });
                    }
                    MeshPlace::Gone(fate @ MeshFate::Handoff { .. }) => {
                        self.handed.push((fate, p.mass, p.weathering));
                    }
                    MeshPlace::In(..) => {}
                }
                let left = if matches!(place, MeshPlace::Gone(_)) {
                    end
                } else {
                    f64::NAN
                };
                // Shown from now on, wherever it was released.
                let born = p.born.min(end);
                self.parcels[i] = Parcel {
                    place,
                    born,
                    left,
                    ..p
                };
            }
            self.time -= dt;
        }
    }

    /// Parcels traced back out by the open sea since the last call (#196).
    pub fn take_came_from(&mut self) -> Vec<crate::backtrace::Arrival> {
        std::mem::take(&mut self.came_from)
    }

    /// The mass of the parcels in the water, whenever released, kg.
    #[must_use]
    pub fn mass_in_water(&self) -> f64 {
        self.parcels
            .iter()
            .filter(|p| matches!(p.place, MeshPlace::In(..)))
            .map(|p| p.mass)
            .sum()
    }

    /// Each parcel held, in the order released or taken in: where it is (x,
    /// y; NaN once gone), what became of it (-1 in the water, 0 out to sea,
    /// 1 + id handed on by that handoff), and when it left (NaN while in the
    /// water). A parcel that has left is held until `forget_gone` lets go of
    /// it (#188): a mesh run alone (as the exchange measures run it) never
    /// does, so there the i-th state is always the i-th parcel added; in a
    /// region, which lets go after each exchange, only those in the water
    /// (and still to be released) are held.
    #[must_use]
    pub fn parcel_states(&self) -> Vec<(f64, f64, i64, f64)> {
        self.parcels
            .iter()
            .map(|p| match p.place {
                MeshPlace::In(_, x, y) => (x, y, -1, f64::NAN),
                MeshPlace::Gone(MeshFate::ToSea) => (f64::NAN, f64::NAN, 0, p.left),
                MeshPlace::Gone(MeshFate::Handoff { id, .. }) => {
                    (f64::NAN, f64::NAN, 1 + i64::from(id), p.left)
                }
            })
            .collect()
    }

    /// Each parcel's visits to the areas (`fdmr_math::visits`), in the order
    /// of `parcel_states`.
    #[must_use]
    pub fn parcel_visits(&self) -> Vec<fdmr_math::visits::Visits> {
        self.parcels.iter().map(|p| p.weathering.visits).collect()
    }

    /// Set the clock (no parcel moves): to start a backward run from a later time.
    pub fn set_time(&mut self, t: f64) {
        self.time = t;
    }

    /// Move the flow particles `dt` s at the current time without advancing it.
    pub fn drift_frozen(&mut self, dt: f64) {
        crate::particles::in_steps(dt, |step| {
            if let Some(now) = self.particle_conditions(self.time) {
                self.move_particles(step, &now);
            }
        });
    }

    fn move_particles(&mut self, dt: f64, now: &Now) {
        let time = self.time;
        for i in 0..self.flow.len() {
            let old = self.flow.age(i, dt);
            let p = self.advance_floating(
                self.flow.places[i],
                dt,
                now,
                None,
                time,
                None,
                &mut None,
                None,
            );
            let renew = match p {
                MeshPlace::In(..) => old,
                MeshPlace::Gone(MeshFate::Handoff { id, x, y, .. }) => {
                    self.handed_particles.push((id, x, y));
                    true
                }
                MeshPlace::Gone(MeshFate::ToSea) => true,
            };
            if renew {
                let place = self.random_wet_place(now);
                self.flow.renew(i, place, &mut self.rng);
            } else {
                self.flow.places[i] = p;
            }
        }
    }

    /// A point anywhere on the water that is wet now, evenly by area (a dry
    /// shoal is skipped; if none is found in a few tries, anywhere).
    fn random_wet_place(&mut self, now: &Now) -> MeshPlace {
        let mut p = self.random_place();
        for _ in 0..30 {
            if let MeshPlace::In(t, x, y) = p {
                if self.sample(now, t, x, y).h >= MIN_DEPTH {
                    return p;
                }
            }
            p = self.random_place();
        }
        p
    }

    /// Flow particles that crossed a handoff edge since the last call: (handoff id, x, y).
    pub fn take_handed_particles(&mut self) -> Vec<(u32, f64, f64)> {
        std::mem::take(&mut self.handed_particles)
    }

    /// The water on the mesh now, m³ (each triangle's area times its mean
    /// depth); 0 before the first day. With the particle count, the flow
    /// particles' density, which a join between reaches keeps even.
    #[must_use]
    pub fn water_volume(&self) -> f64 {
        let Some(now) = self.particle_conditions(self.time) else {
            return 0.0;
        };
        self.topo
            .tri
            .iter()
            .zip(&self.area2)
            .map(|(n, a2)| a2 / 2.0 * (n.iter().map(|&i| now.h[i].max(0.0)).sum::<f64>() / 3.0))
            .sum()
    }

    /// Take in a flow particle arriving from another reach at (x, y), m: it
    /// takes the place of the particle furthest through its life, so the
    /// number here stays the same. It lands anywhere in the triangle holding
    /// (x, y), evenly: water arriving from a channel fills the channel's
    /// mouth, and particles all landing on one point would leave it in single
    /// file. False if (x, y) is off the mesh.
    pub fn take_particle(&mut self, x: f64, y: f64) -> bool {
        let Some(t) = self.locate(x, y) else {
            return false;
        };
        let topo = &self.topo;
        self.flow.take_in(&mut self.rng, |rng| {
            let (x, y) = random_in_triangle(topo, t, rng);
            MeshPlace::In(t, x, y)
        })
    }

    /// A point anywhere on the mesh, evenly by area.
    fn random_place(&mut self) -> MeshPlace {
        let total: f64 = self.area2.iter().sum();
        let mut r = self.rng.uniform() * total;
        let mut t = self.area2.len() - 1;
        for (i, a) in self.area2.iter().enumerate() {
            if r < *a {
                t = i;
                break;
            }
            r -= a;
        }
        let (x, y) = random_in_triangle(&self.topo, t, &mut self.rng);
        MeshPlace::In(t, x, y)
    }

    /// Seed `n` flow particles over the wet water, evenly by area, each part
    /// way through its life so that they do not all start again at once.
    pub fn seed_flow_particles(&mut self, n: usize) {
        let now = self.particle_conditions(self.time);
        let places = (0..n)
            .map(|_| match &now {
                Some(now) => self.random_wet_place(now),
                None => self.random_place(),
            })
            .collect();
        self.flow.seed(places, &mut self.rng);
        self.handed_particles.clear();
    }

    fn places(&self, it: impl Iterator<Item = MeshPlace>) -> (Vec<u32>, Vec<f32>) {
        let (mut tri, mut ab) = (Vec::new(), Vec::new());
        for p in it {
            if let MeshPlace::In(t, x, y) = p {
                let l = self.bary(t, x, y);
                #[allow(clippy::cast_possible_truncation)]
                {
                    tri.push(t as u32);
                    ab.push(l[1] as f32);
                    ab.push(l[2] as f32);
                }
            }
        }
        (tri, ab)
    }

    /// Flow particles: each one's triangle, and its place in it as two
    /// barycentric weights (for the triangle's second and third nodes).
    #[must_use]
    pub fn particles(&self) -> (Vec<u32>, Vec<f32>) {
        self.places(self.flow.places.iter().copied())
    }

    /// Parcels in the water, as for `particles`.
    #[must_use]
    pub fn parcels(&self) -> (Vec<u32>, Vec<f32>) {
        self.places(
            self.parcels
                .iter()
                .filter(|p| p.born <= self.time)
                .map(|p| p.place),
        )
    }

    /// Depth-averaged concentration where each parcel is, kg/m³: the mass in its
    /// triangle over the water there, in the order of `parcels()`.
    #[must_use]
    pub fn parcel_concentration(&self) -> Vec<f64> {
        // Past the end of the fields parcels stand still; their water is as last published.
        let Some(end) = self.fields.end() else {
            return Vec::new();
        };
        let Some(now) = self.conditions(self.time.min(end)) else {
            return Vec::new();
        };
        let mut mass = vec![0.0; self.topo.tri.len()];
        let live: Vec<&Parcel> = self
            .parcels
            .iter()
            .filter(|p| p.born <= self.time)
            .collect();
        for p in &live {
            if let MeshPlace::In(t, ..) = p.place {
                mass[t] += p.mass * p.weathering.share(self.shown, self.time);
            }
        }
        live.iter()
            .filter_map(|p| match p.place {
                MeshPlace::In(t, ..) => {
                    let n = self.topo.tri[t];
                    let h = (now.h[n[0]] + now.h[n[1]] + now.h[n[2]]) / 3.0;
                    let vol = self.area2[t] / 2.0 * h.max(MIN_DEPTH);
                    Some(mass[t] / vol)
                }
                MeshPlace::Gone(_) => None,
            })
            .collect()
    }

    /// Load one day's water-quality file (`temperature`, `salinity` at the nodes), to show them.
    ///
    /// # Errors
    /// If the file is not a node file for this mesh.
    pub fn load_quality(&mut self, bytes: &[u8]) -> Result<(), FormatError> {
        self.quality.load_day(bytes, &[], self.topo.x.len())?;

        Ok(())
    }

    /// Load one day's layered water-quality file (`<day>.layers.fdf`: a 3D
    /// field file, its layers surface first), to show a layer: layer `k` of
    /// a field is then a field of its own, `<field>@<k>` (`series::layer_name`).
    ///
    /// # Errors
    /// If the file is not a node file for this mesh.
    pub fn load_layers(&mut self, bytes: &[u8]) -> Result<(), FormatError> {
        let f = FieldFile::read_from(&mut &bytes[..])?;
        if f.elements as usize != self.topo.x.len() {
            return Err(FormatError::Invalid(
                "layers file does not match the mesh".into(),
            ));
        }
        self.layered.insert(crate::series::split_layers(&f));
        Ok(())
    }

    /// A field's value now where each flow particle is, in the order of
    /// `particles()`, linear within its triangle: a water-quality field or one
    /// of the day file's (such as `level`). `NaN` for a field not held. Past the
    /// end of the fields, the last published.
    #[must_use]
    pub fn particle_values(&self, name: &str) -> Vec<f32> {
        self.particle_snapshot(&[name], false).3
    }

    /// Each flow particle's speed now, m/s, in the order of `particles()`
    /// (net of the tides in net-flow mode, as the particles move).
    #[must_use]
    pub fn particle_speeds(&self) -> Vec<f32> {
        self.particle_snapshot(&[], false).2
    }

    /// The flow particles as `particles()` gives them, each one's speed as
    /// `particle_speeds`, and each named field's value where it is, as
    /// `particle_values` gives it, interleaved (`names.len()` values per
    /// particle, in the order of `names`): each particle's barycentric
    /// weights worked out once, for a frame. With `less_mean`, each node's
    /// value less its own mean over the days held (water level either side
    /// of its mean, specification 8.4).
    #[must_use]
    pub fn particle_snapshot(
        &self,
        names: &[&str],
        less_mean: bool,
    ) -> (Vec<u32>, Vec<f32>, Vec<f32>, Vec<f32>) {
        let now = self.particle_conditions(self.time);
        let fields: Vec<Option<Vec<f64>>> = names
            .iter()
            .map(|&name| {
                let series = if self.quality.has(name) {
                    &self.quality
                } else if self.layered.has(name) {
                    &self.layered
                } else {
                    &self.fields
                };
                series
                    .has(name)
                    .then(|| series.end().map(|end| self.time.min(end)))
                    .flatten()
                    .and_then(|t| series.field_at(t, name, less_mean))
            })
            .collect();
        let count = self.flow.places.len();
        let (mut tri, mut weights) = (Vec::with_capacity(count), Vec::with_capacity(2 * count));
        let mut speeds = Vec::with_capacity(count);
        let mut values = Vec::with_capacity(count * names.len());
        for p in &self.flow.places {
            let MeshPlace::In(t, x, y) = *p else {
                continue;
            };
            let l = self.bary(t, x, y);
            let n = self.topo.tri[t];
            #[allow(clippy::cast_possible_truncation)]
            {
                tri.push(t as u32);
                weights.push(l[1] as f32);
                weights.push(l[2] as f32);
                speeds.push(now.as_ref().map_or(0.0, |now| {
                    let s = self.sample_at(now, t, l);
                    s.u.hypot(s.v) as f32
                }));
                for f in &fields {
                    values.push(f.as_ref().map_or(f32::NAN, |v| {
                        (l[0] * v[n[0]] + l[1] * v[n[1]] + l[2] * v[n[2]]) as f32
                    }));
                }
            }
        }
        (tri, weights, speeds, values)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use fdmr_format::{Encoding, Field, FieldFile};

    /// A channel 1000 m long and 200 m wide, of 2 x 10 squares cut in triangles:
    /// land along its sides, the sea at x = 1000 and a handoff at x = 0.
    fn channel(depth: f64) -> MeshTopology {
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
        let open = (0..ny - 1)
            .map(|j| (id(nx - 1, j), id(nx - 1, j + 1)))
            .collect();
        let handoff = (0..ny - 1).map(|j| (id(0, j), id(0, j + 1), 7)).collect();
        MeshTopology {
            depth: vec![depth; x.len()],
            x,
            y,
            tri,
            open,
            handoff,
        }
    }

    fn day(n: usize, u: f32, v: f32, steps: u32) -> Vec<u8> {
        let f = |name: &str, val: f32| Field {
            name: name.into(),
            unit: "m/s".into(),
            encoding: Encoding::F32,
            values: vec![val; n * steps as usize],
        };
        let file = FieldFile {
            reach: "test".into(),
            dims: 2,
            elements: u32::try_from(n).unwrap(),
            layers: 1,
            steps,
            t0: 0,
            step_s: 3600,
            fields: vec![f("u", u), f("v", v), f("level", 0.0)],
        };
        let mut b = Vec::new();
        file.write_to(&mut b).unwrap();
        b
    }

    #[test]
    fn parcels_go_into_a_marsh_beside_the_mesh_on_the_flood_and_come_back_on_the_ebb() {
        // #134: still water whose level rises and falls 1 m over 12 hours; a marsh at the
        // middle node holding 2e5 m³ at 1 m and none at -1 m. Parcels released at its mouth
        // go in as it fills and all come back out by low water, none lost.
        let topo = channel(5.0);
        let n = topo.x.len();
        let mut t = MeshTracer::new(topo, 0.0, 3, 0.1);
        let steps = 25u32;
        let mut level = Vec::with_capacity(n * steps as usize);
        for h in 0..steps {
            #[allow(clippy::cast_possible_truncation)]
            let l = (2.0 * std::f64::consts::PI * f64::from(h) / 12.0).sin() as f32;
            level.extend(std::iter::repeat_n(l, n));
        }
        let f = |name: &str, values: Vec<f32>| Field {
            name: name.into(),
            unit: "m".into(),
            encoding: Encoding::F32,
            values,
        };
        let file = FieldFile {
            reach: "test".into(),
            dims: 2,
            elements: u32::try_from(n).unwrap(),
            layers: 1,
            steps,
            t0: 0,
            step_s: 3600,
            fields: vec![
                f("u", vec![0.0; level.len()]),
                f("v", vec![0.0; level.len()]),
                f("level", level),
            ],
        };
        let mut b = Vec::new();
        file.write_to(&mut b).unwrap();
        t.load_day(&b).unwrap();
        let mouth = 11 + 5;
        t.set_storage(&[(mouth, 150.0, vec![-1.0, 1.0], vec![0.0, 2e5])]);
        t.add_release(MeshRelease {
            x: 500.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 4000,
        });
        t.step_to(3.0 * 3600.0);
        let high = t.stored_mass()[0];
        assert!(high > 0.1 && high < 0.6, "stored at high water {high}");
        assert!((t.storage_water(3.0 * 3600.0)[0] - 2e5).abs() < 1.0);
        t.step_to(9.0 * 3600.0);
        assert!(
            t.stored_mass()[0].abs() < 1e-12,
            "all back out at low water"
        );
        assert!((t.mass_in_water() - 1.0).abs() < 1e-9);
        // Through the next flood they go in again.
        t.step_to(15.0 * 3600.0);
        assert!(t.stored_mass()[0] > 0.05);
    }

    fn tracer(u: f32, v: f32, k: f64) -> MeshTracer {
        let topo = channel(5.0);
        let n = topo.x.len();
        let mut t = MeshTracer::new(topo, 0.0, 1, k);
        t.load_day(&day(n, u, v, 25)).unwrap();
        t
    }

    #[test]
    fn rejected_first_field_preserves_a_valid_mesh_retry() {
        let topo = channel(5.0);
        let n = topo.x.len();
        let mut t = MeshTracer::new(topo, 0.0, 1, 0.0);
        assert!(t.load_day(&day(n + 1, 0.0, 0.0, 2)).is_err());
        assert!(t.fields.is_empty());
        t.load_day(&day(n, 0.25, 0.0, 2)).unwrap();
        let before = t.water_at(100.0, 50.0, 0.0);
        assert!(t.load_day(&day(n + 1, 0.0, 0.0, 2)).is_err());
        assert_eq!(
            before.map(f64::to_bits),
            t.water_at(100.0, 50.0, 0.0).map(f64::to_bits)
        );
        assert!(t.load_quality(&day(n + 1, 0.0, 0.0, 2)).is_err());
        assert!(t.quality.is_empty());
        t.load_quality(&day(n, 0.0, 0.0, 2)).unwrap();
    }

    #[test]
    fn node_diffusivity_does_not_scatter_flow_markers() {
        for speed in [0.0, 0.125] {
            let mut t = tracer(speed, 0.0, 0.0);
            t.set_node_diffusivity(vec![25.0; t.topo.x.len()]);
            t.seed_flow_particles(1);
            t.flow.ages[0] = 0.0;
            t.flow.places[0] = MeshPlace::In(t.locate(150.0, 50.0).unwrap(), 150.0, 50.0);
            t.step_to(600.0);
            let MeshPlace::In(_, x, y) = t.flow.places[0] else {
                panic!("marker left the channel");
            };
            assert!((x - 150.0 - 600.0 * f64::from(speed)).abs() < 1e-8);
            assert!((y - 50.0).abs() < 1e-8);
        }
    }

    #[test]
    fn flow_particles_live_a_while_then_start_again_on_the_water() {
        let mut t = tracer(0.0, 0.0, 0.0);
        t.seed_flow_particles(200);
        assert!(t
            .flow
            .ages
            .iter()
            .zip(&t.flow.lives)
            .all(|(a, l)| *a >= 0.0 && a <= l));
        t.step_to(10.0 * 3600.0);
        // Ten hours on, every one has started again at least once (lives are 3 to 9 h).
        assert!(t.flow.ages.iter().all(|a| *a < crate::PARTICLE_LIFE_S.1));
        assert_eq!(t.particles().0.len(), 200);
        // A particle from another reach takes the oldest one's place, in the triangle it arrives in.
        let i = crate::oldest(&t.flow.ages, &t.flow.lives).unwrap();
        let at = t.locate(150.0, 50.0).unwrap();
        assert!(t.take_particle(150.0, 50.0));
        assert!(
            matches!(t.flow.places[i], MeshPlace::In(tri, x, y) if tri == at && t.inside(at, x, y))
        );
        assert!(!t.take_particle(150.0, 250.0)); // off the mesh
        assert_eq!(t.particles().0.len(), 200);
    }

    #[test]
    fn nothing_moves_past_the_end_of_the_fields() {
        // 25 hourly steps: fields to t = 86 400 s.
        let mut t = tracer(0.1, 0.0, 0.0);
        t.add_release(MeshRelease {
            x: 100.0,
            y: 50.0,
            start: 86_000.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 1,
        });
        t.step_to(90_000.0);
        let MeshPlace::In(_, x, _) = t.parcels[0].place else {
            panic!("left the mesh")
        };
        assert!((x - 140.0).abs() < 1e-3, "{x}"); // 400 s of flow, then stopped
                                                  // Still shown, with the water as last published.
        let c = t.parcel_concentration();
        assert_eq!(c.len(), 1);
        assert!(c[0] > 0.0 && c[0].is_finite());
    }

    #[test]
    fn layers_give_each_particle_the_field_where_it_is() {
        let mut t = tracer(0.0, 0.0, 0.0);
        let n = t.topo.x.len();
        let q = FieldFile {
            reach: "test:quality".into(),
            dims: 2,
            elements: u32::try_from(n).unwrap(),
            layers: 1,
            steps: 25,
            t0: 0,
            step_s: 3600,
            fields: vec![Field {
                name: "temperature".into(),
                unit: "degC".into(),
                encoding: Encoding::F32,
                // Warmer to the east: 10 C at x = 0 to 20 C at x = 1000 m.
                values: (0..25)
                    .flat_map(|_| {
                        t.topo
                            .x
                            .iter()
                            .map(|x| (10.0 + x / 100.0) as f32)
                            .collect::<Vec<_>>()
                    })
                    .collect(),
            }],
        };
        let mut b = Vec::new();
        q.write_to(&mut b).unwrap();
        t.load_quality(&b).unwrap();
        t.seed_flow_particles(200);
        let (tri, w) = t.particles();
        let temp = t.particle_values("temperature");
        assert_eq!(temp.len(), tri.len());
        for (i, &k) in tri.iter().enumerate() {
            let (x, _) = t.point(k as usize, f64::from(w[2 * i]), f64::from(w[2 * i + 1]));
            assert!((f64::from(temp[i]) - (10.0 + x / 100.0)).abs() < 1e-3);
        }
        assert!(t.particle_values("level").iter().all(|v| v.abs() < 1e-6));
        assert!(t
            .particle_values("no such field")
            .iter()
            .all(|v| v.is_nan()));
        // A frame's one pass gives the same places and values, two fields per particle.
        let (tri2, w2, speeds, both) = t.particle_snapshot(&["temperature", "level"], false);
        assert_eq!((&tri2, &w2), (&tri, &w));
        assert_eq!(speeds, t.particle_speeds());
        assert_eq!(both.len(), 2 * tri.len());
        for (pair, &v) in both.as_chunks::<2>().0.iter().zip(&temp) {
            assert!((pair[0] - v).abs() < 1e-6 && pair[1].abs() < 1e-6);
        }
        // Less each node's own mean: the temperature holds steady, so nothing is left.
        let (.., less) = t.particle_snapshot(&["temperature"], true);
        assert!(less.iter().all(|v| v.abs() < 1e-4), "{less:?}");
    }

    #[test]
    fn each_layer_of_a_layered_file_is_shown_as_its_own_field() {
        let mut t = tracer(0.0, 0.0, 0.0);
        let n = t.topo.x.len();
        // Three layers, saltier with depth: 10, 20 and 30 psu at every node, for 25 hours.
        let q = FieldFile {
            reach: "test:layers".into(),
            dims: 3,
            elements: u32::try_from(n).unwrap(),
            layers: 3,
            steps: 25,
            t0: 0,
            step_s: 3600,
            fields: vec![Field {
                name: "salinity".into(),
                unit: "psu".into(),
                encoding: Encoding::F32,
                values: (0..25)
                    .flat_map(|_| (1..=3).flat_map(|k| vec![10.0 * k as f32; n]))
                    .collect(),
            }],
        };
        let mut b = Vec::new();
        q.write_to(&mut b).unwrap();
        t.load_layers(&b).unwrap();
        t.seed_flow_particles(50);
        for (k, want) in [(0, 10.0), (1, 20.0), (2, 30.0)] {
            let v = t.particle_values(&crate::series::layer_name("salinity", k));
            assert!(
                !v.is_empty() && v.iter().all(|x| (x - want).abs() < 1e-4),
                "layer {k}: {v:?}"
            );
        }
        // The layered file does not stand in for the depth-averaged one.
        assert!(t.particle_values("salinity").iter().all(|v| v.is_nan()));
        // A file for another mesh is refused.
        let mut other = q.clone();
        other.elements += 1;
        let values = other.values_per_field();
        for f in &mut other.fields {
            f.values = vec![0.0; values];
        }
        let mut b2 = Vec::new();
        other.write_to(&mut b2).unwrap();
        assert!(t.load_layers(&b2).is_err());
    }

    #[test]
    fn locates_points() {
        let t = tracer(0.0, 0.0, 0.0);
        assert!(t.locate(150.0, 50.0).is_some());
        assert!(t.locate(150.0, 250.0).is_none());
        assert!(t.locate(-5.0, 50.0).is_none());
    }

    #[test]
    fn uniform_flow_carries_a_parcel_exactly() {
        let mut t = tracer(0.1, 0.0, 0.0);
        assert!(t.add_release(MeshRelease {
            x: 100.0,
            y: 50.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 1
        }));
        t.step_to(3000.0); // 300 m at 0.1 m/s, across three triangle edges
        let MeshPlace::In(_, x, y) = t.parcels[0].place else {
            panic!("left the mesh")
        };
        // Day files hold f32: 0.1 m/s is stored as 0.100000001, 4.5 µm over 3000 s.
        assert!(
            (x - 400.0).abs() < 1e-5 && (y - 50.0).abs() < 1e-9,
            "{x} {y}"
        );
    }

    /// A views file: the surface view at `us`, the near-bed view at `ub` (m/s, eastward), for `steps` hours.
    fn views_day(n: usize, us: f32, ub: f32, steps: u32) -> Vec<u8> {
        let per = |a: f32, b: f32| -> Vec<f32> {
            (0..steps as usize)
                .flat_map(|_| std::iter::repeat_n(a, n).chain(std::iter::repeat_n(b, n)))
                .collect()
        };
        let file = FieldFile {
            reach: "test:views".into(),
            dims: 3,
            elements: u32::try_from(n).unwrap(),
            layers: 2,
            steps,
            t0: 0,
            step_s: 3600,
            fields: vec![
                Field {
                    name: "u".into(),
                    unit: "m/s".into(),
                    encoding: Encoding::F32,
                    values: per(us, ub),
                },
                Field {
                    name: "v".into(),
                    unit: "m/s".into(),
                    encoding: Encoding::F32,
                    values: per(0.0, 0.0),
                },
            ],
        };
        let mut b = Vec::new();
        file.write_to(&mut b).unwrap();
        b
    }

    #[test]
    fn each_parcel_moves_in_its_view_and_on_the_depth_mean_past_the_views() {
        fn x(t: &MeshTracer, i: usize) -> f64 {
            match t.parcels[i].place {
                MeshPlace::In(_, x, _) => x,
                MeshPlace::Gone(_) => f64::NAN,
            }
        }
        // The depth mean 1 cm/s east; the surface view 2, the near-bed view 0.2, for the first 2 hours only.
        let mut t = tracer(0.01, 0.0, 0.0);
        let n = t.node_count();
        t.load_views(&views_day(n, 0.02, 0.002, 3)).unwrap();
        let r = |w: Weathering| MeshRelease {
            x: 100.0,
            y: 50.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: w,
            parcels: 1,
        };
        let floats = Weathering {
            floats: true,
            ..Weathering::default()
        };
        assert!(t.add_release(r(floats))); // floats: the surface view
        assert!(t.add_release(r(Weathering::default()))); // dissolved: the depth mean
        assert!(t.add_release_in(r(Weathering::default()), View::Bed)); // sinks: near the bed
        t.step_to(1000.0);
        let got = [x(&t, 0), x(&t, 1), x(&t, 2)];
        assert!(
            (got[0] - 120.0).abs() < 1e-3
                && (got[1] - 110.0).abs() < 1e-3
                && (got[2] - 102.0).abs() < 1e-3,
            "{got:?}"
        );
        // Past the views' last step (2 h), all three move on the depth mean.
        t.step_to(7200.0);
        let a = [x(&t, 0), x(&t, 1), x(&t, 2)];
        t.step_to(8200.0);
        for (i, before) in a.iter().enumerate() {
            assert!(
                (x(&t, i) - before - 10.0).abs() < 1e-3,
                "{i}: {} after {before}",
                x(&t, i)
            );
        }
        // A views file of another mesh or shape is refused.
        assert!(t.load_views(&day(n, 0.1, 0.0, 3)).is_err());
    }

    #[test]
    fn backward_runs_retrace_the_flow_and_say_where_the_water_came_from() {
        // 0.1 m/s east: a parcel at x = 400 was at x = 100 3000 s before.
        let mut t = tracer(0.1, 0.0, 0.0);
        t.set_time(3000.0);
        let r = MeshRelease {
            x: 400.0,
            y: 50.0,
            start: 3000.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 1,
        };
        assert!(t.add_release(r));
        t.step_back_to(0.0);
        let (x, y, fate, _) = t.parcel_states()[0];
        assert!(
            (x - 100.0).abs() < 1e-5 && (y - 50.0).abs() < 1e-9 && fate == -1,
            "{x} {y} {fate}"
        );
        // Westward flow run backward carries it east, out by the open end (sea at x = 1000 in `channel`).
        let mut t = tracer(-0.1, 0.0, 0.0);
        t.set_time(24.0 * 3600.0);
        assert!(t.add_release(MeshRelease {
            start: 24.0 * 3600.0,
            ..r
        }));
        t.step_back_to(0.0);
        let (_, _, fate, left) = t.parcel_states()[0];
        assert!(
            fate == 0 && left > 0.0 && left < 24.0 * 3600.0,
            "{fate} {left}"
        );
    }

    /// A wind file: `wu`, `wv` m/s everywhere for `steps` hours.
    fn wind_day(n: usize, wu: f32, wv: f32, steps: u32) -> Vec<u8> {
        let f = |name: &str, val: f32| Field {
            name: name.into(),
            unit: "m/s".into(),
            encoding: Encoding::F32,
            values: vec![val; n * steps as usize],
        };
        let file = FieldFile {
            reach: "test:wind".into(),
            dims: 2,
            elements: u32::try_from(n).unwrap(),
            layers: 1,
            steps,
            t0: 0,
            step_s: 3600,
            fields: vec![f("wind_u", wu), f("wind_v", wv)],
        };
        let mut b = Vec::new();
        file.write_to(&mut b).unwrap();
        b
    }

    fn oil(windage: f32, shore: fdmr_math::fate::Shore) -> Weathering {
        let mut shores = [fdmr_math::fate::Shore::default(); fdmr_math::fate::BANK_TYPES];
        shores[3] = shore;
        Weathering {
            floats: true,
            windage: [windage, windage],
            shores,
            ..Weathering::default()
        }
    }

    #[test]
    fn what_floats_moves_with_the_wind_and_the_waves_and_strands_on_a_typed_shore() {
        use fdmr_math::fate::Shore;
        let release = |w: Weathering| MeshRelease {
            x: 300.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: w,
            parcels: 1,
        };
        // Still water, a 10 m/s east wind: 3% windage moves it 0.3 m/s east.
        let mut t = tracer(0.0, 0.0, 0.0);
        let n = t.node_count();
        t.load_wind(&wind_day(n, 10.0, 0.0, 3)).unwrap();
        assert!(t.add_release(release(oil(0.03, Shore::default()))));
        assert!(t.add_release(release(Weathering::default()))); // dissolved: no windage
        t.step_to(1000.0);
        let s = t.parcel_states();
        assert!(
            (s[0].0 - 600.0).abs() < 1e-3 && (s[1].0 - 300.0).abs() < 1e-9,
            "{s:?}"
        );
        // The waves' drift, 5 cm/s east, where the nodes are flagged.
        let mut t = tracer(0.0, 0.0, 0.0);
        t.set_stokes(
            vec![0.0, 7200.0],
            vec![0.05, 0.05],
            vec![0.0, 0.0],
            vec![true; n],
        );
        assert!(t.add_release(release(oil(0.0, Shore::default()))));
        t.step_to(1000.0);
        assert!((t.parcel_states()[0].0 - 350.0).abs() < 1e-3);
        // A leeway already holds the waves' drift: none is added to it.
        let mut t = tracer(0.0, 0.0, 0.0);
        t.set_stokes(
            vec![0.0, 7200.0],
            vec![0.05, 0.05],
            vec![0.0, 0.0],
            vec![true; n],
        );
        assert!(t.add_release(release(Weathering {
            leeway: true,
            ..oil(0.0, Shore::default())
        })));
        t.step_to(1000.0);
        assert!((t.parcel_states()[0].0 - 300.0).abs() < 1e-9);
        // A north wind against the wall at y = 0 (bank type 3, it sticks every time): ashore, all of it.
        let mut t = tracer(0.0, 0.0, 0.0);
        t.load_wind(&wind_day(n, 0.0, -10.0, 3)).unwrap();
        let wall: Vec<(usize, usize, u8)> = (0..10).map(|i| (i, i + 1, 3)).collect();
        t.set_shores(&wall);
        assert!(t.add_release(MeshRelease {
            parcels: 50,
            ..release(oil(
                0.03,
                Shore {
                    stick: 1.0,
                    refloat: 0.0
                }
            ))
        }));
        t.step_to(2000.0); // 0.3 m/s south: 100 m to the wall in about 330 s
        let b = t.balance();
        assert!(
            (b.ashore[3] - 1.0).abs() < 1e-9 && b.in_water.abs() < 1e-9,
            "{b:?}"
        );
        // Taken back at a half-life of 600 s, they float again and strand again: about as much ashore as afloat.
        let mut t = tracer(0.0, 0.0, 0.0);
        t.load_wind(&wind_day(n, 0.0, -10.0, 3)).unwrap();
        t.set_shores(&wall);
        assert!(t.add_release(MeshRelease {
            parcels: 400,
            ..release(oil(
                0.03,
                Shore {
                    stick: 1.0,
                    refloat: 600.0
                }
            ))
        }));
        t.step_to(7000.0);
        let b = t.balance();
        assert!(
            b.ashore[3] > 0.5 && b.in_water > 0.0 && (b.ashore[3] + b.in_water - 1.0).abs() < 1e-9,
            "{b:?}"
        );
    }

    #[test]
    fn what_comes_inside_the_mouth_is_counted_and_where_it_strands_first_is_kept() {
        use fdmr_math::fate::Shore;
        // 0.1 m/s east; the triangles east of x = 500 are inside.
        let mut t = tracer(0.1, 0.0, 0.0);
        let inside: Vec<bool> = (0..t.topo.tri.len())
            .map(|i| t.triangle_centre(i).0 > 500.0)
            .collect();
        t.set_inside(inside);
        let r = MeshRelease {
            x: 300.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 2.0,
            weathering: Weathering::default(),
            parcels: 4,
        };
        assert!(t.add_release(r));
        t.step_to(1000.0);
        assert!(t.balance().inside.abs() < 1e-12 && t.balance().entered.abs() < 1e-12);
        t.step_to(4000.0); // at x = 700: inside
        let b = t.balance();
        assert!(
            (b.inside - 2.0).abs() < 1e-9 && (b.entered - 2.0).abs() < 1e-9,
            "{b:?}"
        );
        t.step_to(7500.0); // out to sea at x = 1000: no longer inside, but it came in
        let b = t.balance();
        assert!(
            b.inside.abs() < 1e-12
                && (b.entered - 2.0).abs() < 1e-9
                && (b.to_sea - 2.0).abs() < 1e-9,
            "{b:?}"
        );
        // Stranding against the wall at y = 0: where and when it first did.
        let mut t = tracer(0.0, 0.0, 0.0);
        let n = t.node_count();
        t.load_wind(&wind_day(n, 0.0, -10.0, 3)).unwrap();
        t.set_shores(&(0..10).map(|i| (i, i + 1, 3)).collect::<Vec<_>>());
        assert!(t.add_release(MeshRelease {
            weathering: oil(
                0.03,
                Shore {
                    stick: 1.0,
                    refloat: 0.0
                }
            ),
            parcels: 1,
            ..r
        }));
        t.step_to(2000.0);
        let s = t.strandings();
        assert!(
            s.len() == 1 && s[0].1.abs() < 1.0 && s[0].2 > 300.0 && s[0].2 < 400.0,
            "{s:?}"
        );
    }

    #[test]
    fn letting_go_of_parcels_that_left_keeps_where_they_stranded() {
        use fdmr_math::fate::Shore;
        // #188: oil carried west to the handoff at x = 0 and south against a
        // typed wall at y = 0, stranding there and floating off again.
        let mut t = tracer(-0.1, -0.05, 0.0);
        t.set_shores(&(0..10).map(|i| (i, i + 1, 3)).collect::<Vec<_>>());
        assert!(t.add_release(MeshRelease {
            x: 500.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: oil(
                0.0,
                Shore {
                    stick: 0.3,
                    refloat: 60.0
                }
            ),
            parcels: 20,
        }));
        // Part way: some ashore, some gone. Letting go keeps every stranding,
        // those ashore now and those that left, and changes no total.
        let mut part = None;
        for k in 1..=80 {
            t.step_to(f64::from(k) * 1000.0);
            let b = t.balance();
            if b.ashore[3] > 0.0 && b.handed_on > 0.0 && part.is_none() {
                part = Some(k);
                let s = t.strandings();
                t.forget_gone();
                assert_eq!(t.balance(), b);
                assert!(t.records() < 20, "{}", t.records());
                let mut after = t.strandings();
                let mut s = s;
                let key = |a: &(f64, f64, f64, f64), b: &(f64, f64, f64, f64)| a.2.total_cmp(&b.2);
                s.sort_by(key);
                after.sort_by(key);
                assert_eq!(s, after);
            }
        }
        assert!(part.is_some());
        let b = t.balance();
        assert!((b.handed_on - 1.0).abs() < 1e-9, "{b:?}");
        // All gone; their records let go, every one's first stranding kept,
        // on the wall, with the mass it carried out.
        let s = t.strandings();
        t.forget_gone();
        assert_eq!(t.records(), 0);
        assert_eq!(t.strandings(), s);
        assert!(
            s.len() == 20 && s.iter().all(|p| p.1.abs() < 1.0 && p.2 > 0.0),
            "{s:?}"
        );
        assert!((s.iter().map(|p| p.3).sum::<f64>() - 1.0).abs() < 1e-9);
        assert_eq!(t.parcel_states().len(), 0);
    }

    #[test]
    fn a_wall_reflects_and_the_sea_takes_parcels_out() {
        // Across the channel at 0.1 m/s: it bounces off the sides, never leaving.
        let mut t = tracer(0.0, 0.1, 0.0);
        t.add_release(MeshRelease {
            x: 500.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 2.0,
            weathering: Weathering::default(),
            parcels: 4,
        });
        t.step_to(20_000.0);
        assert!((t.balance().in_water - 2.0).abs() < 1e-12);
        // Along it to the sea.
        let mut t = tracer(0.1, 0.0, 0.0);
        t.add_release(MeshRelease {
            x: 900.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 2.0,
            weathering: Weathering::default(),
            parcels: 4,
        });
        t.step_to(2_000.0);
        let b = t.balance();
        assert!((b.to_sea - 2.0).abs() < 1e-12 && b.in_water.abs() < 1e-12);
    }

    #[test]
    fn handoff_edges_pass_parcels_on_with_where_they_crossed() {
        let mut t = tracer(-0.1, 0.0, 0.0);
        t.add_release(MeshRelease {
            x: 50.0,
            y: 120.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 1,
        });
        t.step_to(1_000.0);
        let handed = t.take_handed();
        assert_eq!(handed.len(), 1);
        let (MeshFate::Handoff { id, x, y, .. }, m, _) = handed[0] else {
            panic!()
        };
        assert_eq!(id, 7);
        assert!(x.abs() < 1e-6 && (y - 120.0).abs() < 1e-6 && (m - 1.0).abs() < 1e-12);
        assert!((t.balance().handed_on - 1.0).abs() < 1e-12);
    }

    #[test]
    fn what_floats_keeps_its_own_windage_when_handed_on() {
        let mut t = tracer(-0.1, 0.0, 0.0);
        t.add_release(MeshRelease {
            x: 50.0,
            y: 120.0,
            start: 0.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering {
                floats: true,
                windage: [0.01, 0.04],
                ..Weathering::default()
            },
            parcels: 1,
        });
        let drawn = t.parcels[0].windage;
        t.step_to(1_000.0);
        let handed = t.take_handed();
        assert_eq!(handed.len(), 1);
        assert_eq!(handed[0].2.windage, [drawn; 2]);
        // and the next reach gives it that windage again
        let mut next = tracer(0.0, 0.0, 0.0);
        assert!(next.take_parcel(50.0, 120.0, 1.0, 0.0, handed[0].2));
        assert!((next.parcels[0].windage - drawn).abs() < 1e-9);
    }

    #[test]
    fn mass_is_conserved_under_spreading() {
        let mut t = tracer(0.05, 0.0, 5.0);
        t.add_release(MeshRelease {
            x: 500.0,
            y: 100.0,
            start: 0.0,
            duration: 3600.0,
            mass: 10.0,
            weathering: Weathering::default(),
            parcels: 2000,
        });
        t.step_to(30_000.0);
        let b = t.balance();
        let total = b.in_water + b.to_sea + b.handed_on;
        assert!((total - 10.0).abs() < 1e-9, "{b:?}");
        assert!((b.released - 10.0).abs() < 1e-9);
        assert!(b.to_sea > 0.0 && b.in_water > 0.0);
    }

    #[test]
    fn spreading_matches_diffusion_and_stays_even_over_a_sloping_bed() {
        // Still water over a bed sloping from 2 m to 12 m across the channel:
        // without the K∇H/H term parcels would collect in the shallows. With it,
        // an even start stays even (by volume): the share in the deeper half
        // stays at its volume share.
        let mut topo = channel(5.0);
        for (i, y) in topo.y.iter().enumerate() {
            topo.depth[i] = 2.0 + 10.0 * y / 200.0;
        }
        let n = topo.x.len();
        let mut t = MeshTracer::new(topo, 0.0, 3, 2.0);
        t.load_day(&day(n, 0.0, 0.0, 25)).unwrap();
        // Parcels placed by volume: proportional to depth across the channel.
        let mut rng = Rng::new(9);
        for _ in 0..20_000 {
            let (x, y) = loop {
                let y = rng.uniform() * 200.0;
                if rng.uniform() * 12.0 < 2.0 + 10.0 * y / 200.0 {
                    break (200.0 + rng.uniform() * 600.0, y);
                }
            };
            t.add_release(MeshRelease {
                x,
                y,
                start: 0.0,
                duration: 0.0,
                mass: 1.0,
                weathering: Weathering::default(),
                parcels: 1,
            });
        }
        let deep_share = |t: &MeshTracer| {
            let ys: Vec<f64> = t
                .parcels
                .iter()
                .filter_map(|p| match p.place {
                    MeshPlace::In(_, _, y) => Some(y),
                    MeshPlace::Gone(_) => None,
                })
                .collect();
            #[allow(clippy::cast_precision_loss)]
            let s = ys.iter().filter(|&&y| y > 100.0).count() as f64 / ys.len() as f64;
            s
        };
        // Volume share of the deeper half: mean depth 9.5 against 4.5.
        let expected = 9.5 / 14.0;
        assert!((deep_share(&t) - expected).abs() < 0.02);
        t.step_to(20_000.0);
        assert!(
            (deep_share(&t) - expected).abs() < 0.02,
            "deep share {}",
            deep_share(&t)
        );
    }

    #[test]
    fn an_even_start_stays_even_where_the_diffusivity_varies() {
        // Still water of even depth, K from 0.5 m²/s on one side to 8 on the
        // other: without the ∇K term parcels would collect where K is low. With
        // it, an even start stays even: the share in the low-K half stays a half.
        let topo = channel(5.0);
        let n = topo.x.len();
        let k: Vec<f64> = topo.y.iter().map(|y| 0.5 + 7.5 * y / 200.0).collect();
        let mut t = MeshTracer::new(topo, 0.0, 5, 1.0);
        t.set_node_diffusivity(k);
        t.load_day(&day(n, 0.0, 0.0, 25)).unwrap();
        let mut rng = Rng::new(11);
        for _ in 0..20_000 {
            t.add_release(MeshRelease {
                x: 200.0 + rng.uniform() * 600.0,
                y: rng.uniform() * 200.0,
                start: 0.0,
                duration: 0.0,
                mass: 1.0,
                weathering: Weathering::default(),
                parcels: 1,
            });
        }
        let low_share = |t: &MeshTracer| {
            let ys: Vec<f64> = t
                .parcels
                .iter()
                .filter_map(|p| match p.place {
                    MeshPlace::In(_, _, y) => Some(y),
                    MeshPlace::Gone(_) => None,
                })
                .collect();
            #[allow(clippy::cast_precision_loss)]
            let s = ys.iter().filter(|&&y| y < 100.0).count() as f64 / ys.len() as f64;
            s
        };
        t.step_to(20_000.0);
        assert!(
            (low_share(&t) - 0.5).abs() < 0.02,
            "low-K share {}",
            low_share(&t)
        );
    }

    /// Five days, hourly, of a uniform eastward flow: 0.01 m/s net plus a 0.05 m/s M2 tide.
    fn tidal_day(n: usize) -> (Vec<u8>, Vec<f32>) {
        let steps = 121u32;
        let u: Vec<f32> = (0..steps)
            .map(|i| {
                let h = f64::from(i);
                (0.01 + 0.05 * (std::f64::consts::TAU * h / 12.4206).sin()) as f32
            })
            .collect();
        let field = |name: &str, per: &dyn Fn(usize) -> f32| Field {
            name: name.into(),
            unit: "m/s".into(),
            encoding: Encoding::F32,
            values: (0..steps as usize * n).map(|k| per(k / n)).collect(),
        };
        let file = FieldFile {
            reach: "test".into(),
            dims: 2,
            elements: u32::try_from(n).unwrap(),
            layers: 1,
            steps,
            t0: 0,
            step_s: 3600,
            fields: vec![
                field("u", &|i| u[i]),
                field("v", &|_| 0.0),
                field("level", &|_| 0.0),
            ],
        };
        let mut b = Vec::new();
        file.write_to(&mut b).unwrap();
        (b, u)
    }

    #[test]
    fn net_flow_moves_particles_on_the_tidal_mean_and_parcels_on_the_tide() {
        let topo = channel(5.0);
        let n = topo.x.len();
        let mut t = MeshTracer::new(topo, 60.0 * 3600.0, 1, 0.0);
        let (bytes, u) = tidal_day(n);
        t.load_day(&bytes).unwrap();
        t.seed_flow_particles(50);
        // Moment by moment, the particles go at the tide's speed.
        let now = f64::from(u[60]).abs();
        assert!(t
            .particle_speeds()
            .iter()
            .all(|s| (f64::from(*s) - now).abs() < 1e-6));
        t.set_net_flow(true);
        // Net, at the steady 0.01 m/s, the tide gone to within 0.001.
        for s in t.particle_speeds() {
            assert!((f64::from(s) - 0.01).abs() < 1e-3, "net speed {s}");
        }
        t.add_release(MeshRelease {
            x: 300.0,
            y: 50.0,
            start: t.time(),
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 1,
        });
        t.step_to(61.0 * 3600.0);
        // The parcel went with the real flow: the mean of the hour's two ends
        // (the flow is linear within the hour) for 3600 s.
        let MeshPlace::In(_, x, _) = t.parcels[0].place else {
            panic!("left the mesh")
        };
        let moved = 3600.0 * (f64::from(u[60]) + f64::from(u[61])) / 2.0;
        assert!(
            (x - 300.0 - moved).abs() < 1e-2,
            "parcel at {x}, expected {}",
            300.0 + moved
        );
        // Back to moment by moment.
        t.set_net_flow(false);
        let now = f64::from(u[61]).abs();
        assert!(t
            .particle_speeds()
            .iter()
            .all(|s| (f64::from(*s) - now).abs() < 1e-6));
    }

    #[test]
    fn column_shear_release_disperses_across_surface_and_bed_views_conserving_mass() {
        let topo = channel(20.0);
        let n = topo.x.len();
        let mut t = MeshTracer::new(topo, 0.0, 42, 0.0);
        // Zero depth-mean velocity, +0.40 m/s surface seaward, -0.40 m/s bed landward.
        let base = FieldFile {
            reach: "bay".into(),
            dims: 2,
            elements: u32::try_from(n).unwrap(),
            layers: 1,
            steps: 5,
            t0: 0,
            step_s: 3600,
            fields: vec![
                Field {
                    name: "u".into(),
                    unit: "m/s".into(),
                    encoding: Encoding::F32,
                    values: vec![0.0; 5 * n],
                },
                Field {
                    name: "v".into(),
                    unit: "m/s".into(),
                    encoding: Encoding::F32,
                    values: vec![0.0; 5 * n],
                },
                Field {
                    name: "level".into(),
                    unit: "m".into(),
                    encoding: Encoding::F32,
                    values: vec![0.0; 5 * n],
                },
            ],
        };
        let mut raw = Vec::new();
        base.write_to(&mut raw).unwrap();
        t.load_day(&raw).unwrap();

        let mut u_views = Vec::with_capacity(5 * 2 * n);
        for _ in 0..5 {
            u_views.extend(std::iter::repeat_n(0.40_f32, n));
            u_views.extend(std::iter::repeat_n(-0.40_f32, n));
        }
        let views = FieldFile {
            reach: "bay:views".into(),
            dims: 3,
            elements: u32::try_from(n).unwrap(),
            layers: 2,
            steps: 5,
            t0: 0,
            step_s: 3600,
            fields: vec![
                Field {
                    name: "u".into(),
                    unit: "m/s".into(),
                    encoding: Encoding::F32,
                    values: u_views,
                },
                Field {
                    name: "v".into(),
                    unit: "m/s".into(),
                    encoding: Encoding::F32,
                    values: vec![0.0; 5 * 2 * n],
                },
            ],
        };
        let mut vraw = Vec::new();
        views.write_to(&mut vraw).unwrap();
        t.load_views(&vraw).unwrap();

        assert!(t.add_release_column(MeshRelease {
            x: 500.0,
            y: 50.0,
            start: 0.0,
            duration: 0.0,
            mass: 120.0,
            weathering: Weathering::default(),
            parcels: 300,
        }));
        t.step_to(900.0);
        let xs: Vec<f64> = t
            .parcel_states()
            .into_iter()
            .filter_map(|(x, _, st, _)| (st == -1).then_some(x))
            .collect();
        let spread = xs.iter().copied().fold(f64::NEG_INFINITY, f64::max)
            - xs.iter().copied().fold(f64::INFINITY, f64::min);
        assert!(
            spread > 300.0,
            "expected baroclinic shear spread > 300 m, got {spread}"
        );
        let bal = t.balance();
        let handed_mass: f64 = t.handed.iter().map(|h| h.1).sum();
        assert!((bal.in_water + bal.to_sea + handed_mass - 120.0).abs() < 1e-9);
    }
}
