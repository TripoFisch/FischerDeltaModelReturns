/* tslint:disable */
/* eslint-disable */

export class Engine {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Add a release of `substance` (`Substance`). Returns its index.
     */
    add_release(x: number, start: number, duration: number, mass: number, substance: Substance, parcels: number): number;
    drift_frozen(dt: number): void;
    /**
     * Each element's concentration of a part (`Region::in_water_part`'s
     * numbers) now, kg/m³ (a count per m³ for bacteria).
     */
    element_concentration(part: number): Float64Array;
    /**
     * Let go of the day files that end at or before `t`, s, the flow's too
     * where `flow`: the viewer holds only a window of days (#182).
     */
    forget_before(t: number, flow: boolean): void;
    /**
     * Everything a frame draws of this reach, each worked out once (#98):
     * the flow particles, the parcels, and each of `fields` (water-quality
     * fields) where each flow particle is, `fields.len()` values per
     * particle; with `less_mean`, less each element's own mean over the
     * days held (water level, specification 8.4).
     */
    frame(fields: string[], less_mean: boolean): RiverFrame;
    length(): number;
    /**
     * Load one day's field file, as fetched.
     *
     * # Errors
     * If the bytes are not a field file for this reach.
     */
    load_day(bytes: Uint8Array | number[]): void;
    /**
     * Load one day's water-quality file (such as the river's temperature).
     *
     * # Errors
     * If it does not match the reach.
     */
    load_quality(bytes: Uint8Array | number[]): void;
    /**
     * A 1D reach from element start and end chainages, m, upstream to downstream.
     */
    constructor(starts: Float64Array | number[], ends: Float64Array | number[], start_time: number, seed: number);
    seed_flow_particles(n: number): void;
    /**
     * Each element's water-surface width, m (the geometry's `width_m`): with
     * a published `lateral_mixing`, parcels spread by the cross-channel shear.
     *
     * # Errors
     * If there is not one width per element.
     */
    set_widths(widths: Float64Array | number[]): void;
    step_to(t: number): void;
    time(): number;
    /**
     * The water at chainage `x` at `t`: speed, m/s, depth, m, temperature,
     * °C, salinity (NaN where not known).
     */
    water_at(x: number, t: number): Float64Array;
}

/**
 * A 2D mesh reach (such as a bay), tracked by `fdmr_compute::mesh`.
 *
 * Positions come back as a triangle index and two barycentric weights, for
 * its second and third nodes, for the UI to place on the map.
 */
export class MeshEngine {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Release at a point given as a triangle and two barycentric weights,
     * moving in `view` (issue #111): 0 as its substance takes (what floats
     * in the surface view, the rest in the depth mean), 1 the depth mean, 2
     * the surface view, 3 the near-bed view. False if the point is off the mesh.
     */
    add_release(triangle: number, w1: number, w2: number, start: number, duration: number, mass: number, substance: Substance, parcels: number, view: number): boolean;
    clear_releases(): void;
    drift_frozen(dt: number): void;
    /**
     * Each node's concentration of a part now, kg/m³ (the highest of the
     * triangles around it).
     */
    element_concentration(part: number): Float64Array;
    /**
     * Let go of the day files that end at or before `t`, s, the flow's too
     * where `flow`: the viewer holds only a window of days (#182).
     */
    forget_before(t: number, flow: boolean): void;
    /**
     * Everything a frame draws of this reach, each worked out once (#98):
     * the flow particles with their speeds, the parcels, and each of
     * `fields` where each flow particle is, `fields.len()` values per
     * particle; with `less_mean`, less each node's own mean over the days
     * held (water level, specification 8.4).
     */
    frame(fields: string[], less_mean: boolean): MeshFrame;
    /**
     * Load one day's file.
     *
     * # Errors
     * If it does not match the mesh.
     */
    load_day(bytes: Uint8Array | number[]): void;
    /**
     * Load one day's layered water-quality file (`<day>.layers.fdf`), to show
     * a layer: layer `k` of a field is then asked for as `<field>@<k>`,
     * layers counted from 0 at the surface.
     *
     * # Errors
     * If it does not match the mesh.
     */
    load_layers(bytes: Uint8Array | number[]): void;
    /**
     * Load one day's water-quality file, to show its fields.
     *
     * # Errors
     * If it does not match the mesh.
     */
    load_quality(bytes: Uint8Array | number[]): void;
    /**
     * Load one day's views file (`<day>.views.fdf`, issue #111): the currents
     * in the surface and near-bed views.
     *
     * # Errors
     * If it does not match the mesh.
     */
    load_views(bytes: Uint8Array | number[]): void;
    /**
     * Load one day's wind file (`<day>.wind.fdf`, #114): what floats moves with its windage of it.
     *
     * # Errors
     * If it does not match the mesh.
     */
    load_wind(bytes: Uint8Array | number[]): void;
    /**
     * The mesh: node coordinates (m, planar) and still-water depths (m),
     * counter-clockwise triangles as node triples (flat), open-sea edges and
     * handoff edges as node pairs (flat), each handoff edge's id, and the
     * horizontal diffusivity, m²/s.
     *
     * # Errors
     * If flat triangles or edges are incomplete, or handoff ids do not match.
     */
    constructor(x: Float64Array | number[], y: Float64Array | number[], depth: Float64Array | number[], triangles: Uint32Array | number[], open: Uint32Array | number[], handoff: Uint32Array | number[], handoff_id: Uint32Array | number[], start_time: number, seed: number, diffusivity: number);
    seed_flow_particles(n: number): void;
    /**
     * The areas each triangle lies in besides the mouth's, one bit mask per
     * triangle (bit 0, the mouth's, is `set_inside`'s), for #197's time scales.
     */
    set_areas(masks: Uint8Array | number[]): void;
    /**
     * Which triangles lie inside the mouth (#114), one flag (non-zero) per triangle.
     */
    set_inside(flags: Uint8Array | number[]): void;
    /**
     * Show the flow as net flow (tides filtered out) or moment by moment.
     * Only the flow particles change; parcels keep the real flow.
     */
    set_net_flow(on: boolean): void;
    /**
     * The horizontal diffusivity at each node, m²/s (the reach's geometry
     * `diffusivity_m2s`), in place of the one value given when made.
     *
     * # Errors
     * If there is not one value per node.
     */
    set_node_diffusivity(k: Float64Array | number[]): void;
    /**
     * The view the flow particles move in: 0 or 1 the depth mean, 2 the
     * surface view, 3 the near-bed view.
     */
    set_particle_view(view: number): void;
    /**
     * The bank type of each typed shore edge (#114): node pairs (flat) and
     * each one's type, an index into a floating substance's shores.
     */
    set_shores(edges: Uint32Array | number[], types: Uint8Array | number[]): void;
    /**
     * The waves' surface Stokes drift (m/s, east and north) at times `t`,
     * the same at every node flagged (non-zero) in `nodes` (#114).
     */
    set_stokes(t: Float64Array | number[], u: Float64Array | number[], v: Float64Array | number[], nodes: Uint8Array | number[]): void;
    /**
     * Tidal marsh and flats beside the mesh (#134), as the reach's geometry
     * lists them (docs/format.md, `storage`): per unit its mouth's node and
     * reach (m), and its table's rows: `rows[k]` rows each, levels (m, on the
     * mesh's datum) and volumes (m³) one after another in `levels` and
     * `volumes`. Units whose node or table does not fit are left out.
     */
    set_storage(nodes: Uint32Array | number[], reach: Float64Array | number[], rows: Uint32Array | number[], levels: Float64Array | number[], volumes: Float64Array | number[]): void;
    step_to(t: number): void;
    /**
     * The parcels' mass in each unit of storage beside the mesh, kg (#134).
     */
    stored_mass(): Float64Array;
    time(): number;
    /**
     * The water at a point (a triangle and two barycentric weights) at `t`:
     * speed, m/s, depth, m, temperature, °C, salinity (NaN where not known).
     */
    water_at(triangle: number, w1: number, w2: number, t: number): Float64Array;
}

