/* @ts-self-types="./fdmr_wasm.d.ts" */

export class Engine {
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        EngineFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_engine_free(ptr, 0);
    }
    /**
     * Add a release of `substance` (`Substance`). Returns its index.
     * @param {number} x
     * @param {number} start
     * @param {number} duration
     * @param {number} mass
     * @param {Substance} substance
     * @param {number} parcels
     * @returns {number}
     */
    add_release(x, start, duration, mass, substance, parcels) {
        _assertClass(substance, Substance);
        const ret = wasm.engine_add_release(this.__wbg_ptr, x, start, duration, mass, substance.__wbg_ptr, parcels);
        return ret >>> 0;
    }
    /**
     * @param {number} dt
     */
    drift_frozen(dt) {
        wasm.engine_drift_frozen(this.__wbg_ptr, dt);
    }
    /**
     * Each element's concentration of a part (`Region::in_water_part`'s
     * numbers) now, kg/m³ (a count per m³ for bacteria).
     * @param {number} part
     * @returns {Float64Array}
     */
    element_concentration(part) {
        const ret = wasm.engine_element_concentration(this.__wbg_ptr, part);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * Let go of the day files that end at or before `t`, s, the flow's too
     * where `flow`: the viewer holds only a window of days (#182).
     * @param {number} t
     * @param {boolean} flow
     */
    forget_before(t, flow) {
        wasm.engine_forget_before(this.__wbg_ptr, t, flow);
    }
    /**
     * Everything a frame draws of this reach, each worked out once (#98):
     * the flow particles, the parcels, and each of `fields` (water-quality
     * fields) where each flow particle is, `fields.len()` values per
     * particle; with `less_mean`, less each element's own mean over the
     * days held (water level, specification 8.4).
     * @param {string[]} fields
     * @param {boolean} less_mean
     * @returns {RiverFrame}
     */
    frame(fields, less_mean) {
        const val2 = +less_mean;
        const ptr0 = passArrayJsValueToWasm0(fields, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.engine_frame(this.__wbg_ptr, ptr0, len0, val2);
        return RiverFrame.__wrap(ret);
    }
    /**
     * @returns {number}
     */
    length() {
        const ret = wasm.engine_length(this.__wbg_ptr);
        return ret;
    }
    /**
     * Load one day's field file, as fetched.
     *
     * # Errors
     * If the bytes are not a field file for this reach.
     * @param {Uint8Array | number[]} bytes
     */
    load_day(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.engine_load_day(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Load one day's water-quality file (such as the river's temperature).
     *
     * # Errors
     * If it does not match the reach.
     * @param {Uint8Array | number[]} bytes
     */
    load_quality(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.engine_load_quality(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * A 1D reach from element start and end chainages, m, upstream to downstream.
     * @param {Float64Array | number[]} starts
     * @param {Float64Array | number[]} ends
     * @param {number} start_time
     * @param {number} seed
     */
    constructor(starts, ends, start_time, seed) {
        const val3 = +start_time;
        const val4 = +seed;
        let ptr0, len0, ptr1, len1;
        try {
            ptr0 = passArrayF64ToWasm0(starts, wasm.__wbindgen_malloc);
            len0 = WASM_VECTOR_LEN;
            ptr1 = passArrayF64ToWasm0(ends, wasm.__wbindgen_malloc);
            len1 = WASM_VECTOR_LEN;
        } catch (e) {
            if (ptr1) { wasm.__wbindgen_free(ptr1, len1 * 8, 8); }
            if (ptr0) { wasm.__wbindgen_free(ptr0, len0 * 8, 8); }
            throw e;
        }
        const ret = wasm.engine_new(ptr0, len0, ptr1, len1, val3, val4);
        this.__wbg_ptr = ret;
        EngineFinalization.register(this, this.__wbg_ptr, this);
        return this;
    }
    /**
     * @param {number} n
     */
    seed_flow_particles(n) {
        wasm.engine_seed_flow_particles(this.__wbg_ptr, n);
    }
    /**
     * Each element's water-surface width, m (the geometry's `width_m`): with
     * a published `lateral_mixing`, parcels spread by the cross-channel shear.
     *
     * # Errors
     * If there is not one width per element.
     * @param {Float64Array | number[]} widths
     */
    set_widths(widths) {
        const ptr0 = passArrayF64ToWasm0(widths, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.engine_set_widths(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * @param {number} t
     */
    step_to(t) {
        wasm.engine_step_to(this.__wbg_ptr, t);
    }
    /**
     * @returns {number}
     */
    time() {
        const ret = wasm.engine_time(this.__wbg_ptr);
        return ret;
    }
    /**
     * The water at chainage `x` at `t`: speed, m/s, depth, m, temperature,
     * °C, salinity (NaN where not known).
     * @param {number} x
     * @param {number} t
     * @returns {Float64Array}
     */
    water_at(x, t) {
        const ret = wasm.engine_water_at(this.__wbg_ptr, x, t);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
}
if (Symbol.dispose) Engine.prototype[Symbol.dispose] = Engine.prototype.free;

/**
 * A 2D mesh reach (such as a bay), tracked by `fdmr_compute::mesh`.
 *
 * Positions come back as a triangle index and two barycentric weights, for
 * its second and third nodes, for the UI to place on the map.
 */
export class MeshEngine {
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        MeshEngineFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_meshengine_free(ptr, 0);
    }
    /**
     * Release at a point given as a triangle and two barycentric weights,
     * moving in `view` (issue #111): 0 as its substance takes (what floats
     * in the surface view, the rest in the depth mean), 1 the depth mean, 2
     * the surface view, 3 the near-bed view. False if the point is off the mesh.
     * @param {number} triangle
     * @param {number} w1
     * @param {number} w2
     * @param {number} start
     * @param {number} duration
     * @param {number} mass
     * @param {Substance} substance
     * @param {number} parcels
     * @param {number} view
     * @returns {boolean}
     */
    add_release(triangle, w1, w2, start, duration, mass, substance, parcels, view) {
        _assertClass(substance, Substance);
        const ret = wasm.meshengine_add_release(this.__wbg_ptr, triangle, w1, w2, start, duration, mass, substance.__wbg_ptr, parcels, view);
        return ret !== 0;
    }
    clear_releases() {
        wasm.meshengine_clear_releases(this.__wbg_ptr);
    }
    /**
     * @param {number} dt
     */
    drift_frozen(dt) {
        wasm.meshengine_drift_frozen(this.__wbg_ptr, dt);
    }
    /**
     * Each node's concentration of a part now, kg/m³ (the highest of the
     * triangles around it).
     * @param {number} part
     * @returns {Float64Array}
     */
    element_concentration(part) {
        const ret = wasm.meshengine_element_concentration(this.__wbg_ptr, part);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * Let go of the day files that end at or before `t`, s, the flow's too
     * where `flow`: the viewer holds only a window of days (#182).
     * @param {number} t
     * @param {boolean} flow
     */
    forget_before(t, flow) {
        wasm.meshengine_forget_before(this.__wbg_ptr, t, flow);
    }
    /**
     * Everything a frame draws of this reach, each worked out once (#98):
     * the flow particles with their speeds, the parcels, and each of
     * `fields` where each flow particle is, `fields.len()` values per
     * particle; with `less_mean`, less each node's own mean over the days
     * held (water level, specification 8.4).
     * @param {string[]} fields
     * @param {boolean} less_mean
     * @returns {MeshFrame}
     */
    frame(fields, less_mean) {
        const val2 = +less_mean;
        const ptr0 = passArrayJsValueToWasm0(fields, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.meshengine_frame(this.__wbg_ptr, ptr0, len0, val2);
        return MeshFrame.__wrap(ret);
    }
    /**
     * Load one day's file.
     *
     * # Errors
     * If it does not match the mesh.
     * @param {Uint8Array | number[]} bytes
     */
    load_day(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.meshengine_load_day(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Load one day's layered water-quality file (`<day>.layers.fdf`), to show
     * a layer: layer `k` of a field is then asked for as `<field>@<k>`,
     * layers counted from 0 at the surface.
     *
     * # Errors
     * If it does not match the mesh.
     * @param {Uint8Array | number[]} bytes
     */
    load_layers(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.meshengine_load_layers(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Load one day's water-quality file, to show its fields.
     *
     * # Errors
     * If it does not match the mesh.
     * @param {Uint8Array | number[]} bytes
     */
    load_quality(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.meshengine_load_quality(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Load one day's views file (`<day>.views.fdf`, issue #111): the currents
     * in the surface and near-bed views.
     *
     * # Errors
     * If it does not match the mesh.
     * @param {Uint8Array | number[]} bytes
     */
    load_views(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.meshengine_load_views(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Load one day's wind file (`<day>.wind.fdf`, #114): what floats moves with its windage of it.
     *
     * # Errors
     * If it does not match the mesh.
     * @param {Uint8Array | number[]} bytes
     */
    load_wind(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.meshengine_load_wind(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * The mesh: node coordinates (m, planar) and still-water depths (m),
     * counter-clockwise triangles as node triples (flat), open-sea edges and
     * handoff edges as node pairs (flat), each handoff edge's id, and the
     * horizontal diffusivity, m²/s.
     *
     * # Errors
     * If flat triangles or edges are incomplete, or handoff ids do not match.
     * @param {Float64Array | number[]} x
     * @param {Float64Array | number[]} y
     * @param {Float64Array | number[]} depth
     * @param {Uint32Array | number[]} triangles
     * @param {Uint32Array | number[]} open
     * @param {Uint32Array | number[]} handoff
     * @param {Uint32Array | number[]} handoff_id
     * @param {number} start_time
     * @param {number} seed
     * @param {number} diffusivity
     */
    constructor(x, y, depth, triangles, open, handoff, handoff_id, start_time, seed, diffusivity) {
        const val8 = +start_time;
        const val9 = +seed;
        const val10 = +diffusivity;
        let ptr0, len0, ptr1, len1, ptr2, len2, ptr3, len3, ptr4, len4, ptr5, len5, ptr6, len6;
        try {
            ptr0 = passArrayF64ToWasm0(x, wasm.__wbindgen_malloc);
            len0 = WASM_VECTOR_LEN;
            ptr1 = passArrayF64ToWasm0(y, wasm.__wbindgen_malloc);
            len1 = WASM_VECTOR_LEN;
            ptr2 = passArrayF64ToWasm0(depth, wasm.__wbindgen_malloc);
            len2 = WASM_VECTOR_LEN;
            ptr3 = passArray32ToWasm0(triangles, wasm.__wbindgen_malloc);
            len3 = WASM_VECTOR_LEN;
            ptr4 = passArray32ToWasm0(open, wasm.__wbindgen_malloc);
            len4 = WASM_VECTOR_LEN;
            ptr5 = passArray32ToWasm0(handoff, wasm.__wbindgen_malloc);
            len5 = WASM_VECTOR_LEN;
            ptr6 = passArray32ToWasm0(handoff_id, wasm.__wbindgen_malloc);
            len6 = WASM_VECTOR_LEN;
        } catch (e) {
            if (ptr6) { wasm.__wbindgen_free(ptr6, len6 * 4, 4); }
            if (ptr5) { wasm.__wbindgen_free(ptr5, len5 * 4, 4); }
            if (ptr4) { wasm.__wbindgen_free(ptr4, len4 * 4, 4); }
            if (ptr3) { wasm.__wbindgen_free(ptr3, len3 * 4, 4); }
            if (ptr2) { wasm.__wbindgen_free(ptr2, len2 * 8, 8); }
            if (ptr1) { wasm.__wbindgen_free(ptr1, len1 * 8, 8); }
            if (ptr0) { wasm.__wbindgen_free(ptr0, len0 * 8, 8); }
            throw e;
        }
        const ret = wasm.meshengine_new(ptr0, len0, ptr1, len1, ptr2, len2, ptr3, len3, ptr4, len4, ptr5, len5, ptr6, len6, val8, val9, val10);
        if (ret[2]) {
            throw takeFromExternrefTable0(ret[1]);
        }
        this.__wbg_ptr = ret[0];
        MeshEngineFinalization.register(this, this.__wbg_ptr, this);
        return this;
    }
    /**
     * @param {number} n
     */
    seed_flow_particles(n) {
        wasm.meshengine_seed_flow_particles(this.__wbg_ptr, n);
    }
    /**
     * The areas each triangle lies in besides the mouth's, one bit mask per
     * triangle (bit 0, the mouth's, is `set_inside`'s), for #197's time scales.
     * @param {Uint8Array | number[]} masks
     */
    set_areas(masks) {
        const ptr0 = passArray8ToWasm0(masks, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.meshengine_set_areas(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * Which triangles lie inside the mouth (#114), one flag (non-zero) per triangle.
     * @param {Uint8Array | number[]} flags
     */
    set_inside(flags) {
        const ptr0 = passArray8ToWasm0(flags, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.meshengine_set_inside(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * Show the flow as net flow (tides filtered out) or moment by moment.
     * Only the flow particles change; parcels keep the real flow.
     * @param {boolean} on
     */
    set_net_flow(on) {
        wasm.meshengine_set_net_flow(this.__wbg_ptr, on);
    }
    /**
     * The horizontal diffusivity at each node, m²/s (the reach's geometry
     * `diffusivity_m2s`), in place of the one value given when made.
     *
     * # Errors
     * If there is not one value per node.
     * @param {Float64Array | number[]} k
     */
    set_node_diffusivity(k) {
        const ptr0 = passArrayF64ToWasm0(k, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.meshengine_set_node_diffusivity(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * The view the flow particles move in: 0 or 1 the depth mean, 2 the
     * surface view, 3 the near-bed view.
     * @param {number} view
     */
    set_particle_view(view) {
        wasm.meshengine_set_particle_view(this.__wbg_ptr, view);
    }
    /**
     * The bank type of each typed shore edge (#114): node pairs (flat) and
     * each one's type, an index into a floating substance's shores.
     * @param {Uint32Array | number[]} edges
     * @param {Uint8Array | number[]} types
     */
    set_shores(edges, types) {
        let ptr0, len0, ptr1, len1;
        try {
            ptr0 = passArray32ToWasm0(edges, wasm.__wbindgen_malloc);
            len0 = WASM_VECTOR_LEN;
            ptr1 = passArray8ToWasm0(types, wasm.__wbindgen_malloc);
            len1 = WASM_VECTOR_LEN;
        } catch (e) {
            if (ptr1) { wasm.__wbindgen_free(ptr1, len1 * 1, 1); }
            if (ptr0) { wasm.__wbindgen_free(ptr0, len0 * 4, 4); }
            throw e;
        }
        wasm.meshengine_set_shores(this.__wbg_ptr, ptr0, len0, ptr1, len1);
    }
    /**
     * The waves' surface Stokes drift (m/s, east and north) at times `t`,
     * the same at every node flagged (non-zero) in `nodes` (#114).
     * @param {Float64Array | number[]} t
     * @param {Float64Array | number[]} u
     * @param {Float64Array | number[]} v
     * @param {Uint8Array | number[]} nodes
     */
    set_stokes(t, u, v, nodes) {
        let ptr0, len0, ptr1, len1, ptr2, len2, ptr3, len3;
        try {
            ptr0 = passArrayF64ToWasm0(t, wasm.__wbindgen_malloc);
            len0 = WASM_VECTOR_LEN;
            ptr1 = passArrayF64ToWasm0(u, wasm.__wbindgen_malloc);
            len1 = WASM_VECTOR_LEN;
            ptr2 = passArrayF64ToWasm0(v, wasm.__wbindgen_malloc);
            len2 = WASM_VECTOR_LEN;
            ptr3 = passArray8ToWasm0(nodes, wasm.__wbindgen_malloc);
            len3 = WASM_VECTOR_LEN;
        } catch (e) {
            if (ptr3) { wasm.__wbindgen_free(ptr3, len3 * 1, 1); }
            if (ptr2) { wasm.__wbindgen_free(ptr2, len2 * 8, 8); }
            if (ptr1) { wasm.__wbindgen_free(ptr1, len1 * 8, 8); }
            if (ptr0) { wasm.__wbindgen_free(ptr0, len0 * 8, 8); }
            throw e;
        }
        wasm.meshengine_set_stokes(this.__wbg_ptr, ptr0, len0, ptr1, len1, ptr2, len2, ptr3, len3);
    }
    /**
     * Tidal marsh and flats beside the mesh (#134), as the reach's geometry
     * lists them (docs/format.md, `storage`): per unit its mouth's node and
     * reach (m), and its table's rows: `rows[k]` rows each, levels (m, on the
     * mesh's datum) and volumes (m³) one after another in `levels` and
     * `volumes`. Units whose node or table does not fit are left out.
     * @param {Uint32Array | number[]} nodes
     * @param {Float64Array | number[]} reach
     * @param {Uint32Array | number[]} rows
     * @param {Float64Array | number[]} levels
     * @param {Float64Array | number[]} volumes
     */
    set_storage(nodes, reach, rows, levels, volumes) {
        let ptr0, len0, ptr1, len1, ptr2, len2, ptr3, len3, ptr4, len4;
        try {
            ptr0 = passArray32ToWasm0(nodes, wasm.__wbindgen_malloc);
            len0 = WASM_VECTOR_LEN;
            ptr1 = passArrayF64ToWasm0(reach, wasm.__wbindgen_malloc);
            len1 = WASM_VECTOR_LEN;
            ptr2 = passArray32ToWasm0(rows, wasm.__wbindgen_malloc);
            len2 = WASM_VECTOR_LEN;
            ptr3 = passArrayF64ToWasm0(levels, wasm.__wbindgen_malloc);
            len3 = WASM_VECTOR_LEN;
            ptr4 = passArrayF64ToWasm0(volumes, wasm.__wbindgen_malloc);
            len4 = WASM_VECTOR_LEN;
        } catch (e) {
            if (ptr4) { wasm.__wbindgen_free(ptr4, len4 * 8, 8); }
            if (ptr3) { wasm.__wbindgen_free(ptr3, len3 * 8, 8); }
            if (ptr2) { wasm.__wbindgen_free(ptr2, len2 * 4, 4); }
            if (ptr1) { wasm.__wbindgen_free(ptr1, len1 * 8, 8); }
            if (ptr0) { wasm.__wbindgen_free(ptr0, len0 * 4, 4); }
            throw e;
        }
        wasm.meshengine_set_storage(this.__wbg_ptr, ptr0, len0, ptr1, len1, ptr2, len2, ptr3, len3, ptr4, len4);
    }
    /**
     * @param {number} t
     */
    step_to(t) {
        wasm.meshengine_step_to(this.__wbg_ptr, t);
    }
    /**
     * The parcels' mass in each unit of storage beside the mesh, kg (#134).
     * @returns {Float64Array}
     */
    stored_mass() {
        const ret = wasm.meshengine_stored_mass(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * @returns {number}
     */
    time() {
        const ret = wasm.meshengine_time(this.__wbg_ptr);
        return ret;
    }
    /**
     * The water at a point (a triangle and two barycentric weights) at `t`:
     * speed, m/s, depth, m, temperature, °C, salinity (NaN where not known).
     * @param {number} triangle
     * @param {number} w1
     * @param {number} w2
     * @param {number} t
     * @returns {Float64Array}
     */
    water_at(triangle, w1, w2, t) {
        const ret = wasm.meshengine_water_at(this.__wbg_ptr, triangle, w1, w2, t);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
}
if (Symbol.dispose) MeshEngine.prototype[Symbol.dispose] = MeshEngine.prototype.free;

/**
 * A mesh reach at one moment (`MeshEngine::frame`). Positions are a
 * triangle and two barycentric weights (flat), as for `MeshEngine`.
 */
export class MeshFrame {
    static __wrap(ptr) {
        const obj = Object.create(MeshFrame.prototype);
        obj.__wbg_ptr = ptr;
        MeshFrameFinalization.register(obj, obj.__wbg_ptr, obj);
        return obj;
    }
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        MeshFrameFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_meshframe_free(ptr, 0);
    }
    /**
     * Depth-averaged concentration where each parcel is, kg/m³.
     * @returns {Float64Array}
     */
    get parcel_concentration() {
        const ret = wasm.__wbg_get_meshframe_parcel_concentration(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * @returns {Uint32Array}
     */
    get parcel_triangle() {
        const ret = wasm.__wbg_get_meshframe_parcel_triangle(this.__wbg_ptr);
        var v1 = getArrayU32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * @returns {Float32Array}
     */
    get parcel_weights() {
        const ret = wasm.__wbg_get_meshframe_parcel_weights(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * Each flow particle's speed now, m/s.
     * @returns {Float32Array}
     */
    get particle_speed() {
        const ret = wasm.__wbg_get_meshframe_particle_speed(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * @returns {Uint32Array}
     */
    get particle_triangle() {
        const ret = wasm.__wbg_get_meshframe_particle_triangle(this.__wbg_ptr);
        var v1 = getArrayU32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * @returns {Float32Array}
     */
    get particle_weights() {
        const ret = wasm.__wbg_get_meshframe_particle_weights(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
     * @returns {Float32Array}
     */
    get values() {
        const ret = wasm.__wbg_get_meshframe_values(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
}
if (Symbol.dispose) MeshFrame.prototype[Symbol.dispose] = MeshFrame.prototype.free;

/**
 * Parcels and flow particles moving through a channel network (a network reach).
 *
 * Junctions and pools are indices from 0. Positions come back as an element
 * index and a fraction along it: channels first, then pools (index
 * `channels + pool`, fraction 0.5), for the UI to place on the map.
 */
export class NetworkEngine {
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        NetworkEngineFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_networkengine_free(ptr, 0);
    }
    /**
     * Release a pollutant that sticks to suspended sediment, by its
     * partition coefficient `kd` (L/kg): the share bound where it is released
     * settles and is scoured back up with the mud (fdmr-compute
     * `add_bound_release`). Returns that share. Load the quality days first.
     * @param {number} channel
     * @param {number} fraction
     * @param {number} length
     * @param {number} start
     * @param {number} duration
     * @param {number} mass
     * @param {Substance} substance
     * @param {number} parcels
     * @param {number} kd
     * @returns {number}
     */
    add_bound_release(channel, fraction, length, start, duration, mass, substance, parcels, kd) {
        _assertClass(substance, Substance);
        const ret = wasm.networkengine_add_bound_release(this.__wbg_ptr, channel, fraction, length, start, duration, mass, substance.__wbg_ptr, parcels, kd);
        return ret;
    }
    /**
     * Release `substance` into channel `channel` at `fraction` along it.
     * @param {number} channel
     * @param {number} fraction
     * @param {number} length
     * @param {number} start
     * @param {number} duration
     * @param {number} mass
     * @param {Substance} substance
     * @param {number} parcels
     */
    add_release(channel, fraction, length, start, duration, mass, substance, parcels) {
        _assertClass(substance, Substance);
        wasm.networkengine_add_release(this.__wbg_ptr, channel, fraction, length, start, duration, mass, substance.__wbg_ptr, parcels);
    }
    clear_releases() {
        wasm.networkengine_clear_releases(this.__wbg_ptr);
    }
    /**
     * @param {number} dt
     */
    drift_frozen(dt) {
        wasm.networkengine_drift_frozen(this.__wbg_ptr, dt);
    }
    /**
     * Each channel's then each pool's concentration of a part now, kg/m³.
     * @param {number} part
     * @returns {Float64Array}
     */
    element_concentration(part) {
        const ret = wasm.networkengine_element_concentration(this.__wbg_ptr, part);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * Let go of the day files that end at or before `t`, s, the flow's too
     * where `flow`: the viewer holds only a window of days (#182).
     * @param {number} t
     * @param {boolean} flow
     */
    forget_before(t, flow) {
        wasm.networkengine_forget_before(this.__wbg_ptr, t, flow);
    }
    /**
     * Everything a frame draws of this reach, each worked out once (#98):
     * the channels' velocities, the flow particles and parcels, and each
     * of `fields` where each flow particle is, `fields.len()` values per
     * particle; with `less_mean`, less each channel's (or pool's) own mean
     * over the days held (water level, specification 8.4).
     * @param {string[]} fields
     * @param {boolean} less_mean
     * @returns {NetworkFrame}
     */
    frame(fields, less_mean) {
        const val2 = +less_mean;
        const ptr0 = passArrayJsValueToWasm0(fields, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.networkengine_frame(this.__wbg_ptr, ptr0, len0, val2);
        return NetworkFrame.__wrap(ret);
    }
    /**
     * Load one day's channel file.
     *
     * # Errors
     * If it does not match the network.
     * @param {Uint8Array | number[]} bytes
     */
    load_channels(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.networkengine_load_channels(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Load one day's link file.
     *
     * # Errors
     * If it does not match the network.
     * @param {Uint8Array | number[]} bytes
     */
    load_links(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.networkengine_load_links(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Load one day's junction and pool file.
     *
     * # Errors
     * If it does not match the network.
     * @param {Uint8Array | number[]} bytes
     */
    load_nodes(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.networkengine_load_nodes(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Load one day's water-quality file, to show its fields.
     *
     * # Errors
     * If it does not match the network.
     * @param {Uint8Array | number[]} bytes
     */
    load_quality(bytes) {
        const ptr0 = passArray8ToWasm0(bytes, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        const ret = wasm.networkengine_load_quality(this.__wbg_ptr, ptr0, len0);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * The network: each channel's upstream and downstream junction and length
     * (m), the junction count, the sea junctions, the pool count, and each
     * link's pool and junction. `dispersion` in m²/s.
     * @param {Uint32Array | number[]} up
     * @param {Uint32Array | number[]} down
     * @param {Float64Array | number[]} length
     * @param {number} nodes
     * @param {Uint32Array | number[]} sea
     * @param {number} pools
     * @param {Uint32Array | number[]} link_pool
     * @param {Uint32Array | number[]} link_node
     * @param {number} start_time
     * @param {number} seed
     * @param {number} dispersion
     */
    constructor(up, down, length, nodes, sea, pools, link_pool, link_node, start_time, seed, dispersion) {
        const val7 = +nodes;
        const val8 = +pools;
        const val9 = +start_time;
        const val10 = +seed;
        const val11 = +dispersion;
        let ptr0, len0, ptr1, len1, ptr2, len2, ptr3, len3, ptr4, len4, ptr5, len5;
        try {
            ptr0 = passArray32ToWasm0(up, wasm.__wbindgen_malloc);
            len0 = WASM_VECTOR_LEN;
            ptr1 = passArray32ToWasm0(down, wasm.__wbindgen_malloc);
            len1 = WASM_VECTOR_LEN;
            ptr2 = passArrayF64ToWasm0(length, wasm.__wbindgen_malloc);
            len2 = WASM_VECTOR_LEN;
            ptr3 = passArray32ToWasm0(sea, wasm.__wbindgen_malloc);
            len3 = WASM_VECTOR_LEN;
            ptr4 = passArray32ToWasm0(link_pool, wasm.__wbindgen_malloc);
            len4 = WASM_VECTOR_LEN;
            ptr5 = passArray32ToWasm0(link_node, wasm.__wbindgen_malloc);
            len5 = WASM_VECTOR_LEN;
        } catch (e) {
            if (ptr5) { wasm.__wbindgen_free(ptr5, len5 * 4, 4); }
            if (ptr4) { wasm.__wbindgen_free(ptr4, len4 * 4, 4); }
            if (ptr3) { wasm.__wbindgen_free(ptr3, len3 * 4, 4); }
            if (ptr2) { wasm.__wbindgen_free(ptr2, len2 * 8, 8); }
            if (ptr1) { wasm.__wbindgen_free(ptr1, len1 * 4, 4); }
            if (ptr0) { wasm.__wbindgen_free(ptr0, len0 * 4, 4); }
            throw e;
        }
        const ret = wasm.networkengine_new(ptr0, len0, ptr1, len1, ptr2, len2, val7, ptr3, len3, val8, ptr4, len4, ptr5, len5, val9, val10, val11);
        this.__wbg_ptr = ret;
        NetworkEngineFinalization.register(this, this.__wbg_ptr, this);
        return this;
    }
    /**
     * @param {number} n
     */
    seed_flow_particles(n) {
        wasm.networkengine_seed_flow_particles(this.__wbg_ptr, n);
    }
    /**
     * The areas the network's water lies in, a bit mask (#197; `Region::visits`).
     * @param {number} mask
     */
    set_area(mask) {
        wasm.networkengine_set_area(this.__wbg_ptr, mask);
    }
    /**
     * Each bank type's Manning's n, by its place in the library (#139): a
     * typed channel's n is its own and its banks' by wetted perimeter.
     * @param {Float64Array | number[]} n
     */
    set_bank_manning(n) {
        const ptr0 = passArrayF64ToWasm0(n, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_bank_manning(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * Each channel's bank type, in channel order (an index into a floating
     * substance's shores, `Substance::shore`; negative for none).
     * @param {Int32Array | number[]} types
     */
    set_banks(types) {
        const ptr0 = passArray32ToWasm0(types, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_banks(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * Burial of what has settled in a pool, 1/s.
     * @param {number} rate
     */
    set_burial(rate) {
        wasm.networkengine_set_burial(this.__wbg_ptr, rate);
    }
    /**
     * Where another reach takes over part way along channels: for each cut,
     * its channel, its place along it (0 to 1 from the upstream end) and
     * whether the other reach's part is downstream (1) or upstream (0).
     * @param {Uint32Array | number[]} channels
     * @param {Float64Array | number[]} at
     * @param {Uint8Array | number[]} down
     */
    set_cuts(channels, at, down) {
        let ptr0, len0, ptr1, len1, ptr2, len2;
        try {
            ptr0 = passArray32ToWasm0(channels, wasm.__wbindgen_malloc);
            len0 = WASM_VECTOR_LEN;
            ptr1 = passArrayF64ToWasm0(at, wasm.__wbindgen_malloc);
            len1 = WASM_VECTOR_LEN;
            ptr2 = passArray8ToWasm0(down, wasm.__wbindgen_malloc);
            len2 = WASM_VECTOR_LEN;
        } catch (e) {
            if (ptr2) { wasm.__wbindgen_free(ptr2, len2 * 1, 1); }
            if (ptr1) { wasm.__wbindgen_free(ptr1, len1 * 8, 8); }
            if (ptr0) { wasm.__wbindgen_free(ptr0, len0 * 4, 4); }
            throw e;
        }
        wasm.networkengine_set_cuts(this.__wbg_ptr, ptr0, len0, ptr1, len1, ptr2, len2);
    }
    /**
     * Channels another reach tracks (by index): parcels about to enter one are handed on.
     * @param {Uint32Array | number[]} channels
     */
    set_handoff(channels) {
        const ptr0 = passArray32ToWasm0(channels, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_handoff(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * Each channel's Manning's n, in channel order, for the rate at which a
     * floating parcel meets the banks.
     * @param {Float64Array | number[]} n
     */
    set_manning(n) {
        const ptr0 = passArrayF64ToWasm0(n, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_manning(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * Where flow particles start, count every channel as at least `w` m
     * wide (placement only, never the physics).
     * @param {number} w
     */
    set_min_seed_width(w) {
        wasm.networkengine_set_min_seed_width(this.__wbg_ptr, w);
    }
    /**
     * Show the flow as net flow (tides filtered out) or moment by moment.
     * Only the flow particles change; parcels keep the real flow.
     * @param {boolean} on
     */
    set_net_flow(on) {
        wasm.networkengine_set_net_flow(this.__wbg_ptr, on);
    }
    /**
     * Exports that carry on into another reach: each a junction index, or a
     * pool as the number of junctions plus its index. Their outlets are
     * numbered in this order.
     * @param {Uint32Array | number[]} at
     */
    set_outlets(at) {
        const ptr0 = passArray32ToWasm0(at, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_outlets(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * The kind of place every channel is, and each pool's (an index into a
     * substance's areal rates, `Substance::areal`; negative for none).
     * @param {number} channel
     * @param {Int32Array | number[]} pools
     */
    set_places(channel, pools) {
        const val2 = +channel;
        const ptr0 = passArray32ToWasm0(pools, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_places(this.__wbg_ptr, val2, ptr0, len0);
    }
    /**
     * Each pool's water surface, m² (the geometry's pools' `area_m2`): flow
     * particles then start over the pools too, by their share of the surface.
     * @param {Float64Array | number[]} areas
     */
    set_pool_areas(areas) {
        const ptr0 = passArrayF64ToWasm0(areas, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_pool_areas(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * Pool `q`'s mapped water as points (flat lon, lat pairs) and the
     * horizontal mixing its particles drift at, m²/s: they wander over it,
     * for drawing.
     * @param {number} q
     * @param {Float64Array | number[]} lonlat
     * @param {number} mixing
     */
    set_pool_water(q, lonlat, mixing) {
        const val2 = +q;
        const val3 = +mixing;
        const ptr0 = passArrayF64ToWasm0(lonlat, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_pool_water(this.__wbg_ptr, val2, ptr0, len0, val3);
    }
    /**
     * The sediment's settling velocity, m/s (the reach's `sediment` entry), for bound releases.
     * @param {number} ws
     */
    set_settling(ws) {
        wasm.networkengine_set_settling(this.__wbg_ptr, ws);
    }
    /**
     * Each channel's water-surface width, m: flow particles then start evenly
     * over the water's surface rather than by volume, and settling divides
     * by the water's depth over it.
     * @param {Float64Array | number[]} widths
     */
    set_widths(widths) {
        const ptr0 = passArrayF64ToWasm0(widths, wasm.__wbindgen_malloc);
        const len0 = WASM_VECTOR_LEN;
        wasm.networkengine_set_widths(this.__wbg_ptr, ptr0, len0);
    }
    /**
     * @param {number} t
     */
    step_to(t) {
        wasm.networkengine_step_to(this.__wbg_ptr, t);
    }
    /**
     * @returns {number}
     */
    time() {
        const ret = wasm.networkengine_time(this.__wbg_ptr);
        return ret;
    }
    /**
     * The water in `channel` at `t`: speed, m/s, depth, m, temperature, °C,
     * salinity (NaN where not known).
     * @param {number} channel
     * @param {number} t
     * @returns {Float64Array}
     */
    water_at(channel, t) {
        const ret = wasm.networkengine_water_at(this.__wbg_ptr, channel, t);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
}
if (Symbol.dispose) NetworkEngine.prototype[Symbol.dispose] = NetworkEngine.prototype.free;

/**
 * A network reach at one moment (`NetworkEngine::frame`). Positions are an
 * element index and a fraction along it, as for `NetworkEngine`.
 */
export class NetworkFrame {
    static __wrap(ptr) {
        const obj = Object.create(NetworkFrame.prototype);
        obj.__wbg_ptr = ptr;
        NetworkFrameFinalization.register(obj, obj.__wbg_ptr, obj);
        return obj;
    }
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        NetworkFrameFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_networkframe_free(ptr, 0);
    }
    /**
     * Concentration where each parcel is, kg/m³, in the order of the parcel positions.
     * @returns {Float64Array}
     */
    get parcel_concentration() {
        const ret = wasm.__wbg_get_networkframe_parcel_concentration(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * @returns {Uint32Array}
     */
    get parcel_element() {
        const ret = wasm.__wbg_get_networkframe_parcel_element(this.__wbg_ptr);
        var v1 = getArrayU32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * @returns {Float32Array}
     */
    get parcel_fraction() {
        const ret = wasm.__wbg_get_networkframe_parcel_fraction(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * @returns {Uint32Array}
     */
    get particle_element() {
        const ret = wasm.__wbg_get_networkframe_particle_element(this.__wbg_ptr);
        var v1 = getArrayU32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * @returns {Float32Array}
     */
    get particle_fraction() {
        const ret = wasm.__wbg_get_networkframe_particle_fraction(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * Each flow particle's place on its pool's water, flat (lon, lat), `NaN`
     * for one not in a pool with mapped water.
     * @returns {Float64Array}
     */
    get particle_pool() {
        const ret = wasm.__wbg_get_networkframe_particle_pool(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
     * @returns {Float32Array}
     */
    get values() {
        const ret = wasm.__wbg_get_networkframe_values(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * Each channel's mean velocity now, m/s, positive downstream.
     * @returns {Float32Array}
     */
    get velocity() {
        const ret = wasm.__wbg_get_networkframe_velocity(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
}
if (Symbol.dispose) NetworkFrame.prototype[Symbol.dispose] = NetworkFrame.prototype.free;

/**
 * A region's reaches run together (`fdmr_compute::region`): the region steps
 * them, passes parcels and flow particles across every join, and keeps one
 * mass balance for them all. The joins are given as plain numbers: each reach
 * by the index its `add_` call returned.
 */
export class Region {
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        RegionFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_region_free(ptr, 0);
    }
    /**
     * Add a mesh; returns its index.
     * @param {MeshEngine} m
     * @returns {number}
     */
    add_mesh(m) {
        _assertClass(m, MeshEngine);
        const ret = wasm.region_add_mesh(this.__wbg_ptr, m.__wbg_ptr);
        return ret >>> 0;
    }
    /**
     * Add a network (a canal if `canal`); returns its index.
     * @param {NetworkEngine} n
     * @param {boolean} canal
     * @returns {number}
     */
    add_network(n, canal) {
        _assertClass(n, NetworkEngine);
        const ret = wasm.region_add_network(this.__wbg_ptr, n.__wbg_ptr, canal);
        return ret >>> 0;
    }
    /**
     * Add a river reach, upstream ones first; returns its index.
     * @param {Engine} e
     * @returns {number}
     */
    add_river(e) {
        _assertClass(e, Engine);
        const ret = wasm.region_add_river(this.__wbg_ptr, e.__wbg_ptr);
        return ret >>> 0;
    }
    /**
     * Stranded on the banks, kg, by bank type (`NetworkEngine::set_banks`).
     * @returns {Float64Array}
     */
    ashore() {
        const ret = wasm.region_ashore(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * The water traced back to where it came into the region so far (#196),
     * five numbers each: the reach's kind (0 a network, 1 a mesh) and index,
     * the junction (or pool, after the junctions) whose inflow it came in by
     * (-1 from the sea), when it came in (s) and its mass (kg).
     * @returns {Float64Array}
     */
    came_from() {
        const ret = wasm.region_came_from(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * A crossing of the join between network `net` and mesh `mesh` at (x, y)
     * on the mesh, back into `net` at junction `index` (`cut` false) or
     * through cut `index` (`cut` true). What crosses back enters at the nearest.
     * @param {number} mesh
     * @param {number} net
     * @param {boolean} cut
     * @param {number} index
     * @param {number} x
     * @param {number} y
     */
    crossing_back(mesh, net, cut, index, x, y) {
        wasm.region_crossing_back(this.__wbg_ptr, mesh, net, cut, index, x, y);
    }
    /**
     * What network `net` passes on through cut `k` enters mesh `mesh` at (x, y), m.
     * @param {number} net
     * @param {number} k
     * @param {number} mesh
     * @param {number} x
     * @param {number} y
     */
    cut_out(net, k, mesh, x, y) {
        wasm.region_cut_out(this.__wbg_ptr, net, k, mesh, x, y);
    }
    /**
     * Drift every reach's flow particles `dt` s with time held, passing them across the joins.
     * @param {number} dt
     */
    drift_frozen(dt) {
        wasm.region_drift_frozen(this.__wbg_ptr, dt);
    }
    /**
     * Mesh `mesh`'s handoff edge `edge` (its id) passes to network `net`.
     * @param {number} mesh
     * @param {number} edge
     * @param {number} net
     */
    edge(mesh, edge, net) {
        wasm.region_edge(this.__wbg_ptr, mesh, edge, net);
    }
    /**
     * How much of a part of what was released is in the water now (kg, or a
     * count): 0 the substance itself, 1 and 2 its companions
     * (`Substance::companion`), 4 the oxygen deficit it has left, 5 the
     * substance dissolved (not bound to sediment).
     * @param {number} part
     * @returns {number}
     */
    in_water_part(part) {
        const ret = wasm.region_in_water_part(this.__wbg_ptr, part);
        return ret;
    }
    /**
     * What network `net` passes on at junction `node` enters mesh `mesh` at (x, y), m.
     * @param {number} net
     * @param {number} node
     * @param {number} mesh
     * @param {number} x
     * @param {number} y
     */
    junction_out(net, node, mesh, x, y) {
        wasm.region_junction_out(this.__wbg_ptr, net, node, mesh, x, y);
    }
    /**
     * Every reach's mass together, kg (`RegionBalance`).
     * @returns {RegionBalance}
     */
    mass_balance() {
        const ret = wasm.region_mass_balance(this.__wbg_ptr);
        return RegionBalance.__wrap(ret);
    }
    /**
     * The mass in the water of the networks and meshes, whenever released,
     * kg: traced backward, with `came_from` and what was lost at a join, all
     * that was released.
     * @returns {number}
     */
    mass_in_water_back() {
        const ret = wasm.region_mass_in_water_back(this.__wbg_ptr);
        return ret;
    }
    /**
     * Mesh `mesh`'s handoff edge `edge` (its id) passes to mesh `to`, at the
     * same point: two meshes meeting along a line (#113).
     * @param {number} mesh
     * @param {number} edge
     * @param {number} to
     */
    mesh_edge(mesh, edge, to) {
        wasm.region_mesh_edge(this.__wbg_ptr, mesh, edge, to);
    }
    constructor() {
        const ret = wasm.region_new();
        this.__wbg_ptr = ret;
        RegionFinalization.register(this, this.__wbg_ptr, this);
        return this;
    }
    /**
     * Network `net`'s outlet `k` (its `set_outlets` order) feeds network `to` at junction `node`.
     * @param {number} net
     * @param {number} k
     * @param {number} to
     * @param {number} node
     */
    outlet(net, k, to, node) {
        wasm.region_outlet(this.__wbg_ptr, net, k, to, node);
    }
    /**
     * River `from` hands on to a reach that is not here: what passes its end is lost at the join.
     * @param {number} from
     */
    river_lost(from) {
        wasm.region_river_lost(this.__wbg_ptr, from);
    }
    /**
     * River `from` divides in two: `share_a` (0 to 1) of what passes its end
     * enters river `a` at `a_at_m` m along it, the rest river `b` at `b_at_m`.
     * @param {number} from
     * @param {number} a
     * @param {number} a_at_m
     * @param {number} b
     * @param {number} b_at_m
     * @param {number} share_a
     */
    river_split(from, a, a_at_m, b, b_at_m, share_a) {
        wasm.region_river_split(this.__wbg_ptr, from, a, a_at_m, b, b_at_m, share_a);
    }
    /**
     * What passes the end of river `from` enters network `to` at the head of `channel`.
     * @param {number} from
     * @param {number} to
     * @param {number} channel
     */
    river_to_network(from, to, channel) {
        wasm.region_river_to_network(this.__wbg_ptr, from, to, channel);
    }
    /**
     * What passes the end of river `from` enters river `to`, `at_m` m along it.
     * @param {number} from
     * @param {number} to
     * @param {number} at_m
     */
    river_to_river(from, to, at_m) {
        wasm.region_river_to_river(this.__wbg_ptr, from, to, at_m);
    }
    /**
     * Every reach's concentrations are of this part (as `in_water_part`).
     * @param {number} part
     */
    set_shown(part) {
        wasm.region_set_shown(this.__wbg_ptr, part);
    }
    /**
     * Skimmers recover floating oil from `start`, s, at `capacity` kg/s,
     * wherever it is afloat (0 for none).
     * @param {number} start
     * @param {number} capacity
     */
    set_skimming(start, capacity) {
        wasm.region_set_skimming(this.__wbg_ptr, start, capacity);
    }
    /**
     * Run the networks and meshes back in time to `t` together (#196):
     * where the water at each parcel was before, and where it came into the
     * region (`came_from`). Build the reaches at the later time for it.
     *
     * # Errors
     * If any material reached a join without support for its sediment-bound phase.
     * @param {number} t
     */
    step_back_to(t) {
        const ret = wasm.region_step_back_to(this.__wbg_ptr, t);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Run every reach on to `t` together. An unsupported phase transfer
     * fails explicitly; `mass_balance` retains the censored mass for inspection.
     *
     * # Errors
     * If any material reached a join without support for its sediment-bound phase.
     * @param {number} t
     */
    step_to(t) {
        const ret = wasm.region_step_to(this.__wbg_ptr, t);
        if (ret[1]) {
            throw takeFromExternrefTable0(ret[0]);
        }
    }
    /**
     * Each mesh's strandings, where and when each parcel first stranded
     * (lon-free mesh coordinates, m): x, y, t, kg in fours, mesh by mesh in
     * the order they were added, each preceded by its count (#114).
     * @returns {Float64Array}
     */
    strandings() {
        const ret = wasm.region_strandings(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * @returns {number}
     */
    time() {
        const ret = wasm.region_time(this.__wbg_ptr);
        return ret;
    }
    /**
     * The parcels' time scales in each area (#197; `fdmr_math::visits`):
     * `VISIT_FIELDS` numbers per area, area by area: parcels that came in,
     * of them those that left, came back, are inside now, are still in the
     * region's water; the mean residence and exposure time, s (residence
     * not yet ended counted to now); the median residence time (NaN if it
     * falls among those not yet left) and exposure time so far, s; the
     * 90th percentiles of the same; and the return coefficient (NaN for none).
     * @returns {Float64Array}
     */
    visits() {
        const ret = wasm.region_visits(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
}
if (Symbol.dispose) Region.prototype[Symbol.dispose] = Region.prototype.free;

/**
 * Every reach's mass together, kg. Mass handed from one reach to the next is
 * counted once.
 */
export class RegionBalance {
    static __wrap(ptr) {
        const obj = Object.create(RegionBalance.prototype);
        obj.__wbg_ptr = ptr;
        RegionBalanceFinalization.register(obj, obj.__wbg_ptr, obj);
        return obj;
    }
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        RegionBalanceFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_regionbalance_free(ptr, 0);
    }
    /**
     * Of `in_water`, what floats (an oil's slick).
     * @returns {number}
     */
    get afloat() {
        const ret = wasm.__wbg_get_regionbalance_afloat(this.__wbg_ptr);
        return ret;
    }
    /**
     * Settled in a pool and buried under the bed.
     * @returns {number}
     */
    get buried() {
        const ret = wasm.__wbg_get_regionbalance_buried(this.__wbg_ptr);
        return ret;
    }
    /**
     * Carried on down the canals beyond the map.
     * @returns {number}
     */
    get canal_exported() {
        const ret = wasm.__wbg_get_regionbalance_canal_exported(this.__wbg_ptr);
        return ret;
    }
    /**
     * In the export canals.
     * @returns {number}
     */
    get canal_in_water() {
        const ret = wasm.__wbg_get_regionbalance_canal_in_water(this.__wbg_ptr);
        return ret;
    }
    /**
     * Broken down (decay).
     * @returns {number}
     */
    get decayed() {
        const ret = wasm.__wbg_get_regionbalance_decayed(this.__wbg_ptr);
        return ret;
    }
    /**
     * Taken by a network's other diversions.
     * @returns {number}
     */
    get diverted() {
        const ret = wasm.__wbg_get_regionbalance_diverted(this.__wbg_ptr);
        return ret;
    }
    /**
     * That has come inside a mesh's mouth since it was released.
     * @returns {number}
     */
    get entered() {
        const ret = wasm.__wbg_get_regionbalance_entered(this.__wbg_ptr);
        return ret;
    }
    /**
     * Taken by a network's named exports (the pumps), not carried on into a canal.
     * @returns {number}
     */
    get exported() {
        const ret = wasm.__wbg_get_regionbalance_exported(this.__wbg_ptr);
        return ret;
    }
    /**
     * In the water, every reach but the canals.
     * @returns {number}
     */
    get in_water() {
        const ret = wasm.__wbg_get_regionbalance_in_water(this.__wbg_ptr);
        return ret;
    }
    /**
     * In the water inside a mesh's mouth now (#114: in the Bay).
     * @returns {number}
     */
    get inside() {
        const ret = wasm.__wbg_get_regionbalance_inside(this.__wbg_ptr);
        return ret;
    }
    /**
     * Lost at a join: handed on where no reach could take it.
     * @returns {number}
     */
    get lost_at_join() {
        const ret = wasm.__wbg_get_regionbalance_lost_at_join(this.__wbg_ptr);
        return ret;
    }
    /**
     * Out of a mesh to the open ocean.
     * @returns {number}
     */
    get mesh_to_sea() {
        const ret = wasm.__wbg_get_regionbalance_mesh_to_sea(this.__wbg_ptr);
        return ret;
    }
    /**
     * Bound to sediment and settled on a network's bed.
     * @returns {number}
     */
    get on_bed() {
        const ret = wasm.__wbg_get_regionbalance_on_bed(this.__wbg_ptr);
        return ret;
    }
    /**
     * Past the end of a river that hands on to nothing.
     * @returns {number}
     */
    get past_end() {
        const ret = wasm.__wbg_get_regionbalance_past_end(this.__wbg_ptr);
        return ret;
    }
    /**
     * Skimmed off the surface.
     * @returns {number}
     */
    get recovered() {
        const ret = wasm.__wbg_get_regionbalance_recovered(this.__wbg_ptr);
        return ret;
    }
    /**
     * Released so far.
     * @returns {number}
     */
    get released() {
        const ret = wasm.__wbg_get_regionbalance_released(this.__wbg_ptr);
        return ret;
    }
    /**
     * Evaporated (an oil).
     * @returns {number}
     */
    get to_air() {
        const ret = wasm.__wbg_get_regionbalance_to_air(this.__wbg_ptr);
        return ret;
    }
    /**
     * Out of a network at its sea boundary.
     * @returns {number}
     */
    get to_sea() {
        const ret = wasm.__wbg_get_regionbalance_to_sea(this.__wbg_ptr);
        return ret;
    }
    /**
     * False if material was lost at a join or its phase could not be transported.
     * True only establishes handoff completeness, not forecast accuracy.
     * @returns {boolean}
     */
    get transport_complete() {
        const ret = wasm.__wbg_get_regionbalance_transport_complete(this.__wbg_ptr);
        return ret !== 0;
    }
    /**
     * Censored at an unsupported sediment-bound transfer, kg. This is
     * unmodelled mass, not a prediction of physical removal.
     * @returns {number}
     */
    get unsupported_at_join() {
        const ret = wasm.__wbg_get_regionbalance_unsupported_at_join(this.__wbg_ptr);
        return ret;
    }
    /**
     * Taken up where it was, by the kind of place.
     * @returns {number}
     */
    get uptake() {
        const ret = wasm.__wbg_get_regionbalance_uptake(this.__wbg_ptr);
        return ret;
    }
}
if (Symbol.dispose) RegionBalance.prototype[Symbol.dispose] = RegionBalance.prototype.free;

/**
 * A river reach at one moment (`Engine::frame`).
 */
export class RiverFrame {
    static __wrap(ptr) {
        const obj = Object.create(RiverFrame.prototype);
        obj.__wbg_ptr = ptr;
        RiverFrameFinalization.register(obj, obj.__wbg_ptr, obj);
        return obj;
    }
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        RiverFrameFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_riverframe_free(ptr, 0);
    }
    /**
     * Parcels in the water: concentration where each is, kg/m³.
     * @returns {Float64Array}
     */
    get parcel_concentration() {
        const ret = wasm.__wbg_get_riverframe_parcel_concentration(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * Parcels in the water: chainage, m.
     * @returns {Float64Array}
     */
    get parcel_x() {
        const ret = wasm.__wbg_get_riverframe_parcel_x(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * Flow particles' lateral position, -1..1.
     * @returns {Float32Array}
     */
    get particle_lateral() {
        const ret = wasm.__wbg_get_riverframe_particle_lateral(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
    /**
     * Flow particles' speed, m/s.
     * @returns {Float64Array}
     */
    get particle_speed() {
        const ret = wasm.__wbg_get_riverframe_particle_speed(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * Flow particles' chainage, m.
     * @returns {Float64Array}
     */
    get particle_x() {
        const ret = wasm.__wbg_get_riverframe_particle_x(this.__wbg_ptr);
        var v1 = getArrayF64FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 8, 8);
        return v1;
    }
    /**
     * The fields asked for where each flow particle is, interleaved (`NaN` where there is none).
     * @returns {Float32Array}
     */
    get values() {
        const ret = wasm.__wbg_get_riverframe_values(this.__wbg_ptr);
        var v1 = getArrayF32FromWasm0(ret[0], ret[1]).slice();
        wasm.__wbindgen_free(ret[0], ret[1] * 4, 4);
        return v1;
    }
}
if (Symbol.dispose) RiverFrame.prototype[Symbol.dispose] = RiverFrame.prototype.free;

/**
 * What a release is (#32): what happens to it besides being carried
 * (`fdmr_math::fate::Weathering`). Built by the worker from the substance
 * library, with each rate worked out for the water where it is released.
 */
export class Substance {
    __destroy_into_raw() {
        const ptr = this.__wbg_ptr;
        this.__wbg_ptr = 0;
        SubstanceFinalization.unregister(this);
        return ptr;
    }
    free() {
        const ptr = this.__destroy_into_raw();
        wasm.__wbg_substance_free(ptr, 0);
    }
    /**
     * In a place of kind `kind` (`NetworkEngine::set_places`), it is taken
     * up at `rate` m/s over the water's depth.
     * @param {number} kind
     * @param {number} rate
     */
    areal(kind, rate) {
        wasm.substance_areal(this.__wbg_ptr, kind, rate);
    }
    /**
     * A containment boom where it is released, holding it while the current
     * there stays below `speed` m/s.
     * @param {number} speed
     */
    boom(speed) {
        wasm.substance_boom(this.__wbg_ptr, speed);
    }
    /**
     * Companion `i` (0 or 1), released at `per_carrier` per kg of it, lost at
     * `rate` 1/s, taking `oxygen` kg of oxygen per unit lost.
     * @param {number} i
     * @param {number} per_carrier
     * @param {number} rate
     * @param {number} oxygen
     */
    companion(i, per_carrier, rate, oxygen) {
        wasm.substance_companion(this.__wbg_ptr, i, per_carrier, rate, oxygen);
    }
    /**
     * It forms an emulsion (#137): once `onset` of it has evaporated it
     * takes up water by Mackay's law, up to `y_max` (`fate::emulsify`).
     * @param {number} onset
     * @param {number} y_max
     */
    emulsifies(onset, y_max) {
        wasm.substance_emulsifies(this.__wbg_ptr, onset, y_max);
    }
    /**
     * It evaporates by Fingas's law (`fate::Evaporation`): logarithmic or
     * square-root in time, `a + b T` percent, at `temperature` °C, up to `most`.
     * @param {boolean} logarithmic
     * @param {number} a
     * @param {number} b
     * @param {number} temperature
     * @param {number} most
     */
    evaporates(logarithmic, a, b, temperature, most) {
        wasm.substance_evaporates(this.__wbg_ptr, logarithmic, a, b, temperature, most);
    }
    /**
     * It floats: it can strand on the banks (`shore`).
     */
    floats() {
        wasm.substance_floats(this.__wbg_ptr);
    }
    /**
     * Its uptake in places of kind `kind` follows the water's temperature
     * along its path (#137): `k20` m/s at 20 °C, `theta`.
     * @param {number} kind
     * @param {number} k20
     * @param {number} theta
     */
    follows_areal(kind, k20, theta) {
        wasm.substance_follows_areal(this.__wbg_ptr, kind, k20, theta);
    }
    /**
     * Its carrier's breakdown follows the water's temperature along its
     * path (#137): `k20` 1/s at 20 °C, temperature factor `theta`.
     * @param {number} k20
     * @param {number} theta
     */
    follows_carrier(k20, theta) {
        wasm.substance_follows_carrier(this.__wbg_ptr, k20, theta);
    }
    /**
     * Companion `i`'s loss follows the water along its path (#137): first
     * order, `k20` 1/s at 20 °C and `theta`; or, with `bacteria`, Mancini's
     * die-off with the temperature, salinity and sunlight there.
     * @param {number} i
     * @param {boolean} bacteria
     * @param {number} k20
     * @param {number} theta
     */
    follows_companion(i, bacteria, k20, theta) {
        wasm.substance_follows_companion(this.__wbg_ptr, i, bacteria, k20, theta);
    }
    /**
     * Its evaporation follows the water's temperature along its path (#137).
     */
    follows_evaporation() {
        wasm.substance_follows_evaporation(this.__wbg_ptr);
    }
    /**
     * Its reaeration follows the speed, depth and temperature along its
     * path (#137), with temperature factor `theta`.
     * @param {number} theta
     */
    follows_reaeration(theta) {
        wasm.substance_follows_reaeration(this.__wbg_ptr, theta);
    }
    /**
     * Its windage is a leeway (#114): no Stokes drift is added to it.
     */
    leeway() {
        wasm.substance_leeway(this.__wbg_ptr);
    }
    /**
     * A substance that breaks down at `half_life` s (`NaN` or 0 for none).
     * @param {number} half_life
     */
    constructor(half_life) {
        const ret = wasm.substance_new(half_life);
        this.__wbg_ptr = ret;
        SubstanceFinalization.register(this, this.__wbg_ptr, this);
        return this;
    }
    /**
     * At bank type `ty`, it strands at `stick` of its meetings with the bank
     * and is taken back at a half-life of `refloat` s (`NaN` or 0: it stays).
     * @param {number} ty
     * @param {number} stick
     * @param {number} refloat
     */
    shore(ty, stick, refloat) {
        wasm.substance_shore(this.__wbg_ptr, ty, stick, refloat);
    }
    /**
     * Its bacteria die faster in sunlight (#137): the sun reckoned at `lat`,
     * `lon` degrees, `clear` of the clear-sky light reaching the water, and
     * the light's extinction `ke0` + `ke_per_ssc` SSC, 1/m (SSC in mg/L).
     * @param {number} lat
     * @param {number} lon
     * @param {number} clear
     * @param {number} ke0
     * @param {number} ke_per_ssc
     */
    sunlit(lat, lon, clear, ke0, ke_per_ssc) {
        wasm.substance_sunlit(this.__wbg_ptr, lat, lon, clear, ke0, ke_per_ssc);
    }
    /**
     * Its breakdown takes `per_kg` kg of oxygen per kg from the water, which
     * the air restores at `reaeration` 1/s.
     * @param {number} per_kg
     * @param {number} reaeration
     */
    takes_oxygen(per_kg, reaeration) {
        wasm.substance_takes_oxygen(this.__wbg_ptr, per_kg, reaeration);
    }
    /**
     * What floats moves with this share of the wind at 10 m besides the
     * surface current, each parcel its own between `low` and `high` (#114).
     * @param {number} low
     * @param {number} high
     */
    windage(low, high) {
        wasm.substance_windage(this.__wbg_ptr, low, high);
    }
}
if (Symbol.dispose) Substance.prototype[Symbol.dispose] = Substance.prototype.free;

/**
 * A first-order rate at `t_c` °C from its rate at 20 °C (`fate::arrhenius`).
 * @param {number} k20
 * @param {number} theta
 * @param {number} t_c
 * @returns {number}
 */
export function arrhenius(k20, theta, t_c) {
    const ret = wasm.arrhenius(k20, theta, t_c);
    return ret;
}

/**
 * Bacteria die-off, 1/s (`fate::bacteria_die_off`), with the day's mean
 * light at the surface in W/m².
 * @param {number} t_c
 * @param {number} seawater_pct
 * @param {number} light_w_m2
 * @param {number} ke
 * @param {number} h
 * @returns {number}
 */
export function bacteria_die_off(t_c, seawater_pct, light_w_m2, ke, h) {
    const ret = wasm.bacteria_die_off(t_c, seawater_pct, light_w_m2, ke, h);
    return ret;
}

/**
 * Burial of what has settled, 1/s (`fate::burial_rate`).
 * @param {number} accretion
 * @param {number} mixed
 * @returns {number}
 */
export function burial_rate(accretion, mixed) {
    const ret = wasm.burial_rate(accretion, mixed);
    return ret;
}

/**
 * Clear-sky shortwave radiation at the surface, W/m², at `lat`, `lon` at
 * `t` s UTC (`fate::clear_sky_shortwave`).
 * @param {number} lat
 * @param {number} lon
 * @param {number} t
 * @returns {number}
 */
export function clear_sky_shortwave(lat, lon, t) {
    const ret = wasm.clear_sky_shortwave(lat, lon, t);
    return ret;
}

/**
 * A skimmer's effective recovery, m³/s, from its rated throughput, m³/h,
 * and the share of it that is oil (`fate::effective_recovery`).
 * @param {number} rated_m3_h
 * @param {number} efficiency
 * @returns {number}
 */
export function effective_recovery(rated_m3_h, efficiency) {
    const ret = wasm.effective_recovery(rated_m3_h, efficiency);
    return ret;
}

/**
 * The fraction of an oil evaporated by `age` s (`fate::Evaporation`).
 * @param {boolean} logarithmic
 * @param {number} a
 * @param {number} b
 * @param {number} temperature
 * @param {number} most
 * @param {number} age
 * @returns {number}
 */
export function evaporated_fraction(logarithmic, a, b, temperature, most, age) {
    const ret = wasm.evaporated_fraction(logarithmic, a, b, temperature, most, age);
    return ret;
}

/**
 * The age, s, at which an oil has evaporated `onset` of its mass, when its
 * emulsion starts (`fate::Evaporation::age_at`); 0 for no evaporation law.
 * @param {boolean} logarithmic
 * @param {number} a
 * @param {number} b
 * @param {number} temperature
 * @param {number} most
 * @param {number} onset
 * @returns {number}
 */
export function oil_emulsion_onset(logarithmic, a, b, temperature, most, onset) {
    const ret = wasm.oil_emulsion_onset(logarithmic, a, b, temperature, most, onset);
    return ret;
}

/**
 * Oxygen at saturation in fresh water, mg/L (`fate::oxygen_saturation`).
 * @param {number} t_c
 * @returns {number}
 */
export function oxygen_saturation(t_c) {
    const ret = wasm.oxygen_saturation(t_c);
    return ret;
}

/**
 * O'Connor and Dobbins's reaeration rate at 20 °C, 1/s (`fate::reaeration`).
 * @param {number} u
 * @param {number} h
 * @returns {number}
 */
export function reaeration(u, h) {
    const ret = wasm.reaeration(u, h);
    return ret;
}
function __wbg_get_imports() {
    const import0 = {
        __proto__: null,
        __wbg_Error_208446807d0d1e30: function(arg0, arg1) {
            const ret = Error(getStringFromWasm0(arg0, arg1));
            return ret;
        },
        __wbg___wbindgen_string_get_7ce8eee7fd327545: function(arg0, arg1) {
            const obj = arg1;
            const ret = typeof(obj) === 'string' ? obj : undefined;
            var ptr1 = isLikeNone(ret) ? 0 : passStringToWasm0(ret, wasm.__wbindgen_malloc, wasm.__wbindgen_realloc);
            var len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg___wbindgen_throw_4c88d8bf264fd984: function(arg0, arg1) {
            throw new Error(getStringFromWasm0(arg0, arg1));
        },
        __wbindgen_init_externref_table: function() {
            const table = wasm.__wbindgen_externrefs;
            table.set(0, undefined);
            table.set(1024, undefined);
            table.set(1025, null);
            table.set(1026, true);
            table.set(1027, false);
        },
    };
    return {
        __proto__: null,
        "./fdmr_wasm_bg.js": import0,
    };
}

const EngineFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_engine_free(ptr, 1));
const MeshEngineFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_meshengine_free(ptr, 1));
const MeshFrameFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_meshframe_free(ptr, 1));
const NetworkEngineFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_networkengine_free(ptr, 1));
const NetworkFrameFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_networkframe_free(ptr, 1));
const RegionFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_region_free(ptr, 1));
const RegionBalanceFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_regionbalance_free(ptr, 1));
const RiverFrameFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_riverframe_free(ptr, 1));
const SubstanceFinalization = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(ptr => wasm.__wbg_substance_free(ptr, 1));

function addToExternrefTable0(obj) {
    const idx = wasm.__externref_table_alloc();
    wasm.__wbindgen_externrefs.set(idx, obj);
    return idx;
}

function _assertClass(instance, klass) {
    if (!(instance instanceof klass)) {
        throw new Error(`expected instance of ${klass.name}`);
    }
}

function getArrayF32FromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return getFloat32ArrayMemory0().subarray(ptr / 4, ptr / 4 + len);
}

function getArrayF64FromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return getFloat64ArrayMemory0().subarray(ptr / 8, ptr / 8 + len);
}

function getArrayU32FromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return getUint32ArrayMemory0().subarray(ptr / 4, ptr / 4 + len);
}

let cachedDataViewMemory0 = null;
function getDataViewMemory0() {
    if (cachedDataViewMemory0 === null || cachedDataViewMemory0.buffer.detached === true || (cachedDataViewMemory0.buffer.detached === undefined && cachedDataViewMemory0.buffer !== wasm.memory.buffer)) {
        cachedDataViewMemory0 = new DataView(wasm.memory.buffer);
    }
    return cachedDataViewMemory0;
}

let cachedFloat32ArrayMemory0 = null;
function getFloat32ArrayMemory0() {
    if (cachedFloat32ArrayMemory0 === null || cachedFloat32ArrayMemory0.byteLength === 0) {
        cachedFloat32ArrayMemory0 = new Float32Array(wasm.memory.buffer);
    }
    return cachedFloat32ArrayMemory0;
}

let cachedFloat64ArrayMemory0 = null;
function getFloat64ArrayMemory0() {
    if (cachedFloat64ArrayMemory0 === null || cachedFloat64ArrayMemory0.byteLength === 0) {
        cachedFloat64ArrayMemory0 = new Float64Array(wasm.memory.buffer);
    }
    return cachedFloat64ArrayMemory0;
}

function getStringFromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return decodeText(getUint8ArrayMemory0().subarray(ptr, ptr + len));
}

let cachedUint32ArrayMemory0 = null;
function getUint32ArrayMemory0() {
    if (cachedUint32ArrayMemory0 === null || cachedUint32ArrayMemory0.byteLength === 0) {
        cachedUint32ArrayMemory0 = new Uint32Array(wasm.memory.buffer);
    }
    return cachedUint32ArrayMemory0;
}

let cachedUint8ArrayMemory0 = null;
function getUint8ArrayMemory0() {
    if (cachedUint8ArrayMemory0 === null || cachedUint8ArrayMemory0.byteLength === 0) {
        cachedUint8ArrayMemory0 = new Uint8Array(wasm.memory.buffer);
    }
    return cachedUint8ArrayMemory0;
}

function isLikeNone(x) {
    return x === undefined || x === null;
}

function passArray32ToWasm0(arg, malloc) {
    const ptr = malloc(arg.length * 4, 4) >>> 0;
    getUint32ArrayMemory0().set(arg, ptr / 4);
    WASM_VECTOR_LEN = arg.length;
    return ptr;
}

function passArray8ToWasm0(arg, malloc) {
    const ptr = malloc(arg.length * 1, 1) >>> 0;
    getUint8ArrayMemory0().set(arg, ptr / 1);
    WASM_VECTOR_LEN = arg.length;
    return ptr;
}

function passArrayF64ToWasm0(arg, malloc) {
    const ptr = malloc(arg.length * 8, 8) >>> 0;
    getFloat64ArrayMemory0().set(arg, ptr / 8);
    WASM_VECTOR_LEN = arg.length;
    return ptr;
}

function passArrayJsValueToWasm0(array, malloc) {
    const ptr = malloc(array.length * 4, 4) >>> 0;
    for (let i = 0; i < array.length; i++) {
        const add = addToExternrefTable0(array[i]);
        getDataViewMemory0().setUint32(ptr + 4 * i, add, true);
    }
    WASM_VECTOR_LEN = array.length;
    return ptr;
}

function passStringToWasm0(arg, malloc, realloc) {
    if (realloc === undefined) {
        const buf = cachedTextEncoder.encode(arg);
        const ptr = malloc(buf.length, 1) >>> 0;
        getUint8ArrayMemory0().subarray(ptr, ptr + buf.length).set(buf);
        WASM_VECTOR_LEN = buf.length;
        return ptr;
    }

    let len = arg.length;
    let ptr = malloc(len, 1) >>> 0;

    const mem = getUint8ArrayMemory0();

    let offset = 0;

    for (; offset < len; offset++) {
        const code = arg.charCodeAt(offset);
        if (code > 0x7F) break;
        mem[ptr + offset] = code;
    }
    if (offset !== len) {
        if (offset !== 0) {
            arg = arg.slice(offset);
        }
        ptr = realloc(ptr, len, len = offset + arg.length * 3, 1) >>> 0;
        const view = getUint8ArrayMemory0().subarray(ptr + offset, ptr + len);
        const ret = cachedTextEncoder.encodeInto(arg, view);

        offset += ret.written;
        ptr = realloc(ptr, len, offset, 1) >>> 0;
    }

    WASM_VECTOR_LEN = offset;
    return ptr;
}

function takeFromExternrefTable0(idx) {
    const value = wasm.__wbindgen_externrefs.get(idx);
    wasm.__externref_table_dealloc(idx);
    return value;
}

let cachedTextDecoder = new TextDecoder('utf-8', { ignoreBOM: true });
cachedTextDecoder.decode();
const MAX_SAFARI_DECODE_BYTES = 2146435072;
let numBytesDecoded = 0;
function decodeText(bytes) {
    numBytesDecoded += bytes.length;
    if (numBytesDecoded >= MAX_SAFARI_DECODE_BYTES) {
        cachedTextDecoder = new TextDecoder('utf-8', { ignoreBOM: true });
        cachedTextDecoder.decode();
        numBytesDecoded = bytes.length;
    }
    return cachedTextDecoder.decode(bytes);
}

const cachedTextEncoder = new TextEncoder();

if (!('encodeInto' in cachedTextEncoder)) {
    cachedTextEncoder.encodeInto = function (arg, view) {
        const buf = cachedTextEncoder.encode(arg);
        view.set(buf);
        return {
            read: arg.length,
            written: buf.length
        };
    };
}

let WASM_VECTOR_LEN = 0;

let wasmModule, wasmInstance, wasm;
function __wbg_finalize_init(instance, module) {
    wasmInstance = instance;
    wasm = instance.exports;
    wasmModule = module;
    cachedDataViewMemory0 = null;
    cachedFloat32ArrayMemory0 = null;
    cachedFloat64ArrayMemory0 = null;
    cachedUint32ArrayMemory0 = null;
    cachedUint8ArrayMemory0 = null;
    wasm.__wbindgen_start();
    return wasm;
}

async function __wbg_load(module, imports) {
    if (typeof Response === 'function' && module instanceof Response) {
        if (!module.ok) {
            throw new Error(`failed to fetch Wasm: ${module.status} ${module.statusText} fetching '${module.url}'`);
        }

        if (typeof WebAssembly.instantiateStreaming === 'function') {
            try {
                return await WebAssembly.instantiateStreaming(module, imports);
            } catch (e) {
                const validResponse = expectedResponseType(module.type);

                if (validResponse && module.headers.get('Content-Type') !== 'application/wasm') {
                    console.warn("`WebAssembly.instantiateStreaming` failed because your server does not serve Wasm with `application/wasm` MIME type. Falling back to `WebAssembly.instantiate` which is slower. Original error:\n", e);

                } else { throw e; }
            }
        }

        const bytes = await module.arrayBuffer();
        return await WebAssembly.instantiate(bytes, imports);
    } else {
        const instance = await WebAssembly.instantiate(module, imports);

        if (instance instanceof WebAssembly.Instance) {
            return { instance, module };
        } else {
            return instance;
        }
    }

    function expectedResponseType(type) {
        switch (type) {
            case 'basic': case 'cors': case 'default': return true;
        }
        return false;
    }
}

function initSync(module) {
    if (wasm !== undefined) return wasm;


    if (module !== undefined) {
        if (Object.getPrototypeOf(module) === Object.prototype) {
            ({module} = module)
        } else {
            console.warn('using deprecated parameters for `initSync()`; pass a single object instead')
        }
    }

    const imports = __wbg_get_imports();
    if (!(module instanceof WebAssembly.Module)) {
        module = new WebAssembly.Module(module);
    }
    const instance = new WebAssembly.Instance(module, imports);
    return __wbg_finalize_init(instance, module);
}

let __wbg_init_promise;
async function __wbg_init(module_or_path) {
    if (wasm !== undefined) return wasm;
    if (__wbg_init_promise === undefined) {
        __wbg_init_promise = __wbg_init_once(module_or_path);
        __wbg_init_promise.catch(() => { __wbg_init_promise = undefined; });
    }
    return __wbg_init_promise;
}

async function __wbg_init_once(module_or_path) {

    if (module_or_path !== undefined) {
        if (Object.getPrototypeOf(module_or_path) === Object.prototype) {
            ({module_or_path} = module_or_path)
        } else {
            console.warn('using deprecated parameters for the initialization function; pass a single object instead')
        }
    }

    if (module_or_path === undefined) {
        module_or_path = new URL('fdmr_wasm_bg.wasm', import.meta.url);
    }
    const imports = __wbg_get_imports();

    if (typeof module_or_path === 'string' || (typeof Request === 'function' && module_or_path instanceof Request) || (typeof URL === 'function' && module_or_path instanceof URL)) {
        module_or_path = fetch(module_or_path);
    }

    const { instance, module } = await __wbg_load(await module_or_path, imports);

    return __wbg_finalize_init(instance, module);
}

export { initSync, __wbg_init as default };
