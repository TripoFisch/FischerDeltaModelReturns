//! The compute engine for the browser (specification section 4.2).
//!
//! Thin wrappers over `fdmr-compute`, exported to JavaScript. It runs inside a
//! web worker, the compute engine's background thread, never on the UI thread.
//! Results come back as typed arrays of numbers: chainage, concentration,
//! speed. Turning chainage into a place on the map is the UI's job.

use fdmr_compute::fate;
use fdmr_compute::mesh::{MeshRelease, MeshTopology, MeshTracer, View};
use fdmr_compute::network::{NetRelease, NetworkTracer, Place, Topology};
use fdmr_compute::region::{Entry, Region as RegionCore, RiverEnd, Shared};
use fdmr_compute::{Part, Release, RiverTracer as Core, Weathering};
use std::cell::RefCell;
use std::rc::Rc;
use wasm_bindgen::prelude::*;

fn shared<T>(v: T) -> Shared<T> {
    Rc::new(RefCell::new(v))
}

fn check_mesh_arity(
    triangles: usize,
    open: usize,
    handoff: usize,
    ids: usize,
) -> Result<(), &'static str> {
    if !triangles.is_multiple_of(3) || !open.is_multiple_of(2) || handoff != 2 * ids {
        Err("triangles in threes, edges in twos, one id per handoff edge")
    } else {
        Ok(())
    }
}

#[wasm_bindgen]
pub struct Engine {
    core: Shared<Core>,
}

#[wasm_bindgen]
impl Engine {
    /// A 1D reach from element start and end chainages, m, upstream to downstream.
    #[wasm_bindgen(constructor)]
    #[must_use]
    pub fn new(starts: &[f64], ends: &[f64], start_time: f64, seed: u32) -> Self {
        let elements: Vec<(f64, f64)> = starts.iter().copied().zip(ends.iter().copied()).collect();
        Self {
            core: shared(Core::new(&elements, start_time, u64::from(seed))),
        }
    }

    /// Each element's water-surface width, m (the geometry's `width_m`): with
    /// a published `lateral_mixing`, parcels spread by the cross-channel shear.
    ///
    /// # Errors
    /// If there is not one width per element.
    pub fn set_widths(&mut self, widths: &[f64]) -> Result<(), JsError> {
        if widths.len() != self.core.borrow_mut().elements() {
            return Err(JsError::new("one width per element"));
        }
        self.core.borrow_mut().set_widths(widths);
        Ok(())
    }

    /// Let go of the day files that end at or before `t`, s, the flow's too
    /// where `flow`: the viewer holds only a window of days (#182).
    pub fn forget_before(&mut self, t: f64, flow: bool) {
        self.core.borrow_mut().forget_before(t, flow);
    }