/**
 * A mesh reach at one moment (`MeshEngine::frame`). Positions are a
 * triangle and two barycentric weights (flat), as for `MeshEngine`.
 */
export class MeshFrame {
    private constructor();
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Depth-averaged concentration where each parcel is, kg/m³.
     */
    readonly parcel_concentration: Float64Array;
    readonly parcel_triangle: Uint32Array;
    readonly parcel_weights: Float32Array;
    /**
     * Each flow particle's speed now, m/s.
     */
    readonly particle_speed: Float32Array;
    readonly particle_triangle: Uint32Array;
    readonly particle_weights: Float32Array;
    /**
     * The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
     */
    readonly values: Float32Array;
}

/**
 * Parcels and flow particles moving through a channel network (a network reach).
 *
 * Junctions and pools are indices from 0. Positions come back as an element
 * index and a fraction along it: channels first, then pools (index
 * `channels + pool`, fraction 0.5), for the UI to place on the map.
 */
export class NetworkEngine {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Release a pollutant that sticks to suspended sediment, by its
     * partition coefficient `kd` (L/kg): the share bound where it is released
     * settles and is scoured back up with the mud (fdmr-compute
     * `add_bound_release`). Returns that share. Load the quality days first.
     */
    add_bound_release(channel: number, fraction: number, length: number, start: number, duration: number, mass: number, substance: Substance, parcels: number, kd: number): number;
    /**
     * Release `substance` into channel `channel` at `fraction` along it.
     */
    add_release(channel: number, fraction: number, length: number, start: number, duration: number, mass: number, substance: Substance, parcels: number): void;
    clear_releases(): void;
    drift_frozen(dt: number): void;
    /**
     * Each channel's then each pool's concentration of a part now, kg/m³.
     */
    element_concentration(part: number): Float64Array;
    /**
     * Let go of the day files that end at or before `t`, s, the flow's too
     * where `flow`: the viewer holds only a window of days (#182).
     */
    forget_before(t: number, flow: boolean): void;
    /**
     * Everything a frame draws of this reach, each worked out once (#98):
     * the channels' velocities, the flow particles and parcels, and each
     * of `fields` where each flow particle is, `fields.len()` values per
     * particle; with `less_mean`, less each channel's (or pool's) own mean
     * over the days held (water level, specification 8.4).
     */
    frame(fields: string[], less_mean: boolean): NetworkFrame;
    /**
     * Load one day's channel file.
     *
     * # Errors
     * If it does not match the network.
     */
    load_channels(bytes: Uint8Array | number[]): void;
    /**
     * Load one day's link file.
     *
     * # Errors
     * If it does not match the network.
     */
    load_links(bytes: Uint8Array | number[]): void;
    /**
     * Load one day's junction and pool file.
     *
     * # Errors
     * If it does not match the network.
     */
    load_nodes(bytes: Uint8Array | number[]): void;
    /**
     * Load one day's water-quality file, to show its fields.
     *
     * # Errors
     * If it does not match the network.
     */
    load_quality(bytes: Uint8Array | number[]): void;
    /**
     * The network: each channel's upstream and downstream junction and length
     * (m), the junction count, the sea junctions, the pool count, and each
     * link's pool and junction. `dispersion` in m²/s.
     */
    constructor(up: Uint32Array | number[], down: Uint32Array | number[], length: Float64Array | number[], nodes: number, sea: Uint32Array | number[], pools: number, link_pool: Uint32Array | number[], link_node: Uint32Array | number[], start_time: number, seed: number, dispersion: number);
    seed_flow_particles(n: number): void;
    /**
     * The areas the network's water lies in, a bit mask (#197; `Region::visits`).
     */
    set_area(mask: number): void;
    /**
     * Each bank type's Manning's n, by its place in the library (#139): a
     * typed channel's n is its own and its banks' by wetted perimeter.
     */
    set_bank_manning(n: Float64Array | number[]): void;
    /**
     * Each channel's bank type, in channel order (an index into a floating
     * substance's shores, `Substance::shore`; negative for none).
     */
    set_banks(types: Int32Array | number[]): void;
    /**
     * Burial of what has settled in a pool, 1/s.
     */
    set_burial(rate: number): void;
    /**
     * Where another reach takes over part way along channels: for each cut,
     * its channel, its place along it (0 to 1 from the upstream end) and
     * whether the other reach's part is downstream (1) or upstream (0).
     */
    set_cuts(channels: Uint32Array | number[], at: Float64Array | number[], down: Uint8Array | number[]): void;
    /**
     * Channels another reach tracks (by index): parcels about to enter one are handed on.
     */
    set_handoff(channels: Uint32Array | number[]): void;
    /**
     * Each channel's Manning's n, in channel order, for the rate at which a
     * floating parcel meets the banks.
     */
    set_manning(n: Float64Array | number[]): void;
    /**
     * Where flow particles start, count every channel as at least `w` m
     * wide (placement only, never the physics).
     */
    set_min_seed_width(w: number): void;
    /**
     * Show the flow as net flow (tides filtered out) or moment by moment.
     * Only the flow particles change; parcels keep the real flow.
     */
    set_net_flow(on: boolean): void;
    /**
     * Exports that carry on into another reach: each a junction index, or a
     * pool as the number of junctions plus its index. Their outlets are
     * numbered in this order.
     */
    set_outlets(at: Uint32Array | number[]): void;
    /**
     * The kind of place every channel is, and each pool's (an index into a
     * substance's areal rates, `Substance::areal`; negative for none).
     */
    set_places(channel: number, pools: Int32Array | number[]): void;
    /**
     * Each pool's water surface, m² (the geometry's pools' `area_m2`): flow
     * particles then start over the pools too, by their share of the surface.
     */
    set_pool_areas(areas: Float64Array | number[]): void;
    /**
     * Pool `q`'s mapped water as points (flat lon, lat pairs) and the
     * horizontal mixing its particles drift at, m²/s: they wander over it,
     * for drawing.
     */
    set_pool_water(q: number, lonlat: Float64Array | number[], mixing: number): void;
    /**
     * The sediment's settling velocity, m/s (the reach's `sediment` entry), for bound releases.
     */
    set_settling(ws: number): void;
    /**
     * Each channel's water-surface width, m: flow particles then start evenly
     * over the water's surface rather than by volume, and settling divides
     * by the water's depth over it.
     */
    set_widths(widths: Float64Array | number[]): void;
    step_to(t: number): void;
    time(): number;
    /**
     * The water in `channel` at `t`: speed, m/s, depth, m, temperature, °C,
     * salinity (NaN where not known).
     */
    water_at(channel: number, t: number): Float64Array;
}

/**
 * A network reach at one moment (`NetworkEngine::frame`). Positions are an
 * element index and a fraction along it, as for `NetworkEngine`.
 */
export class NetworkFrame {
    private constructor();
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Concentration where each parcel is, kg/m³, in the order of the parcel positions.
     */
    readonly parcel_concentration: Float64Array;
    readonly parcel_element: Uint32Array;
    readonly parcel_fraction: Float32Array;
    readonly particle_element: Uint32Array;
    readonly particle_fraction: Float32Array;
    /**
     * Each flow particle's place on its pool's water, flat (lon, lat), `NaN`
     * for one not in a pool with mapped water.
     */
    readonly particle_pool: Float64Array;
    /**
     * The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
     */
    readonly values: Float32Array;
    /**
     * Each channel's mean velocity now, m/s, positive downstream.
     */
    readonly velocity: Float32Array;
}

/**
 * A region's reaches run together (`fdmr_compute::region`): the region steps
 * them, passes parcels and flow particles across every join, and keeps one
 * mass balance for them all. The joins are given as plain numbers: each reach
 * by the index its `add_` call returned.
 */
export class Region {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Add a mesh; returns its index.
     */
    add_mesh(m: MeshEngine): number;
    /**
     * Add a network (a canal if `canal`); returns its index.
     */
    add_network(n: NetworkEngine, canal: boolean): number;
    /**
     * Add a river reach, upstream ones first; returns its index.
     */
    add_river(e: Engine): number;
    /**
     * Stranded on the banks, kg, by bank type (`NetworkEngine::set_banks`).
     */
    ashore(): Float64Array;
    /**
     * The water traced back to where it came into the region so far (#196),
     * five numbers each: the reach's kind (0 a network, 1 a mesh) and index,
     * the junction (or pool, after the junctions) whose inflow it came in by
     * (-1 from the sea), when it came in (s) and its mass (kg).
     */
    came_from(): Float64Array;
    /**
     * A crossing of the join between network `net` and mesh `mesh` at (x, y)
     * on the mesh, back into `net` at junction `index` (`cut` false) or
     * through cut `index` (`cut` true). What crosses back enters at the nearest.
     */
    crossing_back(mesh: number, net: number, cut: boolean, index: number, x: number, y: number): void;
    /**
     * What network `net` passes on through cut `k` enters mesh `mesh` at (x, y), m.
     */
    cut_out(net: number, k: number, mesh: number, x: number, y: number): void;
    /**
     * Drift every reach's flow particles `dt` s with time held, passing them across the joins.
     */
    drift_frozen(dt: number): void;
    /**
     * Mesh `mesh`'s handoff edge `edge` (its id) passes to network `net`.
     */
    edge(mesh: number, edge: number, net: number): void;
    /**
     * How much of a part of what was released is in the water now (kg, or a
     * count): 0 the substance itself, 1 and 2 its companions
     * (`Substance::companion`), 4 the oxygen deficit it has left, 5 the
     * substance dissolved (not bound to sediment).
     */
    in_water_part(part: number): number;
    /**
     * What network `net` passes on at junction `node` enters mesh `mesh` at (x, y), m.
     */
    junction_out(net: number, node: number, mesh: number, x: number, y: number): void;
    /**
     * Every reach's mass together, kg (`RegionBalance`).
     */
    mass_balance(): RegionBalance;
    /**
     * The mass in the water of the networks and meshes, whenever released,
     * kg: traced backward, with `came_from` and what was lost at a join, all
     * that was released.
     */
    mass_in_water_back(): number;
    /**
     * Mesh `mesh`'s handoff edge `edge` (its id) passes to mesh `to`, at the
     * same point: two meshes meeting along a line (#113).
     */
    mesh_edge(mesh: number, edge: number, to: number): void;
    constructor();
    /**
     * Network `net`'s outlet `k` (its `set_outlets` order) feeds network `to` at junction `node`.
     */
    outlet(net: number, k: number, to: number, node: number): void;
    /**
     * River `from` hands on to a reach that is not here: what passes its end is lost at the join.
     */
    river_lost(from: number): void;
    /**
     * River `from` divides in two: `share_a` (0 to 1) of what passes its end
     * enters river `a` at `a_at_m` m along it, the rest river `b` at `b_at_m`.
     */
    river_split(from: number, a: number, a_at_m: number, b: number, b_at_m: number, share_a: number): void;
    /**
     * What passes the end of river `from` enters network `to` at the head of `channel`.
     */
    river_to_network(from: number, to: number, channel: number): void;
    /**
     * What passes the end of river `from` enters river `to`, `at_m` m along it.
     */
    river_to_river(from: number, to: number, at_m: number): void;
    /**
     * Every reach's concentrations are of this part (as `in_water_part`).
     */
    set_shown(part: number): void;
    /**
     * Skimmers recover floating oil from `start`, s, at `capacity` kg/s,
     * wherever it is afloat (0 for none).
     */
    set_skimming(start: number, capacity: number): void;
    /**
     * Run the networks and meshes back in time to `t` together (#196):
     * where the water at each parcel was before, and where it came into the
     * region (`came_from`). Build the reaches at the later time for it.
     *
     * # Errors
     * If any material reached a join without support for its sediment-bound phase.
     */
    step_back_to(t: number): void;
    /**
     * Run every reach on to `t` together. An unsupported phase transfer
     * fails explicitly; `mass_balance` retains the censored mass for inspection.
     *
     * # Errors
     * If any material reached a join without support for its sediment-bound phase.
     */
    step_to(t: number): void;
    /**
     * Each mesh's strandings, where and when each parcel first stranded
     * (lon-free mesh coordinates, m): x, y, t, kg in fours, mesh by mesh in
     * the order they were added, each preceded by its count (#114).
     */
    strandings(): Float64Array;
    time(): number;
    /**
     * The parcels' time scales in each area (#197; `fdmr_math::visits`):
     * `VISIT_FIELDS` numbers per area, area by area: parcels that came in,
     * of them those that left, came back, are inside now, are still in the
     * region's water; the mean residence and exposure time, s (residence
     * not yet ended counted to now); the median residence time (NaN if it
     * falls among those not yet left) and exposure time so far, s; the
     * 90th percentiles of the same; and the return coefficient (NaN for none).
     */
    visits(): Float64Array;
}