    /// Load one day's field file, as fetched.
    ///
    /// # Errors
    /// If the bytes are not a field file for this reach.
    pub fn load_day(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_day(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    pub fn seed_flow_particles(&mut self, n: usize) {
        self.core.borrow_mut().seed_flow_particles(n);
    }

    /// Add a release of `substance` (`Substance`). Returns its index.
    pub fn add_release(
        &mut self,
        x: f64,
        start: f64,
        duration: f64,
        mass: f64,
        substance: &Substance,
        parcels: u32,
    ) -> usize {
        self.core.borrow_mut().add_release(Release {
            x,
            start,
            duration,
            mass,
            weathering: substance.w,
            parcels,
        })
    }

    pub fn step_to(&mut self, t: f64) {
        self.core.borrow_mut().step_to(t);
    }

    pub fn drift_frozen(&mut self, dt: f64) {
        self.core.borrow_mut().drift_frozen(dt);
    }

    #[must_use]
    pub fn time(&self) -> f64 {
        self.core.borrow().time()
    }

    #[must_use]
    pub fn length(&self) -> f64 {
        self.core.borrow().length()
    }

    /// Each element's concentration of a part (`Region::in_water_part`'s
    /// numbers) now, kg/m³ (a count per m³ for bacteria).
    #[must_use]
    pub fn element_concentration(&self, part: u32) -> Vec<f64> {
        self.core.borrow().element_concentration(part_of(part))
    }

    /// The water at chainage `x` at `t`: speed, m/s, depth, m, temperature,
    /// °C, salinity (NaN where not known).
    #[must_use]
    pub fn water_at(&self, x: f64, t: f64) -> Vec<f64> {
        self.core.borrow().water_at(x, t).to_vec()
    }

    /// Load one day's water-quality file (such as the river's temperature).
    ///
    /// # Errors
    /// If it does not match the reach.
    pub fn load_quality(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_quality(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// Everything a frame draws of this reach, each worked out once (#98):
    /// the flow particles, the parcels, and each of `fields` (water-quality
    /// fields) where each flow particle is, `fields.len()` values per
    /// particle; with `less_mean`, less each element's own mean over the
    /// days held (water level, specification 8.4).
    #[must_use]
    #[allow(clippy::needless_pass_by_value)] // wasm-bindgen passes a JavaScript array by value
    pub fn frame(&self, fields: Vec<String>, less_mean: bool) -> RiverFrame {
        let core = self.core.borrow();
        let (particle_x, particle_lateral, particle_speed) = core.particle_snapshot();
        let (parcel_x, parcel_concentration) = core.parcel_snapshot();
        let names: Vec<&str> = fields.iter().map(String::as_str).collect();
        RiverFrame {
            particle_x,
            particle_lateral,
            particle_speed,
            parcel_x,
            parcel_concentration,
            values: core.particle_fields(&names, less_mean),
        }
    }
}

/// A river reach at one moment (`Engine::frame`).
#[wasm_bindgen(getter_with_clone)]
pub struct RiverFrame {
    /// Flow particles' chainage, m.
    #[wasm_bindgen(readonly)]
    pub particle_x: Vec<f64>,
    /// Flow particles' lateral position, -1..1.
    #[wasm_bindgen(readonly)]
    pub particle_lateral: Vec<f32>,
    /// Flow particles' speed, m/s.
    #[wasm_bindgen(readonly)]
    pub particle_speed: Vec<f64>,
    /// Parcels in the water: chainage, m.
    #[wasm_bindgen(readonly)]
    pub parcel_x: Vec<f64>,
    /// Parcels in the water: concentration where each is, kg/m³.
    #[wasm_bindgen(readonly)]
    pub parcel_concentration: Vec<f64>,
    /// The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
    #[wasm_bindgen(readonly)]
    pub values: Vec<f32>,
}

/// Shared index of mapped shore segments for ambient pool motion.
#[wasm_bindgen]
pub struct PoolBanks(fdmr_compute::network::PoolBanks);

#[wasm_bindgen]
impl PoolBanks {
    /// Flat lon, lat, lon, lat edges from the current mapped water polygons.
    ///
    /// # Errors
    /// Reject nonfinite or incomplete geometry.
    #[wasm_bindgen(constructor)]
    pub fn new(values: &[f64]) -> Result<Self, JsValue> {
        let (edges, tail) = values.as_chunks::<4>();
        if !tail.is_empty() {
            return Err(JsValue::from_str("Incomplete pool bank"));
        }
        fdmr_compute::network::PoolBanks::new(edges)
            .map(Self)
            .ok_or_else(|| JsValue::from_str("Invalid pool banks"))
    }
}

/// Parcels and flow particles moving through a channel network (a network reach).
///
/// Junctions and pools are indices from 0. Positions come back as an element
/// index and a fraction along it: channels first, then pools (index
/// `channels + pool`, fraction 0.5), for the UI to place on the map.
#[wasm_bindgen]
pub struct NetworkEngine {
    core: Shared<NetworkTracer>,
    n_channels: usize,
}

#[wasm_bindgen]
impl NetworkEngine {
    /// The network: each channel's upstream and downstream junction and length
    /// (m), the junction count, the sea junctions, the pool count, and each
    /// link's pool and junction. `dispersion` in m²/s.
    #[wasm_bindgen(constructor)]
    #[must_use]
    #[allow(clippy::too_many_arguments)]
    pub fn new(
        up: &[u32],
        down: &[u32],
        length: &[f64],
        nodes: u32,
        sea: &[u32],
        pools: u32,
        link_pool: &[u32],
        link_node: &[u32],
        start_time: f64,
        seed: u32,
        dispersion: f64,
    ) -> Self {
        let ix = |v: &[u32]| v.iter().map(|&i| i as usize).collect::<Vec<_>>();
        let n_channels = up.len();
        let topo = Topology {
            up: ix(up),
            down: ix(down),
            length: length.to_vec(),
            nodes: nodes as usize,
            sea: ix(sea),
            pools: pools as usize,
            link_pool: ix(link_pool),
            link_node: ix(link_node),
        };
        Self {
            core: shared(NetworkTracer::new(
                topo,
                start_time,
                u64::from(seed),
                dispersion,
            )),
            n_channels,
        }
    }

    /// Let go of the day files that end at or before `t`, s, the flow's too
    /// where `flow`: the viewer holds only a window of days (#182).
    pub fn forget_before(&mut self, t: f64, flow: bool) {
        self.core.borrow_mut().forget_before(t, flow);
    }

    /// Load one day's channel file.
    ///
    /// # Errors
    /// If it does not match the network.
    pub fn load_channels(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_channels(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// Load one day's junction and pool file.
    ///
    /// # Errors
    /// If it does not match the network.
    pub fn load_nodes(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_nodes(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// Load one day's water-quality file, to show its fields.
    ///
    /// # Errors
    /// If it does not match the network.
    pub fn load_quality(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_quality(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// Load one day's link file.
    ///
    /// # Errors
    /// If it does not match the network.
    pub fn load_links(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_links(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// Release `substance` into channel `channel` (or pool `channel - n_channels`) at `fraction` along it.
    #[allow(clippy::too_many_arguments)]
    pub fn add_release(
        &mut self,
        channel: u32,
        fraction: f64,
        length: f64,
        start: f64,
        duration: f64,
        mass: f64,
        substance: &Substance,
        parcels: u32,
    ) {
        let idx = channel as usize;
        let at = if idx >= self.n_channels {
            Place::Pool(idx - self.n_channels)
        } else {
            Place::Channel(idx, fraction.clamp(0.0, 1.0) * length)
        };
        self.core.borrow_mut().add_release(NetRelease {
            at,
            start,
            duration,
            mass,
            weathering: substance.w,
            parcels: parcels as usize,
        });
    }

    /// Release a pollutant that sticks to suspended sediment, by its
    /// partition coefficient `kd` (L/kg): the share bound where it is released
    /// settles and is scoured back up with the mud (fdmr-compute
    /// `add_bound_release`). Returns that share. Load the quality days first.
    #[allow(clippy::too_many_arguments)]
    pub fn add_bound_release(
        &mut self,
        channel: u32,
        fraction: f64,
        length: f64,
        start: f64,
        duration: f64,
        mass: f64,
        substance: &Substance,
        parcels: u32,
        kd: f64,
    ) -> f64 {
        let idx = channel as usize;
        let at = if idx >= self.n_channels {
            Place::Pool(idx - self.n_channels)
        } else {
            Place::Channel(idx, fraction.clamp(0.0, 1.0) * length)
        };
        self.core.borrow_mut().add_bound_release(
            NetRelease {
                at,
                start,
                duration,
                mass,
                weathering: substance.w,
                parcels: parcels as usize,
            },
            kd,
        )
    }

    /// The sediment's settling velocity, m/s (the reach's `sediment` entry), for bound releases.
    pub fn set_settling(&mut self, ws: f64) {
        self.core.borrow_mut().set_settling(ws);
    }

    /// Each channel's bank type, in channel order (an index into a floating
    /// substance's shores, `Substance::shore`; negative for none).
    pub fn set_banks(&mut self, types: &[i32]) {
        self.core.borrow_mut().set_banks(types);
    }

    /// The kind of place every channel is, and each pool's (an index into a
    /// substance's areal rates, `Substance::areal`; negative for none).
    pub fn set_places(&mut self, channel: i32, pools: &[i32]) {
        self.core.borrow_mut().set_places(channel, pools);
    }

    /// Burial of what has settled in a pool, 1/s.
    pub fn set_burial(&mut self, rate: f64) {
        self.core.borrow_mut().set_burial(rate);
    }

    /// Each channel's then each pool's concentration of a part now, kg/m³.
    #[must_use]
    pub fn element_concentration(&self, part: u32) -> Vec<f64> {
        self.core.borrow().element_concentration(part_of(part))
    }

    /// The water in `channel` at `t`: speed, m/s, depth, m, temperature, °C,
    /// salinity (NaN where not known).
    #[must_use]
    pub fn water_at(&self, channel: u32, t: f64) -> Vec<f64> {
        self.core.borrow().water_at(channel as usize, t).to_vec()
    }

    /// Each channel's Manning's n, in channel order, for the rate at which a
    /// floating parcel meets the banks.
    pub fn set_manning(&mut self, n: &[f64]) {
        self.core.borrow_mut().set_manning(n);
    }

    /// Each bank type's Manning's n, by its place in the library (#139): a
    /// typed channel's n is its own and its banks' by wetted perimeter.
    pub fn set_bank_manning(&mut self, n: &[f64]) {
        self.core.borrow_mut().set_bank_manning(n);
    }

    pub fn clear_releases(&mut self) {
        self.core.borrow_mut().clear_releases();
    }

    /// Channels another reach tracks (by index): parcels about to enter one are handed on.
    pub fn set_handoff(&mut self, channels: &[u32]) {
        let c: Vec<usize> = channels.iter().map(|&i| i as usize).collect();
        self.core.borrow_mut().set_handoff(&c);
    }

    /// Each channel's water-surface width, m: flow particles then start evenly
    /// over the water's surface rather than by volume, and settling divides
    /// by the water's depth over it.
    pub fn set_widths(&mut self, widths: &[f64]) {
        self.core.borrow_mut().set_widths(widths);
    }

    /// Where flow particles start, count every channel as at least `w` m
    /// wide (placement only, never the physics).
    pub fn set_min_seed_width(&mut self, w: f64) {
        self.core.borrow_mut().set_min_seed_width(w);
    }

    /// The areas the network's water lies in, a bit mask (#197; `Region::visits`).
    pub fn set_area(&mut self, mask: u8) {
        self.core.borrow_mut().set_area(mask);
    }

    /// Reuse the mapped bank index when rebuilding the engine for a seek.
    pub fn set_pool_banks(&mut self, banks: &PoolBanks) {
        self.core.borrow_mut().set_pool_banks(banks.0.clone());
    }

    /// Each pool's water surface, m² (the geometry's pools' `area_m2`): flow
    /// particles then start over the pools too, by their share of the surface.
    pub fn set_pool_areas(&mut self, areas: &[f64]) {
        self.core.borrow_mut().set_pool_areas(areas);
    }

    /// Pool `q`'s mapped water as points (flat lon, lat pairs) and the
    /// horizontal mixing its particles drift at, m²/s: they wander over it,
    /// for drawing.
    pub fn set_pool_water(&mut self, q: u32, lonlat: &[f64], mixing: f64) {
        let pts: Vec<(f64, f64)> = lonlat
            .as_chunks::<2>()
            .0
            .iter()
            .map(|p| (p[0], p[1]))
            .collect();
        self.core
            .borrow_mut()
            .set_pool_water(q as usize, &pts, mixing);
    }

    /// Where another reach takes over part way along channels: for each cut,
    /// its channel, its place along it (0 to 1 from the upstream end) and
    /// whether the other reach's part is downstream (1) or upstream (0).
    pub fn set_cuts(&mut self, channels: &[u32], at: &[f64], down: &[u8]) {
        let cuts: Vec<(usize, f64, bool)> = channels
            .iter()
            .zip(at)
            .zip(down)
            .map(|((&c, &a), &d)| (c as usize, a, d != 0))
            .collect();
        self.core.borrow_mut().set_cuts(&cuts);
    }

    /// Exports that carry on into another reach: each a junction index, or a
    /// pool as the number of junctions plus its index. Their outlets are
    /// numbered in this order.
    pub fn set_outlets(&mut self, at: &[u32]) {
        let at: Vec<usize> = at.iter().map(|&i| i as usize).collect();
        self.core.borrow_mut().set_outlets(&at);
    }

    pub fn seed_flow_particles(&mut self, n: usize) {
        self.core.borrow_mut().seed_flow_particles(n);
    }

    pub fn step_to(&mut self, t: f64) {
        self.core.borrow_mut().step_to(t);
    }

    pub fn drift_frozen(&mut self, dt: f64) {
        self.core.borrow_mut().drift_frozen(dt);
    }

    /// Show the flow as net flow (tides filtered out) or moment by moment.
    /// Only the flow particles change; parcels keep the real flow.
    pub fn set_net_flow(&mut self, on: bool) {
        self.core.borrow_mut().set_net_flow(on);
    }

    #[must_use]
    pub fn time(&self) -> f64 {
        self.core.borrow().time()
    }

    /// Raw pool rows in geometry order for conditional floodplain display.
    #[must_use]
    pub fn pool_field(&self, name: &str) -> Vec<f64> {
        self.core.borrow().pool_field(name)
    }

    /// Everything a frame draws of this reach, each worked out once (#98):
    /// the channels' velocities, the flow particles and parcels, and each
    /// of `fields` where each flow particle is, `fields.len()` values per
    /// particle; with `less_mean`, less each channel's (or pool's) own mean
    /// over the days held (water level, specification 8.4).
    #[must_use]
    #[allow(clippy::needless_pass_by_value)] // wasm-bindgen passes a JavaScript array by value
    pub fn frame(&self, fields: Vec<String>, less_mean: bool) -> NetworkFrame {
        let core = self.core.borrow();
        let names: Vec<&str> = fields.iter().map(String::as_str).collect();
        let (particle_element, particle_fraction, values) =
            core.particle_snapshot(&names, less_mean);
        let (parcel_element, parcel_fraction) = core.parcels();
        NetworkFrame {
            velocity: core.velocities(),
            particle_element,
            particle_fraction,
            particle_pool: core
                .particle_pool_positions()
                .into_iter()
                .flat_map(|(a, b)| [a, b])
                .collect(),
            parcel_element,
            parcel_fraction,
            parcel_concentration: core.parcel_concentration(),
            values,
        }
    }
}

/// A network reach at one moment (`NetworkEngine::frame`). Positions are an
/// element index and a fraction along it, as for `NetworkEngine`.
#[wasm_bindgen(getter_with_clone)]
pub struct NetworkFrame {
    /// Each channel's mean velocity now, m/s, positive downstream.
    #[wasm_bindgen(readonly)]
    pub velocity: Vec<f32>,
    #[wasm_bindgen(readonly)]
    pub particle_element: Vec<u32>,
    #[wasm_bindgen(readonly)]
    pub particle_fraction: Vec<f32>,
    /// Each flow particle's place on its pool's water, flat (lon, lat), `NaN`
    /// for one not in a pool with mapped water.
    #[wasm_bindgen(readonly)]
    pub particle_pool: Vec<f64>,
    #[wasm_bindgen(readonly)]
    pub parcel_element: Vec<u32>,
    #[wasm_bindgen(readonly)]
    pub parcel_fraction: Vec<f32>,
    /// Concentration where each parcel is, kg/m³, in the order of the parcel positions.
    #[wasm_bindgen(readonly)]
    pub parcel_concentration: Vec<f64>,
    /// The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
    #[wasm_bindgen(readonly)]
    pub values: Vec<f32>,
}

/// A 2D mesh reach (such as a bay), tracked by `fdmr_compute::mesh`.
///
/// Positions come back as a triangle index and two barycentric weights, for
/// its second and third nodes, for the UI to place on the map.
#[wasm_bindgen]
pub struct MeshEngine {
    core: Shared<MeshTracer>,
}

#[wasm_bindgen]
impl MeshEngine {
    /// The mesh: node coordinates (m, planar) and still-water depths (m),
    /// counter-clockwise triangles as node triples (flat), open-sea edges and
    /// handoff edges as node pairs (flat), each handoff edge's id, and the
    /// horizontal diffusivity, m²/s.
    ///
    /// # Errors
    /// If flat triangles or edges are incomplete, or handoff ids do not match.
    #[wasm_bindgen(constructor)]
    #[allow(clippy::too_many_arguments)]
    pub fn new(
        x: &[f64],
        y: &[f64],
        depth: &[f64],
        triangles: &[u32],
        open: &[u32],
        handoff: &[u32],
        handoff_id: &[u32],
        start_time: f64,
        seed: u32,
        diffusivity: f64,
    ) -> Result<Self, JsError> {
        check_mesh_arity(triangles.len(), open.len(), handoff.len(), handoff_id.len())
            .map_err(JsError::new)?;
        let topo = MeshTopology {
            x: x.to_vec(),
            y: y.to_vec(),
            depth: depth.to_vec(),
            tri: triangles
                .as_chunks::<3>()
                .0
                .iter()
                .map(|t| t.map(|n| n as usize))
                .collect(),
            open: open
                .as_chunks::<2>()
                .0
                .iter()
                .map(|e| (e[0] as usize, e[1] as usize))
                .collect(),
            handoff: handoff
                .as_chunks::<2>()
                .0
                .iter()
                .zip(handoff_id)
                .map(|(e, &id)| (e[0] as usize, e[1] as usize, id))
                .collect(),
        };
        Ok(Self {
            core: shared(MeshTracer::new(
                topo,
                start_time,
                u64::from(seed),
                diffusivity,
            )),
        })
    }

    /// Let go of the day files that end at or before `t`, s, the flow's too
    /// where `flow`: the viewer holds only a window of days (#182).
    pub fn forget_before(&mut self, t: f64, flow: bool) {
        self.core.borrow_mut().forget_before(t, flow);
    }

    /// Load one day's file.
    ///
    /// # Errors
    /// If it does not match the mesh.
    pub fn load_day(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_day(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// The horizontal diffusivity at each node, m²/s (the reach's geometry
    /// `diffusivity_m2s`), in place of the one value given when made.
    ///
    /// # Errors
    /// If there is not one value per node.
    pub fn set_node_diffusivity(&mut self, k: &[f64]) -> Result<(), JsError> {
        if k.len() != self.core.borrow_mut().node_count() {
            return Err(JsError::new("one diffusivity per node"));
        }
        self.core.borrow_mut().set_node_diffusivity(k.to_vec());
        Ok(())
    }

    /// Each node's concentration of a part now, kg/m³ (the highest of the
    /// triangles around it).
    #[must_use]
    pub fn element_concentration(&self, part: u32) -> Vec<f64> {
        self.core.borrow().element_concentration(part_of(part))
    }

    /// The water at a point (a triangle and two barycentric weights) at `t`:
    /// speed, m/s, depth, m, temperature, °C, salinity (NaN where not known).
    #[must_use]
    pub fn water_at(&self, triangle: u32, w1: f64, w2: f64, t: f64) -> Vec<f64> {
        let (x, y) = self.core.borrow().point(triangle as usize, w1, w2);
        self.core.borrow().water_at(x, y, t).to_vec()
    }

    /// Release at a point given as a triangle and two barycentric weights,
    /// moving in `view` (issue #111): 0 as its substance takes (what floats
    /// in the surface view, the rest in the depth mean), 1 the depth mean, 2
    /// the surface view, 3 the near-bed view. False if the point is off the mesh.
    #[allow(clippy::too_many_arguments)]
    pub fn add_release(
        &mut self,
        triangle: u32,
        w1: f64,
        w2: f64,
        start: f64,
        duration: f64,
        mass: f64,
        substance: &Substance,
        parcels: u32,
        view: u8,
    ) -> bool {
        let (x, y) = self.core.borrow_mut().point(triangle as usize, w1, w2);
        let r = MeshRelease {
            x,
            y,
            start,
            duration,
            mass,
            weathering: substance.w,
            parcels: parcels as usize,
        };
        match view {
            1 => self.core.borrow_mut().add_release_in(r, View::Mean),
            2 => self.core.borrow_mut().add_release_in(r, View::Surface),
            3 => self.core.borrow_mut().add_release_in(r, View::Bed),
            _ if !substance.w.floats => self.core.borrow_mut().add_release_column(r),
            _ => self
                .core
                .borrow_mut()
                .add_release_in(r, View::of(&substance.w)),
        }
    }

    /// Load one day's views file (`<day>.views.fdf`, issue #111): the currents
    /// in the surface and near-bed views.
    ///
    /// # Errors
    /// If it does not match the mesh.
    pub fn load_views(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_views(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// Load one day's wind file (`<day>.wind.fdf`, #114): what floats moves with its windage of it.
    ///
    /// # Errors
    /// If it does not match the mesh.
    pub fn load_wind(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_wind(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// The waves' surface Stokes drift (m/s, east and north) at times `t`,
    /// the same at every node flagged (non-zero) in `nodes` (#114).
    pub fn set_stokes(&mut self, t: &[f64], u: &[f64], v: &[f64], nodes: &[u8]) {
        self.core.borrow_mut().set_stokes(
            t.to_vec(),
            u.to_vec(),
            v.to_vec(),
            nodes.iter().map(|&b| b != 0).collect(),
        );
    }

    /// The bank type of each typed shore edge (#114): node pairs (flat) and
    /// each one's type, an index into a floating substance's shores.
    pub fn set_shores(&mut self, edges: &[u32], types: &[u8]) {
        let e: Vec<(usize, usize, u8)> = edges
            .as_chunks::<2>()
            .0
            .iter()
            .zip(types)
            .map(|(e, &ty)| (e[0] as usize, e[1] as usize, ty))
            .collect();
        self.core.borrow_mut().set_shores(&e);
    }

    /// Which triangles lie inside the mouth (#114), one flag (non-zero) per triangle.
    pub fn set_inside(&mut self, flags: &[u8]) {
        self.core
            .borrow_mut()
            .set_inside(flags.iter().map(|&f| f != 0).collect());
    }

    /// The areas each triangle lies in besides the mouth's, one bit mask per
    /// triangle (bit 0, the mouth's, is `set_inside`'s), for #197's time scales.
    pub fn set_areas(&mut self, masks: &[u8]) {
        self.core.borrow_mut().set_areas(masks);
    }

    /// Tidal marsh and flats beside the mesh (#134), as the reach's geometry
    /// lists them (docs/format.md, `storage`): per unit its mouth's node and
    /// reach (m), and its table's rows: `rows[k]` rows each, levels (m, on the
    /// mesh's datum) and volumes (m³) one after another in `levels` and
    /// `volumes`. Units whose node or table does not fit are left out.
    pub fn set_storage(
        &mut self,
        nodes: &[u32],
        reach: &[f64],
        rows: &[u32],
        levels: &[f64],
        volumes: &[f64],
    ) {
        let n = self.core.borrow().node_count();
        let mut units = Vec::new();
        let mut at = 0usize;
        for (k, &node) in nodes.iter().enumerate() {
            let m = rows.get(k).map_or(0, |&r| r as usize);
            let (Some(l), Some(v)) = (levels.get(at..at + m), volumes.get(at..at + m)) else {
                break;
            };
            at += m;
            if (node as usize) < n && m >= 2 {
                units.push((
                    node as usize,
                    reach.get(k).copied().unwrap_or(0.0),
                    l.to_vec(),
                    v.to_vec(),
                ));
            }
        }
        self.core.borrow_mut().set_storage(&units);
    }

    /// The parcels' mass in each unit of storage beside the mesh, kg (#134).
    #[must_use]
    pub fn stored_mass(&self) -> Vec<f64> {
        self.core.borrow().stored_mass()
    }

    /// The view the flow particles move in: 0 or 1 the depth mean, 2 the
    /// surface view, 3 the near-bed view.
    pub fn set_particle_view(&mut self, view: u8) {
        self.core.borrow_mut().set_particle_view(match view {
            2 => View::Surface,
            3 => View::Bed,
            _ => View::Mean,
        });
    }

    pub fn clear_releases(&mut self) {
        self.core.borrow_mut().clear_releases();
    }

    pub fn seed_flow_particles(&mut self, n: usize) {
        self.core.borrow_mut().seed_flow_particles(n);
    }

    pub fn step_to(&mut self, t: f64) {
        self.core.borrow_mut().step_to(t);
    }

    pub fn drift_frozen(&mut self, dt: f64) {
        self.core.borrow_mut().drift_frozen(dt);
    }

    /// Show the flow as net flow (tides filtered out) or moment by moment.
    /// Only the flow particles change; parcels keep the real flow.
    pub fn set_net_flow(&mut self, on: bool) {
        self.core.borrow_mut().set_net_flow(on);
    }

    #[must_use]
    pub fn time(&self) -> f64 {
        self.core.borrow().time()
    }

    /// Load one day's water-quality file, to show its fields.
    ///
    /// # Errors
    /// If it does not match the mesh.
    pub fn load_quality(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_quality(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// Load one day's layered water-quality file (`<day>.layers.fdf`), to show
    /// a layer: layer `k` of a field is then asked for as `<field>@<k>`,
    /// layers counted from 0 at the surface.
    ///
    /// # Errors
    /// If it does not match the mesh.
    pub fn load_layers(&mut self, bytes: &[u8]) -> Result<(), JsError> {
        self.core
            .borrow_mut()
            .load_layers(bytes)
            .map_err(|e| JsError::new(&e.to_string()))
    }

    /// Everything a frame draws of this reach, each worked out once (#98):
    /// the flow particles with their speeds, the parcels, and each of
    /// `fields` where each flow particle is, `fields.len()` values per
    /// particle; with `less_mean`, less each node's own mean over the days
    /// held (water level, specification 8.4).
    #[must_use]
    #[allow(clippy::needless_pass_by_value)] // wasm-bindgen passes a JavaScript array by value
    pub fn frame(&self, fields: Vec<String>, less_mean: bool) -> MeshFrame {
        let core = self.core.borrow();
        let names: Vec<&str> = fields.iter().map(String::as_str).collect();
        let (particle_triangle, particle_weights, particle_speed, values) =
            core.particle_snapshot(&names, less_mean);
        let (parcel_triangle, parcel_weights) = core.parcels();
        MeshFrame {
            particle_triangle,
            particle_weights,
            particle_speed,
            parcel_triangle,
            parcel_weights,
            parcel_concentration: core.parcel_concentration(),
            values,
        }
    }
}

/// A mesh reach at one moment (`MeshEngine::frame`). Positions are a
/// triangle and two barycentric weights (flat), as for `MeshEngine`.
#[wasm_bindgen(getter_with_clone)]
pub struct MeshFrame {
    #[wasm_bindgen(readonly)]
    pub particle_triangle: Vec<u32>,
    #[wasm_bindgen(readonly)]
    pub particle_weights: Vec<f32>,
    /// Each flow particle's speed now, m/s.
    #[wasm_bindgen(readonly)]
    pub particle_speed: Vec<f32>,
    #[wasm_bindgen(readonly)]
    pub parcel_triangle: Vec<u32>,
    #[wasm_bindgen(readonly)]
    pub parcel_weights: Vec<f32>,
    /// Depth-averaged concentration where each parcel is, kg/m³.
    #[wasm_bindgen(readonly)]
    pub parcel_concentration: Vec<f64>,
    /// The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
    #[wasm_bindgen(readonly)]
    pub values: Vec<f32>,
}

/// A region's reaches run together (`fdmr_compute::region`): the region steps
/// them, passes parcels and flow particles across every join, and keeps one
/// mass balance for them all. The joins are given as plain numbers: each reach
/// by the index its `add_` call returned.
#[wasm_bindgen]
pub struct Region {
    core: RegionCore,
}

#[wasm_bindgen]
impl Region {
    #[wasm_bindgen(constructor)]
    #[must_use]
    pub fn new() -> Self {
        Self {
            core: RegionCore::new(),
        }
    }

    /// Add a river reach, upstream ones first; returns its index.
    #[allow(clippy::cast_possible_truncation)]
    pub fn add_river(&mut self, e: &Engine) -> u32 {
        self.core.add_river(e.core.clone()) as u32
    }

    /// Add a network (a canal if `canal`); returns its index.
    #[allow(clippy::cast_possible_truncation)]
    pub fn add_network(&mut self, n: &NetworkEngine, canal: bool) -> u32 {
        self.core.add_network(n.core.clone(), canal) as u32
    }

    /// Add a mesh; returns its index.
    #[allow(clippy::cast_possible_truncation)]
    pub fn add_mesh(&mut self, m: &MeshEngine) -> u32 {
        self.core.add_mesh(m.core.clone()) as u32
    }

    /// What passes the end of river `from` enters river `to`, `at_m` m along it.
    pub fn river_to_river(&mut self, from: u32, to: u32, at_m: f64) {
        self.core.set_river_end(
            from as usize,
            RiverEnd::River {
                to: to as usize,
                at_m,
            },
        );
    }

    /// River `from` divides in two: `share_a` (0 to 1) of what passes its end
    /// enters river `a` at `a_at_m` m along it, the rest river `b` at `b_at_m`.
    pub fn river_split(
        &mut self,
        from: u32,
        a: u32,
        a_at_m: f64,
        b: u32,
        b_at_m: f64,
        share_a: f64,
    ) {
        self.core.set_river_end(
            from as usize,
            RiverEnd::Split {
                a: a as usize,
                a_at_m,
                b: b as usize,
                b_at_m,
                share_a,
            },
        );
    }

    /// Enter at the river junction, which may be either end of the tidal channel.
    pub fn river_to_network(&mut self, from: u32, to: u32, channel: u32, at_m: f64) {
        self.core.set_river_end(
            from as usize,
            RiverEnd::Network {
                to: to as usize,
                channel: channel as usize,
                at_m,
            },
        );
    }

    /// River `from` hands on to a reach that is not here: what passes its end is lost at the join.
    pub fn river_lost(&mut self, from: u32) {
        self.core.set_river_end(from as usize, RiverEnd::Lost);
    }

    /// Network `net`'s outlet `k` (its `set_outlets` order) feeds network `to` at junction `node`.
    pub fn outlet(&mut self, net: u32, k: u32, to: u32, node: u32) {
        self.core
            .set_outlet(net as usize, k as usize, to as usize, node as usize);
    }

    /// What network `net` passes on at junction `node` enters mesh `mesh` at (x, y), m.
    pub fn junction_out(&mut self, net: u32, node: u32, mesh: u32, x: f64, y: f64) {
        self.core
            .set_junction_out(net as usize, node as usize, mesh as usize, x, y);
    }

    /// What network `net` passes on through cut `k` enters mesh `mesh` at (x, y), m.
    pub fn cut_out(&mut self, net: u32, k: u32, mesh: u32, x: f64, y: f64) {
        self.core
            .set_cut_out(net as usize, k as usize, mesh as usize, x, y);
    }

    /// Mesh `mesh`'s handoff edge `edge` (its id) passes to network `net`.
    pub fn edge(&mut self, mesh: u32, edge: u32, net: u32) {
        self.core.set_edge(mesh as usize, edge, net as usize);
    }

    /// Mesh `mesh`'s handoff edge `edge` (its id) passes to mesh `to`, at the
    /// same point: two meshes meeting along a line (#113).
    pub fn mesh_edge(&mut self, mesh: u32, edge: u32, to: u32) {
        self.core.set_mesh_edge(mesh as usize, edge, to as usize);
    }

    /// A crossing of the join between network `net` and mesh `mesh` at (x, y)
    /// on the mesh, back into `net` at junction `index` (`cut` false) or
    /// through cut `index` (`cut` true). What crosses back enters at the nearest.
    pub fn crossing_back(&mut self, mesh: u32, net: u32, cut: bool, index: u32, x: f64, y: f64) {
        let at = if cut {
            Entry::Cut(index as usize)
        } else {
            Entry::Junction(index as usize)
        };
        self.core
            .add_crossing_back(mesh as usize, net as usize, at, x, y);
    }

    /// Run every reach on to `t` together. An unsupported phase transfer
    /// fails explicitly; `mass_balance` retains the censored mass for inspection.
    ///
    /// # Errors
    /// If any material reached a join without support for its sediment-bound phase.
    pub fn step_to(&mut self, t: f64) -> Result<(), JsError> {
        self.core.step_to(t);
        let unsupported = self.core.balance().unsupported_at_join;
        if unsupported > 0.0 {
            return Err(JsError::new(&format!(
                "Incomplete transport: {unsupported} kg censored at a join without sediment-bound transport"
            )));
        }
        Ok(())
    }

    /// Run the networks and meshes back in time to `t` together (#196):
    /// where the water at each parcel was before, and where it came into the
    /// region (`came_from`). Build the reaches at the later time for it.
    ///
    /// # Errors
    /// If any material reached a join without support for its sediment-bound phase.
    pub fn step_back_to(&mut self, t: f64) -> Result<(), JsError> {
        self.core.step_back_to(t);
        let unsupported = self.core.balance().unsupported_at_join;
        if unsupported > 0.0 {
            return Err(JsError::new(&format!(
                "Incomplete transport: {unsupported} kg censored at a join without sediment-bound transport"
            )));
        }
        Ok(())
    }

    /// The water traced back to where it came into the region so far (#196),
    /// five numbers each: the reach's kind (0 a network, 1 a mesh) and index,
    /// the junction (or pool, after the junctions) whose inflow it came in by
    /// (-1 from the sea), when it came in (s) and its mass (kg).
    #[must_use]
    pub fn came_from(&self) -> Vec<f64> {
        use fdmr_compute::backtrace::Source;
        use fdmr_compute::region::Reach;
        let mut out = Vec::new();
        for (r, a) in self.core.came_from() {
            let (kind, i) = match *r {
                Reach::Network(i) => (0.0, i),
                Reach::Mesh(i) => (1.0, i),
            };
            let at = match a.source {
                Source::Sea => -1.0,
                #[allow(clippy::cast_precision_loss)]
                Source::Inflow(n) => n as f64,
            };
            #[allow(clippy::cast_precision_loss)]
            out.extend([kind, i as f64, at, a.t, a.mass]);
        }
        out
    }

    /// The mass in the water of the networks and meshes, whenever released,
    /// kg: traced backward, with `came_from` and what was lost at a join, all
    /// that was released.
    #[must_use]
    pub fn mass_in_water_back(&self) -> f64 {
        self.core.mass_in_water_back()
    }

    /// Drift every reach's flow particles `dt` s with time held, passing them across the joins.
    pub fn drift_frozen(&mut self, dt: f64) {
        self.core.drift_frozen(dt);
    }

    #[must_use]
    pub fn time(&self) -> f64 {
        self.core.time()
    }

    /// Every reach's mass together, kg (`RegionBalance`).
    #[must_use]
    pub fn mass_balance(&self) -> RegionBalance {
        let b = self.core.balance();
        RegionBalance {
            released: b.released,
            in_water: b.in_water,
            past_end: b.past_end,
            decayed: b.decayed,
            exported: b.exported,
            diverted: b.diverted,
            to_sea: b.to_sea,
            mesh_to_sea: b.mesh_to_sea,
            canal_in_water: b.canal_in_water,
            canal_exported: b.canal_exported,
            on_bed: b.on_bed,
            lost_at_join: b.lost_at_join,
            unsupported_at_join: b.unsupported_at_join,
            transport_complete: b.transport_complete(),
            to_air: b.to_air,
            afloat: b.afloat,
            uptake: b.uptake,
            buried: b.buried,
            recovered: b.recovered,
            inside: b.inside,
            entered: b.entered,
        }
    }

    /// Skimmers recover floating oil from `start`, s, at `capacity` kg/s,
    /// wherever it is afloat (0 for none).
    pub fn set_skimming(&mut self, start: f64, capacity: f64) {
        self.core.set_skimming(start, capacity);
    }

    /// The parcels' time scales in each area (#197; `fdmr_math::visits`):
    /// `VISIT_FIELDS` numbers per area, area by area: parcels that came in,
    /// of them those that left, came back, are inside now, are still in the
    /// region's water; the mean residence and exposure time, s (residence
    /// not yet ended counted to now); the median residence time (NaN if it
    /// falls among those not yet left) and exposure time so far, s; the
    /// 90th percentiles of the same; and the return coefficient (NaN for none).
    #[must_use]
    pub fn visits(&self) -> Vec<f64> {
        let nan = f64::NAN;
        let mut out = Vec::new();
        for v in self.core.visits() {
            #[allow(clippy::cast_precision_loss)]
            let n = v.parcels as f64;
            let mean = |s: f64| if n > 0.0 { s / n } else { nan };
            #[allow(clippy::cast_precision_loss)]
            out.extend([
                n,
                v.left as f64,
                v.returned as f64,
                v.inside as f64,
                v.open as f64,
                mean(v.residence_s),
                mean(v.exposure_s),
                v.residence_quantile(0.5).unwrap_or(nan),
                v.exposure_quantile(0.5).unwrap_or(nan),
                v.residence_quantile(0.9).unwrap_or(nan),
                v.exposure_quantile(0.9).unwrap_or(nan),
                v.return_coefficient().unwrap_or(nan),
            ]);
        }
        out
    }

    /// Each mesh's strandings, where and when each parcel first stranded
    /// (lon-free mesh coordinates, m): x, y, t, kg in fours, mesh by mesh in
    /// the order they were added, each preceded by its count (#114).
    #[must_use]
    pub fn strandings(&self) -> Vec<f64> {
        self.core.strandings()
    }

    /// Stranded on the banks, kg, by bank type (`NetworkEngine::set_banks`).
    #[must_use]
    pub fn ashore(&self) -> Vec<f64> {
        self.core.balance().ashore.to_vec()
    }

    /// How much of a part of what was released is in the water now (kg, or a
    /// count): 0 the substance itself, 1 and 2 its companions
    /// (`Substance::companion`), 4 the oxygen deficit it has left, 5 the
    /// substance dissolved (not bound to sediment).
    #[must_use]
    pub fn in_water_part(&self, part: u32) -> f64 {
        self.core.in_water_part(part_of(part))
    }

    /// Every reach's concentrations are of this part (as `in_water_part`).
    pub fn set_shown(&mut self, part: u32) {
        self.core.set_shown(part_of(part));
    }
}

/// A part by number: 0 the carrier, 1 and 2 its companions, 4 the oxygen
/// deficit, 5 the carrier dissolved.
fn part_of(k: u32) -> Part {
    match k {
        1 | 2 => Part::Companion(k as usize - 1),
        4 => Part::Deficit,
        5 => Part::Dissolved,
        6 => Part::Emulsion,
        7 => Part::Transformed,
        _ => Part::Carrier,
    }
}

/// Every reach's mass together, kg. Mass handed from one reach to the next is
/// counted once.
#[wasm_bindgen]
#[derive(Debug, Clone, Copy)]
pub struct RegionBalance {
    /// Released so far.
    #[wasm_bindgen(readonly)]
    pub released: f64,
    /// In the water, every reach but the canals.
    #[wasm_bindgen(readonly)]
    pub in_water: f64,
    /// Past the end of a river that hands on to nothing.
    #[wasm_bindgen(readonly)]
    pub past_end: f64,
    /// Broken down (decay).
    #[wasm_bindgen(readonly)]
    pub decayed: f64,
    /// Taken by a network's named exports (the pumps), not carried on into a canal.
    #[wasm_bindgen(readonly)]
    pub exported: f64,
    /// Taken by a network's other diversions.
    #[wasm_bindgen(readonly)]
    pub diverted: f64,
    /// Out of a network at its sea boundary.
    #[wasm_bindgen(readonly)]
    pub to_sea: f64,
    /// Out of a mesh to the open ocean.
    #[wasm_bindgen(readonly)]
    pub mesh_to_sea: f64,
    /// In the export canals.
    #[wasm_bindgen(readonly)]
    pub canal_in_water: f64,
    /// Carried on down the canals beyond the map.
    #[wasm_bindgen(readonly)]
    pub canal_exported: f64,
    /// Bound to sediment and settled on a network's bed.
    #[wasm_bindgen(readonly)]
    pub on_bed: f64,
    /// Lost at a join: handed on where no reach could take it.
    #[wasm_bindgen(readonly)]
    pub lost_at_join: f64,
    /// Censored at an unsupported sediment-bound transfer, kg. This is
    /// unmodelled mass, not a prediction of physical removal.
    #[wasm_bindgen(readonly)]
    pub unsupported_at_join: f64,
    /// False if material was lost at a join or its phase could not be transported.
    /// True only establishes handoff completeness, not forecast accuracy.
    #[wasm_bindgen(readonly)]
    pub transport_complete: bool,
    /// Evaporated (an oil).
    #[wasm_bindgen(readonly)]
    pub to_air: f64,
    /// Of `in_water`, what floats (an oil's slick).
    #[wasm_bindgen(readonly)]
    pub afloat: f64,
    /// Taken up where it was, by the kind of place.
    #[wasm_bindgen(readonly)]
    pub uptake: f64,
    /// Settled in a pool and buried under the bed.
    #[wasm_bindgen(readonly)]
    pub buried: f64,
    /// Skimmed off the surface.
    #[wasm_bindgen(readonly)]
    pub recovered: f64,
    /// In the water inside a mesh's mouth now (#114: in the Bay).
    #[wasm_bindgen(readonly)]
    pub inside: f64,
    /// That has come inside a mesh's mouth since it was released.
    #[wasm_bindgen(readonly)]
    pub entered: f64,
}

/// What a release is (#32): what happens to it besides being carried
/// (`fdmr_math::fate::Weathering`). Built by the worker from the substance
/// library, with each rate worked out for the water where it is released.
#[wasm_bindgen]
#[derive(Debug, Clone, Copy, Default)]
pub struct Substance {
    w: Weathering,
}

#[wasm_bindgen]
impl Substance {
    /// A substance that breaks down at `half_life` s (`NaN` or 0 for none).
    #[wasm_bindgen(constructor)]
    #[must_use]
    pub fn new(half_life: f64) -> Self {
        Self {
            w: Weathering::decaying(Some(half_life)),
        }
    }

    /// It evaporates by Fingas's law (`fate::Evaporation`): logarithmic or
    /// square-root in time, `a + b T` percent, at `temperature` °C, up to `most`.
    pub fn evaporates(&mut self, logarithmic: bool, a: f64, b: f64, temperature: f64, most: f64) {
        self.w.evaporation = Some(fate::Evaporation {
            law: if logarithmic {
                fate::EvaporationLaw::Logarithmic
            } else {
                fate::EvaporationLaw::SquareRoot
            },
            a,
            b,
            temperature,
            most,
        });
    }

    /// Its breakdown takes `per_kg` kg of oxygen per kg from the water, which
    /// the air restores at `reaeration` 1/s.
    pub fn takes_oxygen(&mut self, per_kg: f64, reaeration: f64) {
        self.w.oxygen = per_kg.max(0.0);
        self.w.reaeration = (reaeration.is_finite() && reaeration > 0.0).then_some(reaeration);
    }

    /// Companion `i` (0 or 1), released at `per_carrier` per kg of it, lost at
    /// `rate` 1/s, taking `oxygen` kg of oxygen per unit lost.
    pub fn companion(&mut self, i: usize, per_carrier: f64, rate: f64, oxygen: f64) {
        if let Some(c) = self.w.companions.get_mut(i) {
            *c = Some(fate::Companion {
                per_carrier,
                rate: rate.max(0.0),
                oxygen: oxygen.max(0.0),
            });
        }
    }

    /// It floats: it can strand on the banks (`shore`).
    pub fn floats(&mut self) {
        self.w.floats = true;
    }

    /// What floats moves with this share of the wind at 10 m besides the
    /// surface current, each parcel its own between `low` and `high` (#114).
    #[allow(clippy::cast_possible_truncation)]
    pub fn windage(&mut self, low: f64, high: f64) {
        let (lo, hi) = (low.clamp(0.0, 0.2), high.clamp(0.0, 0.2));
        self.w.windage = [lo.min(hi) as f32, lo.max(hi) as f32];
    }

    /// Its windage is a leeway (#114): no Stokes drift is added to it.
    pub fn leeway(&mut self) {
        self.w.leeway = true;
    }

    /// In a place of kind `kind` (`NetworkEngine::set_places`), it is taken
    /// up at `rate` m/s over the water's depth.
    pub fn areal(&mut self, kind: usize, rate: f64) {
        if let Some(a) = self.w.areal.get_mut(kind) {
            *a = if rate.is_finite() {
                rate.max(0.0) as f32
            } else {
                0.0
            };
        }
    }

    /// A containment boom where it is released, holding it while the current
    /// there stays below `speed` m/s.
    pub fn boom(&mut self, speed: f64) {
        self.w.boom = if speed.is_finite() {
            speed.max(0.0) as f32
        } else {
            0.0
        };
    }

    /// Its carrier's breakdown follows the water's temperature along its
    /// path (#137): `k20` 1/s at 20 °C, temperature factor `theta`.
    pub fn follows_carrier(&mut self, k20: f64, theta: f64) {
        self.w.laws.carrier =
            (k20.is_finite() && k20 > 0.0 && theta.is_finite()).then_some((k20, theta));
    }

    /// Companion `i`'s loss follows the water along its path (#137): first
    /// order, `k20` 1/s at 20 °C and `theta`; or, with `bacteria`, Mancini's
    /// die-off with the temperature, salinity and sunlight there.
    pub fn follows_companion(&mut self, i: usize, bacteria: bool, k20: f64, theta: f64) {
        if let Some(l) = self.w.laws.companions.get_mut(i) {
            *l = Some(if bacteria {
                fate::CompanionLaw::Bacteria
            } else {
                fate::CompanionLaw::FirstOrder {
                    k20: k20.max(0.0),
                    theta,
                }
            });
        }
    }

    /// Its reaeration follows the speed, depth and temperature along its
    /// path (#137), with temperature factor `theta`.
    pub fn follows_reaeration(&mut self, theta: f64) {
        self.w.laws.reaeration = theta.is_finite().then_some(theta);
    }

    /// Its uptake in places of kind `kind` follows the water's temperature
    /// along its path (#137): `k20` m/s at 20 °C, `theta`.
    #[allow(clippy::cast_possible_truncation)]
    pub fn follows_areal(&mut self, kind: usize, k20: f64, theta: f64) {
        if let Some(a) = self.w.laws.areal.get_mut(kind) {
            *a = if k20.is_finite() && k20 > 0.0 {
                (k20 as f32, theta as f32)
            } else {
                (0.0, 0.0)
            };
        }
    }

    /// It forms an emulsion (#137): once `onset` of it has evaporated it
    /// takes up water by Mackay's law, up to `y_max` (`fate::emulsify`).
    pub fn emulsifies(&mut self, onset: f64, y_max: f64) {
        self.w.emulsion = (onset.is_finite() && y_max.is_finite() && y_max > 0.0)
            .then_some(fate::Emulsion { onset, y_max });
    }

    /// Its evaporation follows the water's temperature along its path (#137).
    pub fn follows_evaporation(&mut self) {
        self.w.laws.evaporation = true;
    }

    /// Its bacteria die faster in sunlight (#137): the sun reckoned at `lat`,
    /// `lon` degrees, `clear` of the clear-sky light reaching the water, and
    /// the light's extinction `ke0` + `ke_per_ssc` SSC, 1/m (SSC in mg/L).
    pub fn sunlit(&mut self, lat: f64, lon: f64, clear: f64, ke0: f64, ke_per_ssc: f64) {
        self.w.laws.sun = [lat, lon, clear, ke0, ke_per_ssc]
            .iter()
            .all(|v| v.is_finite())
            .then_some(fate::Sun {
                lat,
                lon,
                clear,
                ke0,
                ke_per_ssc,
            });
    }

    /// At bank type `ty`, it strands at `stick` of its meetings with the bank
    /// and is taken back at a half-life of `refloat` s (`NaN` or 0: it stays).
    pub fn shore(&mut self, ty: usize, stick: f64, refloat: f64) {
        if let Some(s) = self.w.shores.get_mut(ty) {
            *s = fate::Shore {
                stick: stick.clamp(0.0, 1.0) as f32,
                refloat: if refloat.is_finite() && refloat > 0.0 {
                    refloat as f32
                } else {
                    0.0
                },
            };
        }
    }
}

/// The fraction of an oil evaporated by `age` s (`fate::Evaporation`).
#[wasm_bindgen]
#[must_use]
pub fn evaporated_fraction(
    logarithmic: bool,
    a: f64,
    b: f64,
    temperature: f64,
    most: f64,
    age: f64,
) -> f64 {
    let mut s = Substance::default();
    s.evaporates(logarithmic, a, b, temperature, most);
    s.w.evaporation.map_or(0.0, |e| e.fraction(age))
}

/// The age, s, at which an oil has evaporated `onset` of its mass, when its
/// emulsion starts (`fate::Evaporation::age_at`); 0 for no evaporation law.
#[wasm_bindgen]
#[must_use]
pub fn oil_emulsion_onset(
    logarithmic: bool,
    a: f64,
    b: f64,
    temperature: f64,
    most: f64,
    onset: f64,
) -> f64 {
    let mut s = Substance::default();
    s.evaporates(logarithmic, a, b, temperature, most);
    s.w.evaporation.map_or(0.0, |e| e.age_at(onset))
}

/// A first-order rate at `t_c` °C from its rate at 20 °C (`fate::arrhenius`).
#[wasm_bindgen]
#[must_use]
pub fn arrhenius(k20: f64, theta: f64, t_c: f64) -> f64 {
    fate::arrhenius(k20, theta, t_c)
}

/// A skimmer's effective recovery, m³/s, from its rated throughput, m³/h,
/// and the share of it that is oil (`fate::effective_recovery`).
#[wasm_bindgen]
#[must_use]
pub fn effective_recovery(rated_m3_h: f64, efficiency: f64) -> f64 {
    fate::effective_recovery(rated_m3_h, efficiency)
}

/// Burial of what has settled, 1/s (`fate::burial_rate`).
#[wasm_bindgen]
#[must_use]
pub fn burial_rate(accretion: f64, mixed: f64) -> f64 {
    fate::burial_rate(accretion, mixed)
}

/// O'Connor and Dobbins's reaeration rate at 20 °C, 1/s (`fate::reaeration`).
#[wasm_bindgen]
#[must_use]
pub fn reaeration(u: f64, h: f64) -> f64 {
    fate::reaeration(u, h)
}

/// Oxygen at saturation in fresh water, mg/L (`fate::oxygen_saturation`).
#[wasm_bindgen]
#[must_use]
pub fn oxygen_saturation(t_c: f64) -> f64 {
    fate::oxygen_saturation(t_c)
}

/// Clear-sky shortwave radiation at the surface, W/m², at `lat`, `lon` at
/// `t` s UTC (`fate::clear_sky_shortwave`).
#[wasm_bindgen]
#[must_use]
pub fn clear_sky_shortwave(lat: f64, lon: f64, t: f64) -> f64 {
    fate::clear_sky_shortwave(lat, lon, t)
}

/// Bacteria die-off, 1/s (`fate::bacteria_die_off`), with the day's mean
/// light at the surface in W/m².
#[wasm_bindgen]
#[must_use]
pub fn bacteria_die_off(t_c: f64, seawater_pct: f64, light_w_m2: f64, ke: f64, h: f64) -> f64 {
    fate::bacteria_die_off(
        t_c,
        seawater_pct,
        light_w_m2 * fate::LY_PER_H_PER_W_M2,
        ke,
        h,
    )
}

impl Default for Region {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::check_mesh_arity;

    #[test]
    fn flat_mesh_inputs_reject_incomplete_entries() {
        assert!(check_mesh_arity(3, 2, 2, 1).is_ok());
        assert!(check_mesh_arity(4, 2, 2, 1).is_err());
        assert!(check_mesh_arity(3, 1, 2, 1).is_err());
        assert!(check_mesh_arity(3, 2, 1, 1).is_err());
        assert!(check_mesh_arity(3, 2, 2, 0).is_err());
    }
}