/**
 * Every reach's mass together, kg. Mass handed from one reach to the next is
 * counted once.
 */
export class RegionBalance {
    private constructor();
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Of `in_water`, what floats (an oil's slick).
     */
    readonly afloat: number;
    /**
     * Settled in a pool and buried under the bed.
     */
    readonly buried: number;
    /**
     * Carried on down the canals beyond the map.
     */
    readonly canal_exported: number;
    /**
     * In the export canals.
     */
    readonly canal_in_water: number;
    /**
     * Broken down (decay).
     */
    readonly decayed: number;
    /**
     * Taken by a network's other diversions.
     */
    readonly diverted: number;
    /**
     * That has come inside a mesh's mouth since it was released.
     */
    readonly entered: number;
    /**
     * Taken by a network's named exports (the pumps), not carried on into a canal.
     */
    readonly exported: number;
    /**
     * In the water, every reach but the canals.
     */
    readonly in_water: number;
    /**
     * In the water inside a mesh's mouth now (#114: in the Bay).
     */
    readonly inside: number;
    /**
     * Lost at a join: handed on where no reach could take it.
     */
    readonly lost_at_join: number;
    /**
     * Out of a mesh to the open ocean.
     */
    readonly mesh_to_sea: number;
    /**
     * Bound to sediment and settled on a network's bed.
     */
    readonly on_bed: number;
    /**
     * Past the end of a river that hands on to nothing.
     */
    readonly past_end: number;
    /**
     * Skimmed off the surface.
     */
    readonly recovered: number;
    /**
     * Released so far.
     */
    readonly released: number;
    /**
     * Evaporated (an oil).
     */
    readonly to_air: number;
    /**
     * Out of a network at its sea boundary.
     */
    readonly to_sea: number;
    /**
     * False if material was lost at a join or its phase could not be transported.
     * True only establishes handoff completeness, not forecast accuracy.
     */
    readonly transport_complete: boolean;
    /**
     * Censored at an unsupported sediment-bound transfer, kg. This is
     * unmodelled mass, not a prediction of physical removal.
     */
    readonly unsupported_at_join: number;
    /**
     * Taken up where it was, by the kind of place.
     */
    readonly uptake: number;
}

/**
 * A river reach at one moment (`Engine::frame`).
 */
export class RiverFrame {
    private constructor();
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Parcels in the water: concentration where each is, kg/m³.
     */
    readonly parcel_concentration: Float64Array;
    /**
     * Parcels in the water: chainage, m.
     */
    readonly parcel_x: Float64Array;
    /**
     * Flow particles' lateral position, -1..1.
     */
    readonly particle_lateral: Float32Array;
    /**
     * Flow particles' speed, m/s.
     */
    readonly particle_speed: Float64Array;
    /**
     * Flow particles' chainage, m.
     */
    readonly particle_x: Float64Array;
    /**
     * The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
     */
    readonly values: Float32Array;
}

/**
 * What a release is (#32): what happens to it besides being carried
 * (`fdmr_math::fate::Weathering`). Built by the worker from the substance
 * library, with each rate worked out for the water where it is released.
 */
export class Substance {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * In a place of kind `kind` (`NetworkEngine::set_places`), it is taken
     * up at `rate` m/s over the water's depth.
     */
    areal(kind: number, rate: number): void;
    /**
     * A containment boom where it is released, holding it while the current
     * there stays below `speed` m/s.
     */
    boom(speed: number): void;
    /**
     * Companion `i` (0 or 1), released at `per_carrier` per kg of it, lost at
     * `rate` 1/s, taking `oxygen` kg of oxygen per unit lost.
     */
    companion(i: number, per_carrier: number, rate: number, oxygen: number): void;
    /**
     * It forms an emulsion (#137): once `onset` of it has evaporated it
     * takes up water by Mackay's law, up to `y_max` (`fate::emulsify`).
     */
    emulsifies(onset: number, y_max: number): void;
    /**
     * It evaporates by Fingas's law (`fate::Evaporation`): logarithmic or
     * square-root in time, `a + b T` percent, at `temperature` °C, up to `most`.
     */
    evaporates(logarithmic: boolean, a: number, b: number, temperature: number, most: number): void;
    /**
     * It floats: it can strand on the banks (`shore`).
     */
    floats(): void;
    /**
     * Its uptake in places of kind `kind` follows the water's temperature
     * along its path (#137): `k20` m/s at 20 °C, `theta`.
     */
    follows_areal(kind: number, k20: number, theta: number): void;
    /**
     * Its carrier's breakdown follows the water's temperature along its
     * path (#137): `k20` 1/s at 20 °C, temperature factor `theta`.
     */
    follows_carrier(k20: number, theta: number): void;
    /**
     * Companion `i`'s loss follows the water along its path (#137): first
     * order, `k20` 1/s at 20 °C and `theta`; or, with `bacteria`, Mancini's
     * die-off with the temperature, salinity and sunlight there.
     */
    follows_companion(i: number, bacteria: boolean, k20: number, theta: number): void;
    /**
     * Its evaporation follows the water's temperature along its path (#137).
     */
    follows_evaporation(): void;
    /**
     * Its reaeration follows the speed, depth and temperature along its
     * path (#137), with temperature factor `theta`.
     */
    follows_reaeration(theta: number): void;
    /**
     * Its windage is a leeway (#114): no Stokes drift is added to it.
     */
    leeway(): void;
    /**
     * A substance that breaks down at `half_life` s (`NaN` or 0 for none).
     */
    constructor(half_life: number);
    /**
     * At bank type `ty`, it strands at `stick` of its meetings with the bank
     * and is taken back at a half-life of `refloat` s (`NaN` or 0: it stays).
     */
    shore(ty: number, stick: number, refloat: number): void;
    /**
     * Its bacteria die faster in sunlight (#137): the sun reckoned at `lat`,
     * `lon` degrees, `clear` of the clear-sky light reaching the water, and
     * the light's extinction `ke0` + `ke_per_ssc` SSC, 1/m (SSC in mg/L).
     */
    sunlit(lat: number, lon: number, clear: number, ke0: number, ke_per_ssc: number): void;
    /**
     * Its breakdown takes `per_kg` kg of oxygen per kg from the water, which
     * the air restores at `reaeration` 1/s.
     */
    takes_oxygen(per_kg: number, reaeration: number): void;
    /**
     * What floats moves with this share of the wind at 10 m besides the
     * surface current, each parcel its own between `low` and `high` (#114).
     */
    windage(low: number, high: number): void;
}

/**
 * A first-order rate at `t_c` °C from its rate at 20 °C (`fate::arrhenius`).
 */
export function arrhenius(k20: number, theta: number, t_c: number): number;

/**
 * Bacteria die-off, 1/s (`fate::bacteria_die_off`), with the day's mean
 * light at the surface in W/m².
 */
export function bacteria_die_off(t_c: number, seawater_pct: number, light_w_m2: number, ke: number, h: number): number;

/**
 * Burial of what has settled, 1/s (`fate::burial_rate`).
 */
export function burial_rate(accretion: number, mixed: number): number;

/**
 * Clear-sky shortwave radiation at the surface, W/m², at `lat`, `lon` at
 * `t` s UTC (`fate::clear_sky_shortwave`).
 */
export function clear_sky_shortwave(lat: number, lon: number, t: number): number;

/**
 * A skimmer's effective recovery, m³/s, from its rated throughput, m³/h,
 * and the share of it that is oil (`fate::effective_recovery`).
 */
export function effective_recovery(rated_m3_h: number, efficiency: number): number;

/**
 * The fraction of an oil evaporated by `age` s (`fate::Evaporation`).
 */
export function evaporated_fraction(logarithmic: boolean, a: number, b: number, temperature: number, most: number, age: number): number;

/**
 * The age, s, at which an oil has evaporated `onset` of its mass, when its
 * emulsion starts (`fate::Evaporation::age_at`); 0 for no evaporation law.
 */
export function oil_emulsion_onset(logarithmic: boolean, a: number, b: number, temperature: number, most: number, onset: number): number;

/**
 * Oxygen at saturation in fresh water, mg/L (`fate::oxygen_saturation`).
 */
export function oxygen_saturation(t_c: number): number;

/**
 * O'Connor and Dobbins's reaeration rate at 20 °C, 1/s (`fate::reaeration`).
 */
export function reaeration(u: number, h: number): number;

export type InitInput = RequestInfo | URL | Response | BufferSource | WebAssembly.Module;

export interface InitOutput {
    readonly memory: WebAssembly.Memory;
    readonly __wbg_engine_free: (a: number, b: number) => void;
    readonly __wbg_get_meshframe_parcel_concentration: (a: number) => [number, number];
    readonly __wbg_get_meshframe_parcel_triangle: (a: number) => [number, number];
    readonly __wbg_get_meshframe_parcel_weights: (a: number) => [number, number];
    readonly __wbg_get_meshframe_particle_speed: (a: number) => [number, number];
    readonly __wbg_get_meshframe_particle_triangle: (a: number) => [number, number];
    readonly __wbg_get_meshframe_particle_weights: (a: number) => [number, number];
    readonly __wbg_get_meshframe_values: (a: number) => [number, number];
    readonly __wbg_get_networkframe_parcel_concentration: (a: number) => [number, number];
    readonly __wbg_get_networkframe_parcel_element: (a: number) => [number, number];
    readonly __wbg_get_networkframe_parcel_fraction: (a: number) => [number, number];
    readonly __wbg_get_networkframe_particle_element: (a: number) => [number, number];
    readonly __wbg_get_networkframe_particle_fraction: (a: number) => [number, number];
    readonly __wbg_get_networkframe_particle_pool: (a: number) => [number, number];
    readonly __wbg_get_networkframe_values: (a: number) => [number, number];
    readonly __wbg_get_networkframe_velocity: (a: number) => [number, number];
    readonly __wbg_get_regionbalance_afloat: (a: number) => number;
    readonly __wbg_get_regionbalance_buried: (a: number) => number;
    readonly __wbg_get_regionbalance_canal_exported: (a: number) => number;
    readonly __wbg_get_regionbalance_canal_in_water: (a: number) => number;
    readonly __wbg_get_regionbalance_decayed: (a: number) => number;
    readonly __wbg_get_regionbalance_diverted: (a: number) => number;
    readonly __wbg_get_regionbalance_entered: (a: number) => number;
    readonly __wbg_get_regionbalance_exported: (a: number) => number;
    readonly __wbg_get_regionbalance_in_water: (a: number) => number;
    readonly __wbg_get_regionbalance_inside: (a: number) => number;
    readonly __wbg_get_regionbalance_lost_at_join: (a: number) => number;
    readonly __wbg_get_regionbalance_mesh_to_sea: (a: number) => number;
    readonly __wbg_get_regionbalance_on_bed: (a: number) => number;
    readonly __wbg_get_regionbalance_past_end: (a: number) => number;
    readonly __wbg_get_regionbalance_recovered: (a: number) => number;
    readonly __wbg_get_regionbalance_released: (a: number) => number;
    readonly __wbg_get_regionbalance_to_air: (a: number) => number;
    readonly __wbg_get_regionbalance_to_sea: (a: number) => number;
    readonly __wbg_get_regionbalance_transport_complete: (a: number) => number;
    readonly __wbg_get_regionbalance_unsupported_at_join: (a: number) => number;
    readonly __wbg_get_regionbalance_uptake: (a: number) => number;
    readonly __wbg_get_riverframe_parcel_concentration: (a: number) => [number, number];
    readonly __wbg_get_riverframe_parcel_x: (a: number) => [number, number];
    readonly __wbg_get_riverframe_particle_lateral: (a: number) => [number, number];
    readonly __wbg_get_riverframe_particle_speed: (a: number) => [number, number];
    readonly __wbg_get_riverframe_particle_x: (a: number) => [number, number];
    readonly __wbg_get_riverframe_values: (a: number) => [number, number];
    readonly __wbg_meshengine_free: (a: number, b: number) => void;
    readonly __wbg_meshframe_free: (a: number, b: number) => void;
    readonly __wbg_networkengine_free: (a: number, b: number) => void;
    readonly __wbg_networkframe_free: (a: number, b: number) => void;
    readonly __wbg_region_free: (a: number, b: number) => void;
    readonly __wbg_regionbalance_free: (a: number, b: number) => void;
    readonly __wbg_riverframe_free: (a: number, b: number) => void;
    readonly __wbg_substance_free: (a: number, b: number) => void;
    readonly arrhenius: (a: number, b: number, c: number) => number;
    readonly bacteria_die_off: (a: number, b: number, c: number, d: number, e: number) => number;
    readonly burial_rate: (a: number, b: number) => number;
    readonly clear_sky_shortwave: (a: number, b: number, c: number) => number;
    readonly effective_recovery: (a: number, b: number) => number;
    readonly engine_add_release: (a: number, b: number, c: number, d: number, e: number, f: number, g: number) => number;
    readonly engine_drift_frozen: (a: number, b: number) => void;
    readonly engine_element_concentration: (a: number, b: number) => [number, number];
    readonly engine_forget_before: (a: number, b: number, c: number) => void;
    readonly engine_frame: (a: number, b: number, c: number, d: number) => number;
    readonly engine_length: (a: number) => number;
    readonly engine_load_day: (a: number, b: number, c: number) => [number, number];
    readonly engine_load_quality: (a: number, b: number, c: number) => [number, number];
    readonly engine_new: (a: number, b: number, c: number, d: number, e: number, f: number) => number;
    readonly engine_seed_flow_particles: (a: number, b: number) => void;
    readonly engine_set_widths: (a: number, b: number, c: number) => [number, number];
    readonly engine_step_to: (a: number, b: number) => void;
    readonly engine_time: (a: number) => number;
    readonly engine_water_at: (a: number, b: number, c: number) => [number, number];
    readonly evaporated_fraction: (a: number, b: number, c: number, d: number, e: number, f: number) => number;
    readonly meshengine_add_release: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number, j: number) => number;
    readonly meshengine_clear_releases: (a: number) => void;
    readonly meshengine_drift_frozen: (a: number, b: number) => void;
    readonly meshengine_element_concentration: (a: number, b: number) => [number, number];
    readonly meshengine_forget_before: (a: number, b: number, c: number) => void;
    readonly meshengine_frame: (a: number, b: number, c: number, d: number) => number;
    readonly meshengine_load_day: (a: number, b: number, c: number) => [number, number];
    readonly meshengine_load_layers: (a: number, b: number, c: number) => [number, number];
    readonly meshengine_load_quality: (a: number, b: number, c: number) => [number, number];
    readonly meshengine_load_views: (a: number, b: number, c: number) => [number, number];
    readonly meshengine_load_wind: (a: number, b: number, c: number) => [number, number];
    readonly meshengine_new: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number, j: number, k: number, l: number, m: number, n: number, o: number, p: number, q: number) => [number, number, number];
    readonly meshengine_seed_flow_particles: (a: number, b: number) => void;
    readonly meshengine_set_areas: (a: number, b: number, c: number) => void;
    readonly meshengine_set_inside: (a: number, b: number, c: number) => void;
    readonly meshengine_set_net_flow: (a: number, b: number) => void;
    readonly meshengine_set_node_diffusivity: (a: number, b: number, c: number) => [number, number];
    readonly meshengine_set_particle_view: (a: number, b: number) => void;
    readonly meshengine_set_shores: (a: number, b: number, c: number, d: number, e: number) => void;
    readonly meshengine_set_stokes: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number) => void;
    readonly meshengine_set_storage: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number, j: number, k: number) => void;
    readonly meshengine_step_to: (a: number, b: number) => void;
    readonly meshengine_stored_mass: (a: number) => [number, number];
    readonly meshengine_time: (a: number) => number;
    readonly meshengine_water_at: (a: number, b: number, c: number, d: number, e: number) => [number, number];
    readonly networkengine_add_bound_release: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number, j: number) => number;
    readonly networkengine_add_release: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number) => void;
    readonly networkengine_clear_releases: (a: number) => void;
    readonly networkengine_drift_frozen: (a: number, b: number) => void;
    readonly networkengine_element_concentration: (a: number, b: number) => [number, number];
    readonly networkengine_forget_before: (a: number, b: number, c: number) => void;
    readonly networkengine_frame: (a: number, b: number, c: number, d: number) => number;
    readonly networkengine_load_channels: (a: number, b: number, c: number) => [number, number];
    readonly networkengine_load_links: (a: number, b: number, c: number) => [number, number];
    readonly networkengine_load_nodes: (a: number, b: number, c: number) => [number, number];
    readonly networkengine_load_quality: (a: number, b: number, c: number) => [number, number];
    readonly networkengine_new: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number, j: number, k: number, l: number, m: number, n: number, o: number, p: number, q: number) => number;
    readonly networkengine_seed_flow_particles: (a: number, b: number) => void;
    readonly networkengine_set_area: (a: number, b: number) => void;
    readonly networkengine_set_bank_manning: (a: number, b: number, c: number) => void;
    readonly networkengine_set_banks: (a: number, b: number, c: number) => void;
    readonly networkengine_set_burial: (a: number, b: number) => void;
    readonly networkengine_set_cuts: (a: number, b: number, c: number, d: number, e: number, f: number, g: number) => void;
    readonly networkengine_set_handoff: (a: number, b: number, c: number) => void;
    readonly networkengine_set_manning: (a: number, b: number, c: number) => void;
    readonly networkengine_set_min_seed_width: (a: number, b: number) => void;
    readonly networkengine_set_net_flow: (a: number, b: number) => void;
    readonly networkengine_set_outlets: (a: number, b: number, c: number) => void;
    readonly networkengine_set_places: (a: number, b: number, c: number, d: number) => void;
    readonly networkengine_set_pool_areas: (a: number, b: number, c: number) => void;
    readonly networkengine_set_pool_water: (a: number, b: number, c: number, d: number, e: number) => void;
    readonly networkengine_set_settling: (a: number, b: number) => void;
    readonly networkengine_set_widths: (a: number, b: number, c: number) => void;
    readonly networkengine_step_to: (a: number, b: number) => void;
    readonly networkengine_time: (a: number) => number;
    readonly networkengine_water_at: (a: number, b: number, c: number) => [number, number];
    readonly oil_emulsion_onset: (a: number, b: number, c: number, d: number, e: number, f: number) => number;
    readonly oxygen_saturation: (a: number) => number;
    readonly reaeration: (a: number, b: number) => number;
    readonly region_add_mesh: (a: number, b: number) => number;
    readonly region_add_network: (a: number, b: number, c: number) => number;
    readonly region_add_river: (a: number, b: number) => number;
    readonly region_ashore: (a: number) => [number, number];
    readonly region_came_from: (a: number) => [number, number];
    readonly region_crossing_back: (a: number, b: number, c: number, d: number, e: number, f: number, g: number) => void;
    readonly region_cut_out: (a: number, b: number, c: number, d: number, e: number, f: number) => void;
    readonly region_drift_frozen: (a: number, b: number) => void;
    readonly region_edge: (a: number, b: number, c: number, d: number) => void;
    readonly region_in_water_part: (a: number, b: number) => number;
    readonly region_junction_out: (a: number, b: number, c: number, d: number, e: number, f: number) => void;
    readonly region_mass_balance: (a: number) => number;
    readonly region_mass_in_water_back: (a: number) => number;
    readonly region_mesh_edge: (a: number, b: number, c: number, d: number) => void;
    readonly region_new: () => number;
    readonly region_outlet: (a: number, b: number, c: number, d: number, e: number) => void;
    readonly region_river_lost: (a: number, b: number) => void;
    readonly region_river_split: (a: number, b: number, c: number, d: number, e: number, f: number, g: number) => void;
    readonly region_river_to_network: (a: number, b: number, c: number, d: number) => void;
    readonly region_river_to_river: (a: number, b: number, c: number, d: number) => void;
    readonly region_set_shown: (a: number, b: number) => void;
    readonly region_set_skimming: (a: number, b: number, c: number) => void;
    readonly region_step_back_to: (a: number, b: number) => [number, number];
    readonly region_step_to: (a: number, b: number) => [number, number];
    readonly region_strandings: (a: number) => [number, number];
    readonly region_time: (a: number) => number;
    readonly region_visits: (a: number) => [number, number];
    readonly substance_areal: (a: number, b: number, c: number) => void;
    readonly substance_boom: (a: number, b: number) => void;
    readonly substance_companion: (a: number, b: number, c: number, d: number, e: number) => void;
    readonly substance_emulsifies: (a: number, b: number, c: number) => void;
    readonly substance_evaporates: (a: number, b: number, c: number, d: number, e: number, f: number) => void;
    readonly substance_floats: (a: number) => void;
    readonly substance_follows_areal: (a: number, b: number, c: number, d: number) => void;
    readonly substance_follows_carrier: (a: number, b: number, c: number) => void;
    readonly substance_follows_companion: (a: number, b: number, c: number, d: number, e: number) => void;
    readonly substance_follows_evaporation: (a: number) => void;
    readonly substance_follows_reaeration: (a: number, b: number) => void;
    readonly substance_leeway: (a: number) => void;
    readonly substance_new: (a: number) => number;
    readonly substance_shore: (a: number, b: number, c: number, d: number) => void;
    readonly substance_sunlit: (a: number, b: number, c: number, d: number, e: number, f: number) => void;
    readonly substance_takes_oxygen: (a: number, b: number, c: number) => void;
    readonly substance_windage: (a: number, b: number, c: number) => void;
    readonly __wbindgen_malloc: (a: number, b: number) => number;
    readonly __wbindgen_realloc: (a: number, b: number, c: number, d: number) => number;
    readonly __wbindgen_free: (a: number, b: number, c: number) => void;
    readonly __wbindgen_externrefs: WebAssembly.Table;
    readonly __externref_table_alloc: () => number;
    readonly __externref_drop_slice: (a: number, b: number) => void;
    readonly __externref_table_dealloc: (a: number) => void;
    readonly __wbindgen_start: () => void;
}

export type SyncInitInput = BufferSource | WebAssembly.Module;

/**
 * Instantiates the given `module`, which can either be bytes or
 * a precompiled `WebAssembly.Module`.
 *
 * @param {{ module: SyncInitInput }} module - Passing `SyncInitInput` directly is deprecated.
 *
 * @returns {InitOutput}
 */
export function initSync(module: { module: SyncInitInput } | SyncInitInput): InitOutput;

/**
 * If `module_or_path` is {RequestInfo} or {URL}, makes a request and
 * for everything else, calls `WebAssembly.instantiate` directly.
 *
 * @param {{ module_or_path: InitInput | Promise<InitInput> }} module_or_path - Passing `InitInput` directly is deprecated.
 *
 * @returns {Promise<InitOutput>}
 */
export default function __wbg_init (module_or_path?: { module_or_path: InitInput | Promise<InitInput> } | InitInput | Promise<InitInput>): Promise<InitOutput>;
