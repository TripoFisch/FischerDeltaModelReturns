//! Python bindings to the math library and the published format
//! (specification section 4.2).
//!
//! Thin wrappers only: every calculation lives in `fdmr-math` and every byte
//! of the format in `fdmr-format`, so the model runner (Python) and the compute
//! engine (Rust, in the browser) share the same code. The mesh tracer is the
//! compute engine's own (`fdmr-compute`), for the runner's parcel runs (#110).
//! Arguments and results are plain numbers, strings and lists.

#![allow(clippy::needless_pass_by_value)] // PyO3 hands over owned lists

use std::fs::File;
use std::io::{BufReader, BufWriter};

use fdmr_format::{Encoding, Field, FieldFile};
use fdmr_math::saint_venant::{
    Basin, Channel, Device, Element, Facing, Flooded, Forcing, Gate, Link, Network, Opening, Pool,
    Section, Settings, Shape, State, Structure, Workspace,
};
use fdmr_math::shallow2d::{Breach, Grid, Scheme, Side, Vegetation};
use fdmr_math::{anderson, certainty, dispersion, geometry, parcel, routing, salinity, signal};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

mod biology_bindings;
mod ice_bindings;
#[cfg(feature = "hydraulic-midpoint")]
mod midpoint_bindings;
mod sediment_bindings;
mod wave_bindings;

/// One field to write: (name, unit, quantised, values).
type FieldSpec = (String, String, bool, Vec<f32>);

/// Write a field file (`docs/format.md`). Values are `steps x layers x elements`,
/// element index fastest; `NaN` means no value.
#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn write_field_file(
    path: String,
    reach: String,
    dims: u8,
    elements: u32,
    layers: u32,
    steps: u32,
    t0: i64,
    step_s: u32,
    fields: Vec<FieldSpec>,
) -> PyResult<()> {
    let file = FieldFile {
        reach,
        dims,
        elements,
        layers,
        steps,
        t0,
        step_s,
        fields: fields
            .into_iter()
            .map(|(name, unit, quantised, values)| Field {
                name,
                unit,
                encoding: if quantised {
                    Encoding::QuantisedI16
                } else {
                    Encoding::F32
                },
                values,
            })
            .collect(),
    };
    let mut w = BufWriter::new(File::create(&path)?);
    file.write_to(&mut w)
        .map_err(|e| PyValueError::new_err(e.to_string()))
}

/// Read a field file. Returns `(reach, dims, elements, layers, steps, t0, step_s,
/// [(name, unit, values)])`.
#[pyfunction]
#[allow(clippy::type_complexity)]
fn read_field_file(
    path: String,
) -> PyResult<(
    String,
    u8,
    u32,
    u32,
    u32,
    i64,
    u32,
    Vec<(String, String, Vec<f32>)>,
)> {
    let mut r = BufReader::new(File::open(&path)?);
    let f = FieldFile::read_from(&mut r).map_err(|e| PyValueError::new_err(e.to_string()))?;
    let fields = f
        .fields
        .into_iter()
        .map(|x| (x.name, x.unit, x.values))
        .collect();
    Ok((
        f.reach, f.dims, f.elements, f.layers, f.steps, f.t0, f.step_s, fields,
    ))
}

/// Shear velocity √(g d S), m/s.
#[pyfunction]
fn shear_velocity(depth: f64, slope: f64) -> f64 {
    dispersion::shear_velocity(depth, slope)
}

/// Fischer's longitudinal dispersion estimate, m²/s.
#[pyfunction]
fn fischer_k(velocity: f64, width: f64, depth: f64, shear_velocity: f64) -> f64 {
    dispersion::fischer_k(velocity, width, depth, shear_velocity)
}

/// Godin's tidal filter (`fdmr_math::signal::godin`, ref:godin1972): the subtidal
/// part of a series sampled `per_hour` times an hour; a NaN makes only the
/// windows it falls in missing.
#[pyfunction]
fn godin(x: Vec<f64>, per_hour: f64) -> Vec<f64> {
    fdmr_math::signal::godin(&x, per_hour)
}

/// How many samples at each end `godin` cannot fully average (`fdmr_math::signal::godin_edge`).
#[pyfunction]
fn godin_edge(per_hour: f64) -> usize {
    fdmr_math::signal::godin_edge(per_hour)
}

/// `shear_velocity` for every depth at once (one slope), m/s.
#[pyfunction]
fn shear_velocities(depths: Vec<f64>, slope: f64) -> Vec<f64> {
    depths
        .iter()
        .map(|&d| dispersion::shear_velocity(d, slope))
        .collect()
}

/// `fischer_k` for every step at once, m²/s: the four lists the same length.
#[pyfunction]
fn fischer_ks(
    velocity: Vec<f64>,
    width: Vec<f64>,
    depth: Vec<f64>,
    shear_velocity: Vec<f64>,
) -> PyResult<Vec<f64>> {
    let n = velocity.len();
    if width.len() != n || depth.len() != n || shear_velocity.len() != n {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "velocity, width, depth and shear_velocity must be the same length",
        ));
    }
    Ok((0..n)
        .map(|i| dispersion::fischer_k(velocity[i], width[i], depth[i], shear_velocity[i]))
        .collect())
}

/// `dispersion::transverse_mixing` (Deng et al.'s lateral mixing) for every
/// step at once, m²/s: the four lists the same length.
#[pyfunction]
fn transverse_mixings(
    velocity: Vec<f64>,
    width: Vec<f64>,
    depth: Vec<f64>,
    shear_velocity: Vec<f64>,
) -> PyResult<Vec<f64>> {
    let n = velocity.len();
    if width.len() != n || depth.len() != n || shear_velocity.len() != n {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "velocity, width, depth and shear_velocity must be the same length",
        ));
    }
    Ok((0..n)
        .map(|i| dispersion::transverse_mixing(velocity[i], width[i], depth[i], shear_velocity[i]))
        .collect())
}

/// How far below a release Fischer's dispersion holds, m (Fischer 1966, eq. 57, t/T > 6).
#[pyfunction]
fn fickian_distance(velocity: f64, length: f64, hydraulic_radius: f64, shear_velocity: f64) -> f64 {
    dispersion::fickian_distance(velocity, length, hydraulic_radius, shear_velocity)
}

/// The engine's seeded random number generator (`fdmr_math::rng`), for the
/// parcel steps below: the same seed gives the same draws as in Rust.
#[pyclass(name = "Rng")]
struct PyRng(fdmr_math::rng::Rng);

#[pymethods]
impl PyRng {
    #[new]
    fn new(seed: u64) -> Self {
        Self(fdmr_math::rng::Rng::new(seed))
    }

    /// Uniform in [0, 1).
    fn uniform(&mut self) -> f64 {
        self.0.uniform()
    }

    /// Standard normal.
    fn normal(&mut self) -> f64 {
        self.0.normal()
    }
}

/// The strength c of the cross-channel velocity profile (`dispersion::shear_profile_c`).
#[pyfunction]
fn shear_profile_c() -> f64 {
    dispersion::shear_profile_c()
}

/// One step by the shear across a channel (`parcel::step_shear`): returns
/// (chainage m, place across −1 to 1).
#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn step_shear(
    x: f64,
    lat: f64,
    u: f64,
    c: f64,
    eps: f64,
    width: f64,
    dt: f64,
    mut rng: PyRefMut<'_, PyRng>,
) -> (f64, f64) {
    parcel::step_shear(x, lat, u, c, eps, width, dt, &mut rng.0)
}

/// Whether a parcel is in dead-zone storage after a step (`parcel::dead_zone_switch`).
#[pyfunction]
fn dead_zone_switch(stored: bool, beta: f64, dt: f64, mut rng: PyRefMut<'_, PyRng>) -> bool {
    parcel::dead_zone_switch(stored, beta, dt, &mut rng.0)
}

/// N parcels moved `steps` steps through a uniform reach in the engine's
/// order (`parcel::move_in_reach`): returns their (chainages, places across,
/// stored), the three lists the same length.
#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn move_in_reach(
    mut x: Vec<f64>,
    mut lat: Vec<f64>,
    mut stored: Vec<bool>,
    u: f64,
    width: f64,
    eps: f64,
    beta: f64,
    dt: f64,
    steps: u32,
    seed: u64,
) -> PyResult<(Vec<f64>, Vec<f64>, Vec<bool>)> {
    if lat.len() != x.len() || stored.len() != x.len() {
        return Err(PyValueError::new_err(
            "x, lat and stored must be the same length",
        ));
    }
    parcel::move_in_reach(
        &mut x,
        &mut lat,
        &mut stored,
        u,
        width,
        eps,
        beta,
        dt,
        steps,
        seed,
    );
    Ok((x, lat, stored))
}

/// When parcels released at the top of a uniform reach at the times
/// `release`, s, reach its end (`parcel::reach_arrivals`), s; NaN if not by
/// `t_end`.
#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn reach_arrivals(
    release: Vec<f64>,
    length: f64,
    u: f64,
    width: f64,
    eps: f64,
    beta: f64,
    dt: f64,
    t_end: f64,
    seed: u64,
) -> Vec<f64> {
    parcel::reach_arrivals(&release, length, u, width, eps, beta, dt, t_end, seed)
}

/// Bank-gated two-zone dead-zone storage arrivals (`parcel::reach_arrivals_bank_storage`), s.
#[pyfunction]
#[pyo3(signature = (release, length, u, width, eps, beta, exchange, bank_frac, init_bank, dt, t_end, seed))]
#[allow(clippy::too_many_arguments)]
fn reach_arrivals_bank_storage(
    release: Vec<f64>,
    length: f64,
    u: f64,
    width: f64,
    eps: f64,
    beta: f64,
    exchange: f64,
    bank_frac: f64,
    init_bank: bool,
    dt: f64,
    t_end: f64,
    seed: u64,
) -> Vec<f64> {
    parcel::reach_arrivals_bank_storage(
        &release, length, u, width, eps, beta, exchange, bank_frac, init_bank, dt, t_end, seed,
    )
}

/// Fit y = a·Qᵇ. Returns (a, b, r², n) or None.
#[pyfunction]
fn fit_power_law(q: Vec<f64>, y: Vec<f64>) -> Option<(f64, f64, f64, usize)> {
    geometry::fit_power_law(&q, &y).map(|f| (f.law.a, f.law.b, f.r2, f.n))
}

/// Lag (s) by which `downstream` follows `upstream`, or None.
#[pyfunction]
fn lag_by_cross_correlation(
    upstream: Vec<f64>,
    downstream: Vec<f64>,
    step: f64,
    max_lag_steps: usize,
) -> Option<f64> {
    signal::lag_by_cross_correlation(&upstream, &downstream, step, max_lag_steps)
}

/// (lag s, correlation at the peak) by which `downstream` follows `upstream`, or None.
#[pyfunction]
fn cross_correlation_peak(
    upstream: Vec<f64>,
    downstream: Vec<f64>,
    step: f64,
    max_lag_steps: usize,
) -> Option<(f64, f64)> {
    signal::cross_correlation_peak(&upstream, &downstream, step, max_lag_steps)
}

/// Route an inflow series down one segment (variable lag-and-route).
#[pyfunction]
fn route(
    inflow: Vec<f64>,
    step: f64,
    travel_a: f64,
    travel_b: f64,
    atten_a: f64,
    atten_b: f64,
) -> Vec<f64> {
    let seg = routing::SegmentRouting {
        travel_a,
        travel_b,
        atten_a,
        atten_b,
    };
    routing::route(&inflow, step, &seg)
}

/// Certainty of a reach's flow `t` s after now (negative for the past): 1 to the
/// end of the solid forecast, then falling linearly to `floor` at `forecast_end`.
#[pyfunction]
fn certainty_at(t: f64, solid_until: f64, forecast_end: f64, floor: f64) -> f64 {
    certainty::ReachCertainty {
        solid_until,
        forecast_end,
        floor,
    }
    .at(t)
}

/// Practical salinity (psu) for each specific conductance (µS/cm at 25 °C).
#[pyfunction]
fn practical_salinity(specific_conductance: Vec<f64>) -> Vec<f64> {
    specific_conductance
        .into_iter()
        .map(salinity::practical_salinity)
        .collect()
}

/// A cross-section: levels, top widths and wetted perimeters (m).
type SectionSpec = (Vec<f64>, Vec<f64>, Vec<f64>);
/// A channel: up node, down node, length (m), Manning's n, its sections.
type ChannelSpec = (usize, usize, f64, f64, Vec<SectionSpec>);
/// An opening: node, `coef_in`, `coef_out` (m²), its prescribed parameter (-1
/// for the orifice law), and the channel ends facing it: (channel, end 0/1, cosine).
type OpeningSpec = (usize, f64, f64, i64, Vec<(usize, usize, f64)>);
/// A pool: its basin (levels, areas), its openings, and the parameter giving
/// a flow straight into it (-1 for none).
type PoolSpec = ((Vec<f64>, Vec<f64>), Vec<OpeningSpec>, i64);
/// A flooded area (`fdmr_math::shallow2d`): nx, ny, cell size (m), each cell's
/// bed (m; NaN for land), each cell's Manning's n, its breaches (node,
/// faces: cell and side, 0 west, 1 east, 2 south, 3 north, and each face's
/// crest, m, where the breach stands on a bank, empty where it does not), the
/// parameters giving the wind east and north (-1 for none), and its
/// vegetation: each cell's type (an index into the types, -1 for none) and
/// cover (0 to 1), and the types, each a name and its drag per unit depth at
/// full cover (1/m). Empty lists for no vegetation.
type FloodedSpec = (
    usize,
    usize,
    f64,
    Vec<f64>,
    Vec<f64>,
    Vec<(usize, Vec<(usize, u8)>, Vec<f64>)>,
    (i64, i64),
    (Vec<i64>, Vec<f64>, Vec<(String, f64)>),
);
/// A gate's device (`fdmr_math::saint_venant::Device`): shape (0 weir, 1
/// pipe), width or radius (m), crest or invert (m), height (m), count,
/// coefficients from -> to and to -> from, operating fractions the same.
type DeviceSpec = (u8, f64, f64, f64, f64, f64, f64, f64, f64);
/// A gate between two nodes: from node, to node, its devices, and its first
/// parameter giving its settings (-1: they stand as given).
type GateSpec = (usize, usize, Vec<DeviceSpec>, i64);
/// A pool's opening made a gate: pool, opening, its devices, and its first
/// parameter giving its settings (-1: they stand as given).
type PoolGateSpec = (usize, usize, Vec<DeviceSpec>, i64);
/// The start: node levels, each channel's point levels and flows, each element's unknowns.
type Initial = (Vec<f64>, Vec<(Vec<f64>, Vec<f64>)>, Vec<Vec<f64>>);
/// A node and its series, one value per step.
type NodeSeries = Vec<(usize, Vec<f64>)>;
/// Every `every` steps: node levels, each channel's end flows (up, down),
/// each element's unknowns followed by the water it holds (m³), and, with
/// `points`, each channel's state (`channel_state`), the start's first.
type RunOutput = (Vec<Vec<f64>>, Vec<Vec<f64>>, Vec<Vec<f64>>, Vec<Vec<f64>>);

/// Every channel's state, one after another: each point's level, then each
/// point's flow, then the area at its two ends and the water it holds
/// (`Network::channel_volumes`), for a transport model to be handed (#120).
fn channel_state(net: &Network, s: &State) -> Vec<f64> {
    let volumes = net.channel_volumes(s);
    let mut out = Vec::new();
    for (c, ch) in net.channels().iter().enumerate() {
        let m = ch.sections.len();
        out.extend_from_slice(&s.z[c]);
        out.extend_from_slice(&s.q[c]);
        out.push(ch.sections[0].props(s.z[c][0]).area);
        out.push(ch.sections[m - 1].props(s.z[c][m - 1]).area);
        out.push(volumes[c]);
    }
    out
}

fn structure(devices: Vec<DeviceSpec>, settings: i64) -> Structure {
    Structure {
        devices: devices
            .into_iter()
            .map(
                |(shape, width, base, height, count, cf, cb, of, ob)| Device {
                    shape: if shape == 1 { Shape::Pipe } else { Shape::Weir },
                    width,
                    base,
                    height,
                    count,
                    coef: [cf, cb],
                    op: [of, ob],
                },
            )
            .collect(),
        settings: usize::try_from(settings).ok(),
    }
}

// Duration, both end flows per channel, and element summary at an accepted substep.
type FlowPart = (f64, Vec<f64>, Vec<f64>);

/// A network built from its specs, its state, and its forcing's series,
/// stepped one step at a time.
struct Run {
    net: Network,
    state: State,
    ws: Workspace,
    forcing: Forcing,
    set: Settings,
    dt: f64,
    steps: usize,
    stage: NodeSeries,
    inflow: NodeSeries,
    params: Vec<(usize, usize, Vec<f64>)>,
    next: usize,
    /// The forcing at the last step's end: the next step's start, for a step
    /// taken in parts (`Network::step_adaptive_fast`).
    before: Option<Forcing>,
    /// Steps that needed parts.
    in_parts: usize,
    flow_parts: Vec<FlowPart>,
    max_dz: f64,
    threads: usize,
}

impl Run {
    #[allow(clippy::too_many_arguments, clippy::too_many_lines)]
    fn build(
        nodes: usize,
        channels: Vec<ChannelSpec>,
        pools: Vec<PoolSpec>,
        links: Vec<(usize, usize)>,
        flooded: Vec<FloodedSpec>,
        initial: Initial,
        dt: f64,
        steps: usize,
        theta: f64,
        tolerance: f64,
        stage: NodeSeries,
        inflow: NodeSeries,
        params: Vec<(usize, usize, Vec<f64>)>,
        gates: Vec<GateSpec>,
        pool_gates: Vec<PoolGateSpec>,
        midpoints: Vec<Vec<SectionSpec>>,
        flooded_scheme: &str,
    ) -> PyResult<Self> {
        let err = PyValueError::new_err;
        let flooded_scheme = flooded_scheme_of(flooded_scheme)?;
        if !midpoints.is_empty() && midpoints.len() != channels.len() {
            return Err(PyValueError::new_err(
                "midpoints: one list per channel, or none",
            ));
        }
        let mut mids = midpoints.into_iter();
        let mut chans = Vec::with_capacity(channels.len());
        for (i, (up, down, length, manning, secs)) in channels.into_iter().enumerate() {
            let build = |secs: Vec<SectionSpec>| {
                secs.into_iter()
                    .map(|(z, w, p)| Section::new(z, w, p))
                    .collect::<Result<Vec<_>, _>>()
                    .map_err(|e| err(format!("channel {i}: {e}")))
            };
            let sections = build(secs)?;
            let midpoints = build(mids.next().unwrap_or_default())?;
            chans.push(Channel {
                up,
                down,
                length,
                manning,
                sections,
                midpoints,
            });
        }
        let mut pool_list = Vec::with_capacity(pools.len());
        for (i, ((z, a), ops, inflow)) in pools.into_iter().enumerate() {
            let basin = Basin::new(z, a).map_err(|e| err(format!("pool {i}: {e}")))?;
            let openings = ops
                .into_iter()
                .map(|(node, cin, cout, p, facing)| {
                    let mut o = match usize::try_from(p) {
                        Ok(k) => Opening::prescribed(node, k),
                        Err(_) => Opening::orifice(node, cin, cout),
                    };
                    o.facing = facing
                        .into_iter()
                        .map(|(channel, end, cos)| Facing { channel, end, cos })
                        .collect();
                    o
                })
                .collect();
            pool_list.push(Pool {
                basin,
                openings,
                inflow: usize::try_from(inflow).ok(),
            });
        }
        for (p, k, devices, settings) in pool_gates {
            let o = pool_list
                .get_mut(p)
                .and_then(|pool| pool.openings.get_mut(k))
                .ok_or_else(|| err(format!("pool {p} has no opening {k} to gate")))?;
            *o = Opening::gated(o.node, structure(devices, settings));
        }
        let mut elements: Vec<Box<dyn Element>> = Vec::new();
        for pool in pool_list {
            elements.push(Box::new(pool));
        }
        for (from, to) in links {
            elements.push(Box::new(Link { from, to, param: 0 }));
        }
        for (from, to, devices, settings) in gates {
            elements.push(Box::new(Gate {
                from,
                to,
                structure: structure(devices, settings),
            }));
        }
        let first_flooded = elements.len();
        for (nx, ny, dx, bed, manning, breaches, (wx, wy), (kinds, cover, types)) in flooded {
            let cells = nx * ny;
            if bed.len() != cells || manning.len() != cells {
                return Err(err(
                    "a flooded area needs a bed and a Manning's n per cell".to_string()
                ));
            }
            let (kind, cover) = if kinds.is_empty() {
                (vec![None; cells], vec![0.0; cells])
            } else {
                let bad = |k: &i64| usize::try_from(*k).is_ok_and(|k| k >= types.len());
                if kinds.len() != cells || cover.len() != cells || kinds.iter().any(bad) {
                    return Err(err(
                        "a flooded area's vegetation needs a type and a cover per cell".to_string(),
                    ));
                }
                let kind = kinds.iter().map(|&k| usize::try_from(k).ok()).collect();
                (kind, cover)
            };
            let side = |s: u8| match s {
                0 => Side::West,
                1 => Side::East,
                2 => Side::South,
                _ => Side::North,
            };
            let grid = Grid {
                nx,
                ny,
                dx,
                bed: bed
                    .into_iter()
                    .map(|b| b.is_finite().then_some(b))
                    .collect(),
                manning,
                kind,
                cover,
                vegetation: types
                    .into_iter()
                    .map(|(name, drag)| Vegetation { name, drag })
                    .collect(),
                scheme: flooded_scheme,
            };
            let breaches = breaches
                .into_iter()
                .map(|(node, faces, crest)| {
                    if !crest.is_empty() && crest.len() != faces.len() {
                        return Err(err("a breach on a bank needs a crest per face".to_string()));
                    }
                    Ok(Breach {
                        node,
                        faces: faces.into_iter().map(|(c, s)| (c, side(s))).collect(),
                        crest,
                    })
                })
                .collect::<PyResult<Vec<_>>>()?;
            let wind = match (usize::try_from(wx), usize::try_from(wy)) {
                (Ok(a), Ok(b)) => Some((a, b)),
                _ => None,
            };
            elements.push(Box::new(Flooded {
                grid,
                breaches,
                wind,
            }));
        }
        let n_el = elements.len();
        let net = Network::new(nodes, chans, elements).map_err(|e| err(e.to_string()))?;
        let mut s = net.at_rest(0.0);
        let (node_z, chan, el) = initial;
        if node_z.len() != nodes || chan.len() != s.z.len() || el.len() != n_el {
            return Err(err(
                "the initial state does not match the network".to_string()
            ));
        }
        s.node_z = node_z;
        for (c, (z, q)) in chan.into_iter().enumerate() {
            if z.len() != s.z[c].len() || q.len() != s.q[c].len() {
                return Err(err(format!(
                    "channel {c}: initial levels and flows need one per point"
                )));
            }
            s.z[c] = z;
            s.q[c] = q;
        }
        for (e, u) in el.into_iter().enumerate() {
            if e >= first_flooded && u.len() == 1 {
                // A flooded area starts from still water at the level given.
                s.elements[e] = net.element_at_rest(e, u[0]);
                continue;
            }
            if u.len() != s.elements[e].len() {
                return Err(err(format!(
                    "element {e}: initial unknowns of the wrong length"
                )));
            }
            s.elements[e] = u;
        }
        let short = |v: &Vec<f64>| v.len() < steps;
        if stage
            .iter()
            .chain(&inflow)
            .any(|(n, v)| *n >= nodes || short(v))
            || params.iter().any(|(e, _, v)| *e >= n_el || short(v))
        {
            return Err(err(
                "a series names a node or element that is not there, or is shorter than the run"
                    .to_string(),
            ));
        }
        let mut forcing = Forcing::none(nodes);
        forcing.params = vec![Vec::new(); n_el];
        for (e, k, _) in &params {
            if forcing.params[*e].len() <= *k {
                forcing.params[*e].resize(k + 1, 0.0);
            }
        }
        let ws = net.workspace(&s);
        Ok(Self {
            net,
            state: s,
            ws,
            forcing,
            set: Settings {
                theta,
                tolerance,
                max_iterations: 40,
            },
            dt,
            steps,
            stage,
            inflow,
            params,
            next: 0,
            before: None,
            in_parts: 0,
            flow_parts: Vec::new(),
            max_dz: 0.0,
            threads: 1,
        })
    }

    /// The next step: its series' values, with `params` (element, parameter,
    /// value) replacing theirs and `inflow` (node, m³/s) added. Returns
    /// how many parts the step took (1 unless it failed whole).
    fn step(&mut self, params: &[(usize, usize, f64)], inflow: &[(usize, f64)]) -> PyResult<usize> {
        let err = PyValueError::new_err;
        let i = self.next;
        if i >= self.steps {
            return Err(err(format!("the run has only {} steps", self.steps)));
        }
        let f = &mut self.forcing;
        f.stage.iter_mut().for_each(|x| *x = None);
        for (n, v) in &self.stage {
            f.stage[*n] = Some(v[i]);
        }
        f.inflow.iter_mut().for_each(|x| *x = 0.0);
        for (n, v) in &self.inflow {
            f.inflow[*n] += v[i];
        }
        for (e, k, v) in &self.params {
            f.params[*e][*k] = v[i];
        }
        for &(e, k, v) in params {
            let p = f
                .params
                .get_mut(e)
                .ok_or_else(|| err(format!("no element {e}")))?;
            if p.len() <= k {
                p.resize(k + 1, 0.0);
            }
            p[k] = v;
        }
        for &(n, v) in inflow {
            *f.inflow
                .get_mut(n)
                .ok_or_else(|| err(format!("no node {n}")))? += v;
        }
        let before = self.before.take().unwrap_or_else(|| f.clone());
        let parts = &mut self.flow_parts;
        parts.clear();
        let dt = self.dt;
        let net = &self.net;
        let (taken, _) = net
            .step_adaptive_fast_observed(
                &mut self.state,
                &mut self.ws,
                self.dt,
                &before,
                f,
                &self.set,
                HALVINGS,
                self.max_dz,
                self.threads,
                &mut |seconds, end| {
                    if seconds < dt {
                        let q = end.q.iter().flat_map(|c| [c[0], c[c.len() - 1]]).collect();
                        parts.push((seconds, q, net.element_summary(end)));
                    }
                },
            )
            .map_err(|e| err(format!("step {i}: {e}")))?;
        if taken > 1 {
            self.in_parts += 1;
        }
        self.before = Some(f.clone());
        self.next += 1;
        Ok(taken)
    }

    fn end_flows(&self) -> Vec<f64> {
        self.state
            .q
            .iter()
            .flat_map(|q| [q[0], q[q.len() - 1]])
            .collect()
    }
}

/// Run a channel network (`fdmr_math::saint_venant`) for `steps` steps of `dt`
/// s. Elements are the pools, then one link per `links` entry (from node, to
/// node; its flow is its parameter 0), then one gate per `gates` entry, then
/// the flooded areas. `stage` sets nodes' levels, `inflow` brings flow to
/// nodes (several entries for one node add), `params` gives (element,
/// parameter, series). All series hold a value per step. `pool_gates` makes
/// pools' openings gates. With `points`, every channel's state is returned
/// too, at the start and every `every` steps; without, that list is empty.
/// `midpoints` gives each channel a section at the middle of each reach
/// between its points (`Channel::midpoints`), or none (empty), for every
/// channel or for none.
#[pyfunction]
#[pyo3(signature = (nodes, channels, pools, links, flooded, initial, dt, steps, every, theta, tolerance,
                    stage, inflow, params, points = false, gates = Vec::new(), pool_gates = Vec::new(),
                    midpoints = Vec::new(), flooded_scheme = "semi-implicit", max_dz = 0.0, threads = 1))]
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn saint_venant_run(
    nodes: usize,
    channels: Vec<ChannelSpec>,
    pools: Vec<PoolSpec>,
    links: Vec<(usize, usize)>,
    flooded: Vec<FloodedSpec>,
    initial: Initial,
    dt: f64,
    steps: usize,
    every: usize,
    theta: f64,
    tolerance: f64,
    stage: NodeSeries,
    inflow: NodeSeries,
    params: Vec<(usize, usize, Vec<f64>)>,
    points: bool,
    gates: Vec<GateSpec>,
    pool_gates: Vec<PoolGateSpec>,
    midpoints: Vec<Vec<SectionSpec>>,
    flooded_scheme: &str,
    max_dz: f64,
    threads: usize,
) -> PyResult<RunOutput> {
    let mut run = Run::build(
        nodes,
        channels,
        pools,
        links,
        flooded,
        initial,
        dt,
        steps,
        theta,
        tolerance,
        stage,
        inflow,
        params,
        gates,
        pool_gates,
        midpoints,
        flooded_scheme,
    )?;
    run.max_dz = max_dz;
    run.threads = threads.max(1);
    let every = every.max(1);
    let (mut out_z, mut out_q, mut out_e) = (Vec::new(), Vec::new(), Vec::new());
    let mut out_p = Vec::new();
    if points {
        out_p.push(channel_state(&run.net, &run.state));
    }
    for i in 0..steps {
        run.step(&[], &[])?;
        if (i + 1) % every == 0 {
            out_z.push(run.state.node_z.clone());
            out_q.push(run.end_flows());
            out_e.push(run.net.element_summary(&run.state));
            if points {
                out_p.push(channel_state(&run.net, &run.state));
            }
        }
    }
    if run.in_parts > 0 {
        eprintln!(
            "saint_venant_run: {} of {steps} steps taken in parts",
            run.in_parts
        );
    }
    Ok((out_z, out_q, out_e, out_p))
}

/// A flooded area's scheme by its name (#174).
fn flooded_scheme_of(name: &str) -> PyResult<Scheme> {
    match name {
        "semi-implicit" => Ok(Scheme::SemiImplicit),
        "explicit" => Ok(Scheme::Explicit),
        _ => Err(PyValueError::new_err(format!(
            "no flooded-area scheme {name:?}: semi-implicit or explicit"
        ))),
    }
}

/// How many times a failing step is halved before the run gives up (#120):
/// up to 16 parts.
const HALVINGS: u32 = 4;

/// The flow (m³/s) a gate's device passes from its `from` side to its `to`
/// side with the water at `z_from` and `z_to` (m): DSM2's device laws
/// (`fdmr_math::saint_venant::Device`).
#[pyfunction]
fn gate_device_flow(device: DeviceSpec, z_from: f64, z_to: f64) -> f64 {
    structure(vec![device], -1).devices[0].flow(z_from, z_to)
}

/// Parcels on a mesh reach, moved by the compute engine's own tracer
/// (`fdmr_compute::mesh::MeshTracer`), forward or back in time, for the
/// runner's parcel runs (issue #110). Built like the browser's: node
/// coordinates (m, planar), still depths (m), counter-clockwise triangles and
/// open-sea and handoff edges as node lists (flat), each handoff edge's id.
#[pyclass(unsendable)]
struct MeshParcels {
    t: fdmr_compute::mesh::MeshTracer,
}

#[pymethods]
impl MeshParcels {
    #[new]
    #[allow(clippy::too_many_arguments)]
    fn new(
        x: Vec<f64>,
        y: Vec<f64>,
        depth: Vec<f64>,
        triangles: Vec<usize>,
        open: Vec<usize>,
        handoff: Vec<usize>,
        handoff_id: Vec<u32>,
        start_time: f64,
        seed: u64,
        diffusivity: f64,
    ) -> PyResult<Self> {
        let topo = mesh_topology(x, y, depth, &triangles, &open, &handoff, &handoff_id)?;
        Ok(Self {
            t: fdmr_compute::mesh::MeshTracer::new(topo, start_time, seed, diffusivity),
        })
    }

    /// Which triangles lie inside the mouth (area 0), one flag per triangle (#162, #197).
    fn set_inside(&mut self, flags: Vec<bool>) {
        self.t.set_inside(flags);
    }

    /// Tidal marsh and flats beside the mesh (#134): per unit, its mouth's
    /// node, its reach about the mouth (m), and its table of levels (m, on
    /// the mesh's datum) and the water it holds at each (m³).
    fn set_storage(&mut self, units: Vec<(usize, f64, Vec<f64>, Vec<f64>)>) -> PyResult<()> {
        let n = self.t.node_count();
        if units
            .iter()
            .any(|(node, _, l, v)| *node >= n || l.len() != v.len() || l.len() < 2)
        {
            return Err(PyValueError::new_err(
                "a storage unit needs a node of the mesh and a table of two rows or more",
            ));
        }
        self.t.set_storage(&units);
        Ok(())
    }

    /// The parcels' mass in each unit of storage, kg (#134).
    fn stored_mass(&self) -> Vec<f64> {
        self.t.stored_mass()
    }

    /// The water each unit of storage holds at `t`, m³ (#134).
    fn storage_water(&self, t: f64) -> Vec<f64> {
        self.t.storage_water(t)
    }

    /// The other areas each triangle lies in, a bit mask per triangle (#197).
    fn set_areas(&mut self, masks: Vec<u8>) {
        self.t.set_areas(&masks);
    }

    /// Each parcel's visits to area `k` (`fdmr_math::visits`), in the order of
    /// `states`: (tag, first in, first out, time inside s, returns, in it now);
    /// times NaN where not reached.
    fn visits(&self, k: usize) -> PyResult<Vec<VisitRow>> {
        check_area(k)?;
        Ok(self
            .t
            .parcel_visits()
            .iter()
            .map(|v| visit_row(v, k))
            .collect())
    }

    /// Each node's horizontal diffusivity, m²/s.
    fn set_node_diffusivity(&mut self, k: Vec<f64>) -> PyResult<()> {
        if k.len() != self.t.node_count() {
            return Err(PyValueError::new_err("one diffusivity per node"));
        }
        self.t.set_node_diffusivity(k);
        Ok(())
    }

    /// Load one day file (u, v, level at the nodes), from its path.
    fn load_day(&mut self, path: &str) -> PyResult<()> {
        let b = std::fs::read(path).map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.t
            .load_day(&b)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Load one views file (`<day>.views.fdf`), from its path.
    fn load_views(&mut self, path: &str) -> PyResult<()> {
        let b = std::fs::read(path).map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.t
            .load_views(&b)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// One parcel at (x, y), moving from `start` (s) in `view` (0 the depth
    /// mean, 1 the surface, 2 near the bed), labelled `tag` (kept in its
    /// visits). False if the point is off the mesh.
    #[pyo3(signature = (x, y, start, view, tag = 0))]
    fn add_parcel(&mut self, x: f64, y: f64, start: f64, view: u8, tag: u32) -> bool {
        add_one(&mut self.t, x, y, start, view, tag)
    }

    /// Load one wind file (`<day>.wind.fdf`), from its path (#114).
    fn load_wind(&mut self, path: &str) -> PyResult<()> {
        let b = std::fs::read(path).map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.t
            .load_wind(&b)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// The waves' surface Stokes drift at times `t`, the same at the nodes flagged (#114).
    fn set_stokes(&mut self, t: Vec<f64>, u: Vec<f64>, v: Vec<f64>, nodes: Vec<bool>) {
        self.t.set_stokes(t, u, v, nodes);
    }

    /// One floating parcel at (x, y) from `start`, in the surface view, with a
    /// windage drawn between `low` and `high`; `leeway`: no Stokes drift added (#114).
    #[allow(clippy::cast_possible_truncation)]
    fn add_floating(
        &mut self,
        x: f64,
        y: f64,
        start: f64,
        low: f64,
        high: f64,
        leeway: bool,
    ) -> bool {
        use fdmr_compute::mesh::{MeshRelease, View};
        let w = fdmr_compute::Weathering {
            floats: true,
            windage: [low as f32, high as f32],
            leeway,
            ..fdmr_compute::Weathering::default()
        };
        let r = MeshRelease {
            x,
            y,
            start,
            duration: 0.0,
            mass: 1.0,
            weathering: w,
            parcels: 1,
        };
        self.t.add_release_in(r, View::Surface)
    }

    fn set_time(&mut self, t: f64) {
        self.t.set_time(t);
    }

    fn time(&self) -> f64 {
        self.t.time()
    }

    /// Run forward to `t`.
    fn step_to(&mut self, t: f64) {
        self.t.step_to(t);
    }

    /// Run back in time to `t`.
    fn step_back_to(&mut self, t: f64) {
        self.t.step_back_to(t);
    }

    /// Each parcel: (x, y, fate, left): fate -1 in the water, 0 out to sea,
    /// 1 + id handed on; `left` when it left (NaN while in).
    fn states(&self) -> Vec<(f64, f64, i64, f64)> {
        self.t.parcel_states()
    }
}

/// (tag, first in, first out, time inside s, returns, in it now).
type VisitRow = (u32, f64, f64, f64, u16, bool);
/// (tag, x, y, fate, areas): `RegionParcels::states`.
type StateRow = (u32, f64, f64, i64, u8);
/// A `VisitRow` and whether the parcel is still in the water.
type RegionVisitRow = (u32, f64, f64, f64, u16, bool, bool);

fn visit_row(v: &fdmr_math::visits::Visits, k: usize) -> VisitRow {
    (
        v.tag,
        v.first_in[k],
        v.first_out[k],
        v.inside_s[k],
        v.returns[k],
        v.now & (1 << k) != 0,
    )
}

fn check_area(k: usize) -> PyResult<()> {
    if k < fdmr_math::visits::AREAS {
        Ok(())
    } else {
        Err(PyValueError::new_err("no such area"))
    }
}

/// A mesh's topology from flat lists (`MeshParcels`).
fn mesh_topology(
    x: Vec<f64>,
    y: Vec<f64>,
    depth: Vec<f64>,
    triangles: &[usize],
    open: &[usize],
    handoff: &[usize],
    handoff_id: &[u32],
) -> PyResult<fdmr_compute::mesh::MeshTopology> {
    if !triangles.len().is_multiple_of(3)
        || !open.len().is_multiple_of(2)
        || handoff.len() != 2 * handoff_id.len()
    {
        return Err(PyValueError::new_err(
            "triangles in threes, edges in twos, one id per handoff edge",
        ));
    }
    Ok(fdmr_compute::mesh::MeshTopology {
        x,
        y,
        depth,
        tri: triangles.as_chunks::<3>().0.to_vec(),
        open: open
            .as_chunks::<2>()
            .0
            .iter()
            .map(|e| (e[0], e[1]))
            .collect(),
        handoff: handoff
            .as_chunks::<2>()
            .0
            .iter()
            .zip(handoff_id)
            .map(|(e, &id)| (e[0], e[1], id))
            .collect(),
    })
}

/// One unit parcel of water at (x, y) from `start`, in `view`, labelled `tag`.
fn add_one(
    t: &mut fdmr_compute::mesh::MeshTracer,
    x: f64,
    y: f64,
    start: f64,
    view: u8,
    tag: u32,
) -> bool {
    use fdmr_compute::mesh::{MeshRelease, View};
    let mut weathering = fdmr_compute::Weathering::default();
    weathering.visits.tag = tag;
    let r = MeshRelease {
        x,
        y,
        start,
        duration: 0.0,
        mass: 1.0,
        weathering,
        parcels: 1,
    };
    let v = match view {
        1 => View::Surface,
        2 => View::Bed,
        _ => View::Mean,
    };
    t.add_release_in(r, v)
}

/// Conservative parcels through the browser's river engine, on its published
/// daily fields. The exported (time, mass) pairs are the complete downstream
/// boundary hydrograph, including the tail, rather than just a mean travel time.
#[pyclass(unsendable)]
struct RiverParcels {
    t: fdmr_compute::river::RiverTracer,
}

#[pymethods]
impl RiverParcels {
    #[new]
    fn new(
        starts: Vec<f64>,
        ends: Vec<f64>,
        widths: Vec<f64>,
        start_time: f64,
        seed: u64,
    ) -> PyResult<Self> {
        if starts.is_empty()
            || starts.len() != ends.len()
            || starts.len() != widths.len()
            || !start_time.is_finite()
            || starts[0] != 0.0
            || starts
                .iter()
                .zip(&ends)
                .any(|(&a, &b)| !a.is_finite() || !b.is_finite() || b <= a)
            || widths.iter().any(|w| !w.is_finite() || *w <= 0.0)
            || starts
                .iter()
                .skip(1)
                .zip(&ends)
                .any(|(&a, &b)| (a - b).abs() > 1e-6)
        {
            return Err(PyValueError::new_err(
                "finite contiguous river elements from zero, with positive widths, required",
            ));
        }
        let elements: Vec<_> = starts.into_iter().zip(ends).collect();
        let mut t = fdmr_compute::river::RiverTracer::new(&elements, start_time, seed);
        t.set_widths(&widths);
        Ok(Self { t })
    }

    fn load_day(&mut self, path: &str) -> PyResult<()> {
        let bytes = std::fs::read(path).map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.t
            .load_day(&bytes)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    #[pyo3(signature = (x, start, mass, parcels, duration = 0.0))]
    fn add_release(
        &mut self,
        x: f64,
        start: f64,
        mass: f64,
        parcels: u32,
        duration: f64,
    ) -> PyResult<()> {
        if !x.is_finite()
            || x < 0.0
            || x >= self.t.length()
            || !start.is_finite()
            || start < self.t.time()
            || !mass.is_finite()
            || mass <= 0.0
            || parcels == 0
            || !duration.is_finite()
            || duration < 0.0
        {
            return Err(PyValueError::new_err("finite positive mass and parcel count, a point inside the river and a non-past release required"));
        }
        self.t.add_release(fdmr_compute::river::Release {
            x,
            start,
            duration,
            mass,
            parcels,
            weathering: fdmr_compute::Weathering::default(),
        });
        Ok(())
    }

    /// A discrete upstream mass-time hydrograph, retained without replacing it
    /// by a mean travel time or uniform-duration release. Entries enter at the
    /// first engine step at or after their timestamp, as regional handoffs do.
    fn add_hydrograph(&mut self, x: f64, times: Vec<f64>, masses: Vec<f64>) -> PyResult<()> {
        if !x.is_finite()
            || x < 0.0
            || x >= self.t.length()
            || times.is_empty()
            || times.len() != masses.len()
            || times.iter().any(|t| !t.is_finite() || *t < self.t.time())
            || times.windows(2).any(|w| w[1] < w[0])
            || masses.iter().any(|m| !m.is_finite() || *m <= 0.0)
            || !masses.iter().sum::<f64>().is_finite()
        {
            return Err(PyValueError::new_err(
                "finite ordered non-past times and aligned positive masses inside the river required",
            ));
        }
        for (t, mass) in times.into_iter().zip(masses) {
            self.t
                .take_parcel(x, t, mass, fdmr_compute::Weathering::default());
        }
        Ok(())
    }

    fn step_to(&mut self, t: f64) -> PyResult<()> {
        if !t.is_finite() || t < self.t.time() {
            return Err(PyValueError::new_err(
                "a finite nondecreasing time required",
            ));
        }
        self.t.step_to(t);
        Ok(())
    }

    fn time(&self) -> f64 {
        self.t.time()
    }

    fn parcels(&self) -> (Vec<f64>, Vec<f64>) {
        self.t.parcel_snapshot()
    }

    fn take_outflow(&mut self) -> Vec<(f64, f64)> {
        self.t
            .take_outflow()
            .into_iter()
            .map(|(t, mass, _)| (t, mass))
            .collect()
    }

    fn mass_balance(&self) -> std::collections::HashMap<&'static str, f64> {
        let b = self.t.mass_balance();
        std::collections::HashMap::from([
            ("released", b.released),
            ("in_water", b.in_water),
            ("past_end", b.past_end),
            ("decayed", b.decayed),
            ("to_air", b.to_air),
            ("recovered", b.recovered),
        ])
    }
}

/// Parcels in a channel network (`fdmr_compute::network::NetworkTracer`), the
/// browser's network engine, forward or back in time, for runs on the runner
/// (a documented release traced back from the stations that saw it, #196).
/// Built as the browser builds it from a network reach's geometry: each
/// channel's upstream and downstream junction (indices) and length (m), the
/// junction count, the sea junctions, the pool count, and each link's pool
/// and junction. `dispersion` in m²/s. A conservative tracer: no weathering.
#[pyclass(unsendable)]
struct NetworkParcels {
    t: fdmr_compute::network::NetworkTracer,
    length: Vec<f64>,
    pools: usize,
}

#[pymethods]
impl NetworkParcels {
    #[new]
    #[allow(clippy::too_many_arguments)]
    fn new(
        up: Vec<usize>,
        down: Vec<usize>,
        length: Vec<f64>,
        nodes: usize,
        sea: Vec<usize>,
        pools: usize,
        link_pool: Vec<usize>,
        link_node: Vec<usize>,
        start_time: f64,
        seed: u64,
        dispersion: f64,
    ) -> PyResult<Self> {
        if up.len() != down.len() || up.len() != length.len() || link_pool.len() != link_node.len()
        {
            return Err(PyValueError::new_err(
                "one up, down and length per channel; one pool and junction per link",
            ));
        }
        if up
            .iter()
            .chain(&down)
            .chain(&sea)
            .chain(&link_node)
            .any(|&n| n >= nodes)
            || link_pool.iter().any(|&q| q >= pools)
        {
            return Err(PyValueError::new_err("a junction or pool out of range"));
        }
        let topo = fdmr_compute::network::Topology {
            up,
            down,
            length: length.clone(),
            nodes,
            sea,
            pools,
            link_pool,
            link_node,
        };
        Ok(Self {
            t: fdmr_compute::network::NetworkTracer::new(topo, start_time, seed, dispersion),
            length,
            pools,
        })
    }

    /// Load one day's channel file (`<day>.fdf`), from its path.
    fn load_channels(&mut self, path: &str) -> PyResult<()> {
        let b = std::fs::read(path).map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.t
            .load_channels(&b)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Load one day's junction and pool file (`<day>.nodes.fdf`), from its path.
    fn load_nodes(&mut self, path: &str) -> PyResult<()> {
        let b = std::fs::read(path).map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.t
            .load_nodes(&b)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Load one day's link file (`<day>.links.fdf`), from its path.
    fn load_links(&mut self, path: &str) -> PyResult<()> {
        let b = std::fs::read(path).map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.t
            .load_links(&b)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Release `mass` as `parcels` parcels in channel `channel` at `fraction`
    /// along it (0 its upstream junction), all at `start` (s), unless
    /// `duration` (s) spreads them; each labelled `tag` (kept in its visits).
    #[pyo3(signature = (channel, fraction, start, mass, parcels, duration = 0.0, tag = 0))]
    #[allow(clippy::too_many_arguments)]
    fn add_release(
        &mut self,
        channel: usize,
        fraction: f64,
        start: f64,
        mass: f64,
        parcels: usize,
        duration: f64,
        tag: u32,
    ) -> PyResult<()> {
        let Some(&length) = self.length.get(channel) else {
            return Err(PyValueError::new_err("no such channel"));
        };
        let mut weathering = fdmr_compute::Weathering::default();
        weathering.visits.tag = tag;
        self.t.add_release(fdmr_compute::network::NetRelease {
            at: fdmr_compute::network::Place::Channel(channel, fraction.clamp(0.0, 1.0) * length),
            start,
            duration,
            mass,
            weathering,
            parcels,
        });
        Ok(())
    }

    /// The areas the whole network lies in, a bit mask (#197).
    fn set_area(&mut self, mask: u8) {
        self.t.set_area(mask);
    }

    /// The areas each channel, then each pool, lies in besides, a bit mask each (#197).
    fn set_place_areas(&mut self, masks: Vec<u8>) -> PyResult<()> {
        if masks.len() > self.length.len() + self.pools {
            return Err(PyValueError::new_err(
                "at most one mask per channel and pool",
            ));
        }
        self.t.set_place_areas(&masks);
        Ok(())
    }

    /// Every parcel's visits to area `k` that came into it, each once, in
    /// the water or gone from the network (not those handed on):
    /// (tag, first in, first out, time inside s, returns, in it now, still in the water).
    fn visits(&self, k: usize) -> PyResult<Vec<RegionVisitRow>> {
        check_area(k)?;
        Ok(self
            .t
            .visits()
            .filter(|(v, _)| v.ever & (1 << k) != 0)
            .map(|(v, open)| {
                let r = visit_row(v, k);
                (r.0, r.1, r.2, r.3, r.4, r.5, open)
            })
            .collect())
    }

    fn set_time(&mut self, t: f64) {
        self.t.set_time(t);
    }

    fn time(&self) -> f64 {
        self.t.time()
    }

    /// Run forward to `t`.
    fn step_to(&mut self, t: f64) {
        self.t.step_to(t);
    }

    /// Run back in time to `t` (`fdmr_compute::backtrace`).
    fn step_back_to(&mut self, t: f64) {
        self.t.step_back_to(t);
    }

    /// The parcels in the water: each one's channel (pools follow the
    /// channels: channels + pool) and fraction along it.
    fn parcels(&self) -> (Vec<u32>, Vec<f32>) {
        self.t.parcels()
    }

    /// The parcels traced back to a source since the last call, each as
    /// (junction or pool, the number of junctions plus the pool's index; -1
    /// the sea), the time it got there (s), and its mass. Forward, the
    /// parcels that left by an export or the sea are not listed here.
    fn came_from(&mut self) -> Vec<(i64, f64, f64)> {
        use fdmr_compute::backtrace::Source;
        self.t
            .take_came_from()
            .into_iter()
            .map(|a| {
                let at = match a.source {
                    Source::Inflow(i) => i64::try_from(i).unwrap_or(i64::MAX),
                    Source::Sea => -1,
                };
                (at, a.t, a.mass)
            })
            .collect()
    }

    /// The mass of the parcels in the water.
    fn mass_in_water(&self) -> f64 {
        self.t.mass_in_water()
    }
}

/// Parcels on several mesh reaches joined edge to edge, run together as the
/// browser runs them (`fdmr_compute::Region`): water that crosses a join
/// carries on in the next mesh and can come back (issue #161). Each mesh is
/// added as `MeshParcels` is built, and named by the index `add_mesh` gives.
#[pyclass(unsendable)]
struct RegionParcels {
    meshes: Vec<fdmr_compute::region::Shared<fdmr_compute::mesh::MeshTracer>>,
    region: fdmr_compute::region::Region,
}

impl RegionParcels {
    fn mesh(&self, i: usize) -> PyResult<std::cell::RefMut<'_, fdmr_compute::mesh::MeshTracer>> {
        self.meshes
            .get(i)
            .map(|m| m.borrow_mut())
            .ok_or_else(|| PyValueError::new_err("no such mesh"))
    }
}

#[pymethods]
impl RegionParcels {
    #[new]
    fn new() -> Self {
        Self {
            meshes: Vec::new(),
            region: fdmr_compute::region::Region::new(),
        }
    }

    /// Add a mesh (as `MeshParcels`); returns its index.
    #[allow(clippy::too_many_arguments)]
    fn add_mesh(
        &mut self,
        x: Vec<f64>,
        y: Vec<f64>,
        depth: Vec<f64>,
        triangles: Vec<usize>,
        open: Vec<usize>,
        handoff: Vec<usize>,
        handoff_id: Vec<u32>,
        start_time: f64,
        seed: u64,
        diffusivity: f64,
    ) -> PyResult<usize> {
        let topo = mesh_topology(x, y, depth, &triangles, &open, &handoff, &handoff_id)?;
        let m = std::rc::Rc::new(std::cell::RefCell::new(
            fdmr_compute::mesh::MeshTracer::new(topo, start_time, seed, diffusivity),
        ));
        self.meshes.push(m.clone());
        Ok(self.region.add_mesh(m))
    }

    /// Mesh `i`'s handoff edge `edge` passes to mesh `to`, at the same point.
    fn set_mesh_edge(&mut self, i: usize, edge: u32, to: usize) -> PyResult<()> {
        if i >= self.meshes.len() || to >= self.meshes.len() {
            return Err(PyValueError::new_err("no such mesh"));
        }
        self.region.set_mesh_edge(i, edge, to);
        Ok(())
    }

    fn set_node_diffusivity(&mut self, i: usize, k: Vec<f64>) -> PyResult<()> {
        let mut m = self.mesh(i)?;
        if k.len() != m.node_count() {
            return Err(PyValueError::new_err("one diffusivity per node"));
        }
        m.set_node_diffusivity(k);
        Ok(())
    }

    /// Load one day file into mesh `i`, from its path.
    fn load_day(&mut self, i: usize, path: &str) -> PyResult<()> {
        let b = std::fs::read(path).map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.mesh(i)?
            .load_day(&b)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Load one day file into mesh `i`, from its bytes.
    fn load_day_bytes(&mut self, i: usize, b: Vec<u8>) -> PyResult<()> {
        self.mesh(i)?
            .load_day(&b)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    fn set_inside(&mut self, i: usize, flags: Vec<bool>) -> PyResult<()> {
        self.mesh(i)?.set_inside(flags);
        Ok(())
    }

    fn set_areas(&mut self, i: usize, masks: Vec<u8>) -> PyResult<()> {
        self.mesh(i)?.set_areas(&masks);
        Ok(())
    }

    /// One parcel on mesh `i` (as `MeshParcels.add_parcel`).
    #[pyo3(signature = (i, x, y, start, view, tag = 0))]
    fn add_parcel(
        &mut self,
        i: usize,
        x: f64,
        y: f64,
        start: f64,
        view: u8,
        tag: u32,
    ) -> PyResult<bool> {
        let mut m = self.mesh(i)?;
        Ok(add_one(&mut m, x, y, start, view, tag))
    }

    fn time(&self) -> f64 {
        self.region.time()
    }

    /// Run every mesh on to `t` together. Unsupported phase transfers are
    /// censored in the ledger and fail explicitly instead of relabelling mass.
    fn step_to(&mut self, t: f64) -> PyResult<()> {
        self.region.step_to(t);
        let unsupported = self.region.balance().unsupported_at_join;
        if unsupported > 0.0 {
            return Err(PyValueError::new_err(format!(
                "Incomplete transport: {unsupported} kg censored at a join without sediment-bound transport"
            )));
        }
        Ok(())
    }

    /// The parcels on mesh `i` now: (tag, x, y, fate, areas): fate -1 in the
    /// water, 0 out to sea (until its record is let go), 1 + id handed on;
    /// `areas` the bit mask of the areas it is in.
    fn states(&self, i: usize) -> PyResult<Vec<StateRow>> {
        let m = self.mesh(i)?;
        Ok(m.parcel_states()
            .into_iter()
            .zip(m.parcel_visits())
            .map(|((x, y, fate, _), v)| (v.tag, x, y, fate, v.now))
            .collect())
    }

    /// Every parcel's visits to area `k`, each once, in whichever mesh holds
    /// it or let it go out to sea (`fdmr_compute::Region::visits`):
    /// (tag, first in, first out, time inside s, returns, in it now, still in the water).
    fn visits(&self, k: usize) -> PyResult<Vec<RegionVisitRow>> {
        check_area(k)?;
        let mut out = Vec::new();
        for m in &self.meshes {
            for (v, open) in m.borrow().visits() {
                if v.ever & (1 << k) != 0 {
                    let r = visit_row(v, k);
                    out.push((r.0, r.1, r.2, r.3, r.4, r.5, open));
                }
            }
        }
        Ok(out)
    }

    /// Mass that crossed a join with nowhere to go on it, kg (each parcel 1).
    fn lost_at_join(&self) -> f64 {
        self.region.balance().lost_at_join
    }

    /// Censored mass whose phase the receiving reach cannot transport, kg.
    /// Not a prediction of physical removal; positive means an incomplete run.
    fn unsupported_at_join(&self) -> f64 {
        self.region.balance().unsupported_at_join
    }

    /// Whether all handoffs were represented, not a claim of forecast accuracy.
    fn transport_complete(&self) -> bool {
        self.region.balance().transport_complete()
    }

    /// Set every mesh's clock (no parcel moves): to start a backward run from
    /// a later time, before adding the parcels to trace (#196).
    fn set_time(&mut self, t: f64) {
        for m in &self.meshes {
            m.borrow_mut().set_time(t);
        }
    }

    /// Run every mesh back in time to `t` together, passing parcels back
    /// across the joins (#196, `fdmr_compute::Region::step_back_to`).
    fn step_back_to(&mut self, t: f64) -> PyResult<()> {
        self.region.step_back_to(t);
        let unsupported = self.region.balance().unsupported_at_join;
        if unsupported > 0.0 {
            return Err(PyValueError::new_err(format!(
                "Incomplete transport: {unsupported} kg censored at a join without sediment-bound transport"
            )));
        }
        Ok(())
    }

    /// The water traced back out by the open sea so far (#196): (mesh, tag,
    /// when it came in s, mass).
    fn came_from(&self) -> Vec<(usize, u32, f64, f64)> {
        use fdmr_compute::region::Reach;
        self.region
            .came_from()
            .iter()
            .filter_map(|(r, a)| match *r {
                Reach::Mesh(i) => Some((i, a.tag, a.t, a.mass)),
                Reach::Network(_) => None,
            })
            .collect()
    }

    /// The mass of the parcels in the meshes' water, whenever released (each parcel 1).
    fn mass_in_water(&self) -> f64 {
        self.region.mass_in_water_back()
    }
}

/// The same network as `saint_venant_run`, stepped one step at a time from
/// Python, so that something outside the solver (an operating rule) can
/// look at the water between steps and change what the next step is given.
#[pyclass(unsendable)]
struct SaintVenant {
    run: Run,
    /// A saved state, forcing and step count: a step to be taken again
    /// (a block coupled at a port and iterated, #179).
    saved: Option<(State, Option<Forcing>, usize, usize)>,
}

impl SaintVenant {
    /// Flooded area `k` (in the order they were given) and its element index.
    fn flooded(&self, k: usize) -> PyResult<(usize, &Flooded)> {
        self.run
            .net
            .flooded_areas()
            .get(k)
            .copied()
            .ok_or_else(|| PyValueError::new_err(format!("no flooded area {k}")))
    }
}

#[pymethods]
impl SaintVenant {
    #[new]
    #[pyo3(signature = (nodes, channels, pools, links, flooded, initial, dt, steps, theta, tolerance,
                        stage, inflow, params, gates = Vec::new(), pool_gates = Vec::new(),
                        midpoints = Vec::new(), flooded_scheme = "semi-implicit"))]
    #[allow(clippy::too_many_arguments)]
    fn new(
        nodes: usize,
        channels: Vec<ChannelSpec>,
        pools: Vec<PoolSpec>,
        links: Vec<(usize, usize)>,
        flooded: Vec<FloodedSpec>,
        initial: Initial,
        dt: f64,
        steps: usize,
        theta: f64,
        tolerance: f64,
        stage: NodeSeries,
        inflow: NodeSeries,
        params: Vec<(usize, usize, Vec<f64>)>,
        gates: Vec<GateSpec>,
        pool_gates: Vec<PoolGateSpec>,
        midpoints: Vec<Vec<SectionSpec>>,
        flooded_scheme: &str,
    ) -> PyResult<Self> {
        Ok(Self {
            run: Run::build(
                nodes,
                channels,
                pools,
                links,
                flooded,
                initial,
                dt,
                steps,
                theta,
                tolerance,
                stage,
                inflow,
                params,
                gates,
                pool_gates,
                midpoints,
                flooded_scheme,
            )?,
            saved: None,
        })
    }

    /// Keep the state now, to come back to with `restore`.
    fn save(&mut self) {
        self.saved = Some((
            self.run.state.clone(),
            self.run.before.clone(),
            self.run.next,
            self.run.in_parts,
        ));
    }

    /// Go back to the state `save` kept (it stays kept).
    fn restore(&mut self) -> PyResult<()> {
        let (s, b, n, p) = self
            .saved
            .clone()
            .ok_or_else(|| PyValueError::new_err("nothing saved"))?;
        self.run.state = s;
        self.run.before = b;
        self.run.next = n;
        self.run.in_parts = p;
        self.run.flow_parts.clear();
        Ok(())
    }

    /// Configure optional Newton step clamping `max_dz` (m; `<= 0` disables)
    /// and channel-sweep worker count `threads` (`1` for sequential).
    #[pyo3(signature = (max_dz = 0.0, threads = 1))]
    fn set_solver_options(&mut self, max_dz: f64, threads: usize) {
        self.run.max_dz = max_dz;
        self.run.threads = threads.max(1);
    }

    /// Take the next step. `params` (element, parameter, value) replace that
    /// step's values, `inflow` (node, m³/s) adds to its flows. Returns how
    /// many parts the step took (1 unless it failed whole and was halved).
    fn step(
        &mut self,
        params: Vec<(usize, usize, f64)>,
        inflow: Vec<(usize, f64)>,
    ) -> PyResult<usize> {
        self.run.step(&params, &inflow)
    }

    /// Accepted substeps of the last successful divided step, or an empty
    /// list after an ordinary step or restore. Each row contains seconds,
    /// end flows and element values in `end_flows()` and `elements()` order.
    fn flow_parts(&self) -> Vec<FlowPart> {
        self.run.flow_parts.clone()
    }

    /// Steps taken so far.
    fn taken(&self) -> usize {
        self.run.next
    }

    /// Each node's level, m.
    fn node_levels(&self) -> Vec<f64> {
        self.run.state.node_z.clone()
    }

    /// Each channel's end flows (upstream, downstream), m³/s, flattened.
    fn end_flows(&self) -> Vec<f64> {
        self.run.end_flows()
    }

    /// Each element's unknowns followed by the water it holds (m³), flattened.
    fn elements(&self) -> Vec<f64> {
        self.run.net.element_summary(&self.run.state)
    }

    /// Every channel's state now, as `saint_venant_run` gives it with
    /// `points` (`channel_state`): for a tidefile written from a stepped
    /// run (#120).
    fn points(&self) -> Vec<f64> {
        channel_state(&self.run.net, &self.run.state)
    }

    /// Flooded area `k`'s layout (#174): its cells with a bed (grid
    /// numbers), its faces between two of them (west or south cell, east or
    /// north cell, as indices into the cells), and its breaches' faces
    /// (breach, cell, sign into the area). `block_water` counts them in that
    /// order, the faces then the breaches' faces.
    #[allow(clippy::type_complexity)]
    fn block_layout(
        &self,
        k: usize,
    ) -> PyResult<(Vec<usize>, Vec<(usize, usize)>, Vec<(usize, usize, f64)>)> {
        let (_, f) = self.flooded(k)?;
        let l = f.layout();
        Ok((
            l.cells,
            l.faces.iter().map(|&(_, a, b)| (a, b)).collect(),
            l.breach_faces
                .iter()
                .map(|&(_, b, c, s)| (b, c, s))
                .collect(),
        ))
    }

    /// Flooded area `k`'s water now, cell by cell (m³), and the water each
    /// face has passed since the run's start (m³, east or north), in
    /// `block_layout`'s order (#174).
    fn block_water(&self, k: usize) -> PyResult<(Vec<f64>, Vec<f64>)> {
        let (e, f) = self.flooded(k)?;
        let l = f.layout();
        Ok(f.cell_water(&self.run.state.elements[e], &l))
    }

    /// Channel `c`'s points: levels (m), flows (m³/s) and areas (m²).
    fn channel(&self, c: usize) -> PyResult<(Vec<f64>, Vec<f64>, Vec<f64>)> {
        let ch = self
            .run
            .net
            .channels()
            .get(c)
            .ok_or_else(|| PyValueError::new_err(format!("no channel {c}")))?;
        let z = self.run.state.z[c].clone();
        let areas = ch
            .sections
            .iter()
            .zip(&z)
            .map(|(s, &zz)| s.props(zz).area)
            .collect();
        Ok((z, self.run.state.q[c].clone(), areas))
    }

    /// The area (m²) of channel `c`'s section at point `j` when the water
    /// stands at `level` (m).
    fn area(&self, c: usize, j: usize, level: f64) -> PyResult<f64> {
        self.run
            .net
            .channels()
            .get(c)
            .and_then(|ch| ch.sections.get(j))
            .map(|s| s.props(level).area)
            .ok_or_else(|| PyValueError::new_err(format!("no point {j} in channel {c}")))
    }
}

/// A boundary as Python gives it: (kind, value, interfaces, salinities), kind
/// "level" (value the level), "flow" (value the inflow, the first salinity its
/// salinity) or "closed".
#[cfg(feature = "layered")]
type BoundarySpec = (String, f64, Vec<f64>, Vec<f64>);

/// A layered block's cell: (levels, widths, perimeters, length).
#[cfg(feature = "layered")]
type LayeredCell = (Vec<f64>, Vec<f64>, Vec<f64>, f64);

/// What an advance gives back: substeps, unstable cell-steps, and per port
/// (water in, water out, salt in, salt out).
#[cfg(feature = "layered")]
type Advanced = (usize, usize, Vec<(f64, f64, f64, f64)>);

#[cfg(feature = "layered")]
type PortTransport = (f64, f64, f64, f64, f64, f64);

#[cfg(feature = "layered")]
type AdvancedTransport = (usize, usize, Vec<PortTransport>, Vec<Vec<PortTransport>>);

#[cfg(feature = "layered")]
fn transport_totals(t: &fdmr_math::layered::Totals) -> PortTransport {
    (
        t.volume_in,
        t.volume_out,
        t.salt_in,
        t.salt_out,
        t.tracer_in,
        t.tracer_out,
    )
}

#[cfg(feature = "layered")]
fn boundary(b: BoundarySpec) -> PyResult<fdmr_math::layered::Boundary> {
    use fdmr_math::layered::Boundary;
    let (kind, v, interfaces, salinity) = b;
    match kind.as_str() {
        "level" => Ok(Boundary::Level {
            level: v,
            interfaces,
            salinity,
        }),
        "flow" if interfaces.is_empty() && salinity.len() == 1 => Ok(Boundary::Flow {
            q: v,
            salinity: salinity[0],
        }),
        "closed" if v.is_finite() && interfaces.is_empty() && salinity.is_empty() => Ok(Boundary::Closed),
        "flow" | "closed" => Err(PyValueError::new_err("flow needs one salinity and no interfaces; closed needs empty profiles and a finite value")),
        _ => Err(PyValueError::new_err(format!("no boundary kind {kind}"))),
    }
}

/// The layered salt-wedge block (`fdmr_math::layered`, #179). Cells are
/// (levels, widths, perimeters, length); faces are (from, to, dx, azimuth,
/// prev, next), a side a cell's number or, negative, a port's (-1 the first),
/// prev and next -1 for none.
#[cfg(feature = "layered")]
type SavedLayeredState = (
    fdmr_math::layered::Block,
    fdmr_math::layered::TransportAudit,
    Vec<Vec<(f64, f64, f64, f64)>>,
);

#[cfg(feature = "layered")]
#[pyclass(unsendable, name = "Layered")]
struct PyLayered {
    block: fdmr_math::layered::Block,
    transport_audit: fdmr_math::layered::TransportAudit,
    last_port_layers: Vec<Vec<(f64, f64, f64, f64)>>,
    saved: Option<SavedLayeredState>,
}

#[cfg(feature = "layered")]
#[pymethods]
impl PyLayered {
    #[new]
    #[pyo3(signature = (cells, faces, ports, layers = 2, manning = 0.025, interfacial = 1e-3,
                        entrainment = 0.0, exchange = 0.0, instability_exchange = 0.0,
                        dispersion = 0.0, temperature = 10.0, courant = 0.7))]
    #[allow(clippy::too_many_arguments)]
    fn new(
        cells: Vec<LayeredCell>,
        faces: Vec<(i64, i64, f64, f64, i64, i64)>,
        ports: usize,
        layers: usize,
        manning: f64,
        interfacial: f64,
        entrainment: f64,
        exchange: f64,
        instability_exchange: f64,
        dispersion: f64,
        temperature: f64,
        courant: f64,
    ) -> PyResult<Self> {
        use fdmr_math::layered::{Block, Cell, End, Face, Params, TransportAudit};
        let end = |v: i64| -> End {
            if v < 0 {
                End::Port(usize::try_from(-v - 1).unwrap_or(usize::MAX))
            } else {
                End::Cell(usize::try_from(v).unwrap_or(usize::MAX))
            }
        };
        let opt = |v: i64| usize::try_from(v).ok();
        let cells = cells
            .into_iter()
            .map(|(z, w, p, length)| {
                Section::new(z, w, p)
                    .map(|section| Cell { section, length })
                    .map_err(|e| PyValueError::new_err(e.to_string()))
            })
            .collect::<PyResult<Vec<_>>>()?;
        let faces = faces
            .into_iter()
            .map(|(a, b, dx, azimuth, prev, next)| Face {
                from: end(a),
                to: end(b),
                dx,
                azimuth,
                prev: opt(prev),
                next: opt(next),
            })
            .collect();
        let params = Params {
            layers,
            manning,
            interfacial,
            entrainment,
            exchange,
            instability_exchange,
            dispersion,
            temperature,
            courant,
        };
        let block = Block::new(params, cells, faces, ports)
            .map_err(|e| PyValueError::new_err(e.to_string()))?;
        Ok(Self {
            block,
            transport_audit: TransportAudit::default(),
            last_port_layers: Vec::new(),
            saved: None,
        })
    }

    /// Every cell still at `level`, its interfaces (top first) and salinities.
    fn set_still(&mut self, level: f64, interfaces: Vec<f64>, salinity: Vec<f64>) -> PyResult<()> {
        let n = self.block.params.layers;
        if interfaces.len() + 1 != n || salinity.len() != n {
            return Err(PyValueError::new_err(
                "one interface between layers, one salinity each",
            ));
        }
        self.block
            .set_still(level, &interfaces, &salinity)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Research initialization of one rectangular layer; invalidates old midpoint configuration.
    #[cfg(feature = "hydraulic-midpoint")]
    fn set_midpoint_cell(&mut self, cell: usize, area_m2: f64, salinity: f64) -> PyResult<()> {
        if self.block.params.layers != 1 {
            return Err(PyValueError::new_err(
                "midpoint initialization requires one layer",
            ));
        }
        self.block
            .set_cell(cell, &[area_m2], &[salinity])
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Research initial momentum in original face orientation; clears last-flow rates.
    #[cfg(feature = "hydraulic-midpoint")]
    fn set_midpoint_velocities(&mut self, face_velocity_ms: Vec<f64>) -> PyResult<()> {
        self.block
            .set_midpoint_velocities(&face_velocity_ms)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Freeze geometry, salt, horizon and norm. No operational solver selection.
    #[cfg(feature = "hydraulic-midpoint")]
    #[pyo3(signature = (reference_level_m, horizon_s, boundaries, *, relative_tolerance=0.02,
        absolute_tolerance=1e-12, initial_step_s=0.5, minimum_step_s=1e-10, max_trials=100_000,
        norm_reference_level_m=None, solver_tolerance=1e-13, solver_iterations=512))]
    #[allow(clippy::too_many_arguments)]
    fn configure_midpoint(
        &mut self,
        reference_level_m: f64,
        horizon_s: f64,
        boundaries: Vec<BoundarySpec>,
        relative_tolerance: f64,
        absolute_tolerance: f64,
        initial_step_s: f64,
        minimum_step_s: f64,
        max_trials: usize,
        norm_reference_level_m: Option<f64>,
        solver_tolerance: f64,
        solver_iterations: usize,
    ) -> PyResult<()> {
        use fdmr_math::layered::{barotropic_midpoint::SolverOptions, MidpointConfig};
        let boundaries = boundaries
            .into_iter()
            .map(boundary)
            .collect::<PyResult<Vec<_>>>()?;
        self.block
            .configure_midpoint(
                MidpointConfig {
                    reference_level_m,
                    horizon_s,
                    relative_tolerance,
                    absolute_tolerance,
                    initial_step_s,
                    minimum_step_s,
                    max_trials,
                    norm_reference_level_m,
                    solver: SolverOptions {
                        backward_tolerance: solver_tolerance,
                        max_iterations: solver_iterations,
                    },
                },
                &boundaries,
            )
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Fixed coefficients, index maps and horizon budget; None until configured.
    #[cfg(feature = "hydraulic-midpoint")]
    fn midpoint_config(&self, py: Python<'_>) -> PyResult<Option<Py<pyo3::types::PyDict>>> {
        self.block
            .midpoint_config()
            .map(|v| midpoint_bindings::config_dict(py, v))
            .transpose()
    }

    /// Last successful research call; failed calls preserve this audit and saved state.
    #[cfg(feature = "hydraulic-midpoint")]
    fn midpoint_audit(&self, py: Python<'_>) -> PyResult<Option<Py<pyo3::types::PyDict>>> {
        self.block
            .midpoint_audit()
            .map(|a| midpoint_bindings::audit_dict(py, a))
            .transpose()
    }

    /// Fully transactional pressure-only research advance; wind must be zero.
    #[cfg(feature = "hydraulic-midpoint")]
    #[allow(clippy::too_many_arguments)]
    fn advance_midpoint_transport(
        &mut self,
        dt: f64,
        start: Vec<BoundarySpec>,
        end: Vec<BoundarySpec>,
        wind0: (f64, f64),
        wind1: (f64, f64),
        tracer_start: Vec<Vec<f64>>,
        tracer_end: Vec<Vec<f64>>,
    ) -> PyResult<AdvancedTransport> {
        let a = start
            .into_iter()
            .map(boundary)
            .collect::<PyResult<Vec<_>>>()?;
        let b = end
            .into_iter()
            .map(boundary)
            .collect::<PyResult<Vec<_>>>()?;
        let rep = self
            .block
            .advance_midpoint_transport(dt, &a, &b, wind0, wind1, &tracer_start, &tracer_end)
            .map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.transport_audit = rep.transport.clone();
        Ok((
            rep.substeps,
            rep.unstable,
            rep.ports.iter().map(transport_totals).collect(),
            rep.port_layers
                .iter()
                .map(|row| row.iter().map(transport_totals).collect())
                .collect(),
        ))
    }

    /// Advance by `dt` s, the ports' boundaries going from `start` to `end`
    /// and the wind (east, north, m/s) from `wind0` to `wind1`. Returns the
    /// substeps, the unstable cell-steps, and per port (water in, water
    /// out, salt in, salt out).
    fn advance(
        &mut self,
        dt: f64,
        start: Vec<BoundarySpec>,
        end: Vec<BoundarySpec>,
        wind0: (f64, f64),
        wind1: (f64, f64),
    ) -> PyResult<Advanced> {
        let a = start
            .into_iter()
            .map(boundary)
            .collect::<PyResult<Vec<_>>>()?;
        let b = end
            .into_iter()
            .map(boundary)
            .collect::<PyResult<Vec<_>>>()?;
        if a.len() != b.len() {
            return Err(PyValueError::new_err("one boundary per port at each end"));
        }
        let rep = self
            .block
            .try_advance(dt, &a, &b, wind0, wind1)
            .map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.transport_audit = rep.transport.clone();
        self.last_port_layers = rep
            .port_layers
            .iter()
            .map(|row| {
                row.iter()
                    .map(|p| (p.volume_in, p.volume_out, p.salt_in, p.salt_out))
                    .collect()
            })
            .collect();
        let ports = rep
            .ports
            .iter()
            .map(|p| (p.volume_in, p.volume_out, p.salt_in, p.salt_out))
            .collect();
        Ok((rep.substeps, rep.unstable, ports))
    }

    /// The shared conservative water/salt step with passive dye. Boundary
    /// tracer is port x layer, finite and nonnegative. Returns substeps,
    /// unstable steps, port totals, and port x layer totals; each total is
    /// (water in, water out, salt in, salt out, dye in, dye out).
    #[allow(clippy::too_many_arguments)]
    fn advance_transport(
        &mut self,
        dt: f64,
        start: Vec<BoundarySpec>,
        end: Vec<BoundarySpec>,
        wind0: (f64, f64),
        wind1: (f64, f64),
        tracer_start: Vec<Vec<f64>>,
        tracer_end: Vec<Vec<f64>>,
    ) -> PyResult<AdvancedTransport> {
        let a = start
            .into_iter()
            .map(boundary)
            .collect::<PyResult<Vec<_>>>()?;
        let b = end
            .into_iter()
            .map(boundary)
            .collect::<PyResult<Vec<_>>>()?;
        let rep = self
            .block
            .advance_transport(dt, &a, &b, wind0, wind1, &tracer_start, &tracer_end)
            .map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.transport_audit = rep.transport.clone();
        Ok((
            rep.substeps,
            rep.unstable,
            rep.ports.iter().map(transport_totals).collect(),
            rep.port_layers
                .iter()
                .map(|row| row.iter().map(transport_totals).collect())
                .collect(),
        ))
    }

    /// Set one cell's layer areas and salinities (clears tracer).
    fn set_cell(&mut self, c: usize, area: Vec<f64>, salinity: Vec<f64>) -> PyResult<()> {
        self.block
            .set_cell(c, &area, &salinity)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Set cell x layer passive concentration; dry layers hold no mass.
    fn set_tracer(&mut self, values: Vec<Vec<f64>>) -> PyResult<()> {
        self.block
            .set_tracer(&values)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    fn tracer(&self) -> Vec<Vec<f64>> {
        self.block.tracer()
    }

    /// Raw passive inventories, including nearly dry layers.
    fn tracer_mass(&self) -> Vec<Vec<f64>> {
        self.block.tracer_mass().to_vec()
    }

    /// Raw salt-content inventories, including nearly dry layers.
    fn salt_mass(&self) -> Vec<Vec<f64>> {
        self.block.salt_mass().to_vec()
    }

    /// Explicit opt-in scalar reconstruction. Momentum and accepted-water laws
    /// are unchanged; altered salt may change subsequent density forcing.
    /// Unsupported donors use the donor-cell path.
    fn set_transport_scheme(&mut self, scheme: &str) -> PyResult<()> {
        use fdmr_math::layered::TransportScheme;
        let scheme = match scheme {
            "DonorCell" => TransportScheme::DonorCell,
            "LimitedLinearMinmod" => TransportScheme::LimitedLinearMinmod,
            "PortSplitMinmod" => TransportScheme::PortSplitMinmod,
            _ => {
                return Err(PyValueError::new_err(
                    "expected DonorCell, LimitedLinearMinmod, or PortSplitMinmod",
                ))
            }
        };
        self.block.set_transport_scheme(scheme);
        Ok(())
    }

    fn transport_scheme(&self) -> &'static str {
        use fdmr_math::layered::TransportScheme;
        match self.block.transport_scheme() {
            TransportScheme::DonorCell => "DonorCell",
            TransportScheme::LimitedLinearMinmod => "LimitedLinearMinmod",
            TransportScheme::PortSplitMinmod => "PortSplitMinmod",
        }
    }

    /// Decision counts from the last successful advance, before any subsequent
    /// selector change. Zero before the first advance. Failed calls retain the
    /// previous audit; this does not add transactional native error semantics.
    fn transport_audit(
        &self,
    ) -> std::collections::BTreeMap<String, std::collections::BTreeMap<String, usize>> {
        let counts = |a: &fdmr_math::layered::ScalarTransportAudit| {
            [
                ("reconstructed", a.reconstructed),
                ("zero_slope", a.zero_slope),
                ("no_outflow", a.no_outflow),
                ("dispersion_fallback", a.dispersion_fallback),
                ("port_fallback", a.port_fallback),
                ("topology_fallback", a.topology_fallback),
                ("junction_buffer_fallback", a.junction_buffer_fallback),
                ("dry_fallback", a.dry_fallback),
                ("donor_budget_fallback", a.donor_budget_fallback),
                ("invalid_partition_fallback", a.invalid_partition_fallback),
            ]
            .into_iter()
            .map(|(name, value)| (name.to_owned(), value))
            .collect()
        };
        [
            ("salt".to_owned(), counts(&self.transport_audit.salt)),
            ("dye".to_owned(), counts(&self.transport_audit.tracer)),
        ]
        .into_iter()
        .collect()
    }

    /// Independent in-memory continuation with no saved rollback state.
    fn fork(&self) -> Self {
        Self {
            block: self.block.clone(),
            transport_audit: self.transport_audit.clone(),
            last_port_layers: self.last_port_layers.clone(),
            saved: None,
        }
    }

    /// Per-port, per-layer `(volume_in, volume_out, salt_in, salt_out)` from the last `advance`.
    fn last_port_layers(&self) -> Vec<Vec<(f64, f64, f64, f64)>> {
        self.last_port_layers.clone()
    }

    /// Inspect current explicit CFL-limiting face: `(face_idx, dt_cfl_s, face_dx_m, depth_m, umax_m_s, is_port_face)`.
    fn cfl_limiting_face(&mut self) -> (usize, f64, f64, f64, f64, bool) {
        self.block.cfl_limiting_face()
    }

    /// Each cell's level and interfaces (top first), then its bed.
    fn levels(&self) -> Vec<Vec<f64>> {
        self.block.levels()
    }

    /// Each cell's layers' areas, m2.
    fn areas(&self) -> Vec<Vec<f64>> {
        self.block.areas().to_vec()
    }

    /// Each cell's layers' salinities.
    fn salinities(&self) -> Vec<Vec<f64>> {
        self.block.salinities()
    }

    /// Each face's layers' flows over the last substep, m3/s.
    fn flows(&self) -> Vec<Vec<f64>> {
        self.block.flows().to_vec()
    }

    /// Each face's per-layer velocity, m/s.
    fn velocities(&self) -> Vec<Vec<f64>> {
        self.block.velocities().to_vec()
    }

    #[cfg(feature = "hydraulic-diagnostics")]
    fn set_hydraulic_diagnostic(&mut self, enabled: bool, equal_partition: bool) {
        self.block
            .set_hydraulic_diagnostic(enabled, equal_partition);
    }

    #[cfg(feature = "hydraulic-diagnostics")]
    fn hydraulic_trace(&self) -> Vec<Vec<f64>> {
        self.block.hydraulic_trace().to_vec()
    }

    /// The water (m3) and salt the block holds.
    fn totals(&self) -> (f64, f64) {
        (self.block.volume(), self.block.salt())
    }

    /// Keep the state now, to come back to with `restore`.
    fn save(&mut self) {
        self.saved = Some((
            self.block.clone(),
            self.transport_audit.clone(),
            self.last_port_layers.clone(),
        ));
    }

    /// Prescribed-carrier step bypassing momentum for exact transport verification (`#282`).
    fn step_prescribed_carrier(
        &mut self,
        h: f64,
        q: Vec<Vec<f64>>,
        bounds: Vec<BoundarySpec>,
        boundary_tracer: Vec<Vec<f64>>,
    ) -> PyResult<AdvancedTransport> {
        let b = bounds
            .into_iter()
            .map(boundary)
            .collect::<PyResult<Vec<_>>>()?;
        let rep = self
            .block
            .step_prescribed_carrier(h, q, &b, &boundary_tracer)
            .map_err(|e| PyValueError::new_err(e.to_string()))?;
        self.transport_audit = rep.transport.clone();
        Ok((
            rep.substeps,
            rep.unstable,
            rep.ports.iter().map(transport_totals).collect(),
            rep.port_layers
                .iter()
                .map(|row| row.iter().map(transport_totals).collect())
                .collect(),
        ))
    }

    /// Parallel-lane Richardson-damped transverse exchange (`#279`).
    #[allow(clippy::too_many_arguments)]
    #[pyo3(signature = (other, dt, width_total, alpha = 0.45, beta = 3.33, n_exp = 1.5, ssc_self = 0.0, ssc_other = 0.0, lock_exchange_c = 0.0))]
    fn transverse_exchange(
        &mut self,
        mut other: PyRefMut<'_, Self>,
        dt: f64,
        width_total: f64,
        alpha: f64,
        beta: f64,
        n_exp: f64,
        ssc_self: f64,
        ssc_other: f64,
        lock_exchange_c: f64,
    ) -> PyResult<std::collections::BTreeMap<String, f64>> {
        let rep = self
            .block
            .transverse_exchange(
                &mut other.block,
                dt,
                width_total,
                alpha,
                beta,
                n_exp,
                ssc_self,
                ssc_other,
                lock_exchange_c,
            )
            .map_err(|e| PyValueError::new_err(e.to_string()))?;
        Ok([
            ("water_exchanged_m3".to_owned(), rep.water_exchanged_m3),
            (
                "salt_transferred_a_to_b".to_owned(),
                rep.salt_transferred_a_to_b,
            ),
            (
                "dye_transferred_a_to_b".to_owned(),
                rep.dye_transferred_a_to_b,
            ),
            ("mean_ri".to_owned(), rep.mean_ri),
            ("max_ri".to_owned(), rep.max_ri),
            ("mean_et_m2s".to_owned(), rep.mean_et_m2s),
            ("mean_e_eff_m2s".to_owned(), rep.mean_e_eff_m2s),
            ("total_q_mix_m3s".to_owned(), rep.total_q_mix_m3s),
        ]
        .into_iter()
        .collect())
    }

    fn set_geometry_form_drag(&mut self, enabled: bool) {
        self.block.set_geometry_form_drag(enabled);
    }

    fn set_form_drag_max_width(&mut self, max_width_m: f64) {
        self.block.set_form_drag_max_width(max_width_m);
    }

    fn set_top_wind_entrainment(&mut self, m_wind: f64) {
        self.block.set_top_wind_entrainment(m_wind);
    }

    fn top_wind_entrainment(&self) -> f64 {
        self.block.top_wind_entrainment()
    }

    fn set_slot_shear_entrainment(&mut self, coeff: f64, min_depth_m: f64) {
        self.block.set_slot_shear_entrainment(coeff, min_depth_m);
    }

    fn slot_shear_entrainment(&self) -> (f64, f64) {
        self.block.slot_shear_entrainment()
    }

    fn set_harbour_pockets(&mut self, pockets: Vec<(usize, f64, f64)>) -> PyResult<()> {
        self.block
            .set_harbour_pockets(pockets)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    fn set_form_drag(&mut self, enabled: bool) {
        self.block.set_form_drag(enabled);
    }

    fn form_drag(&self) -> bool {
        self.block.form_drag()
    }

    fn set_min_substep(&mut self, min_s: f64) {
        self.block.set_min_substep(min_s);
    }

    fn min_substep(&self) -> f64 {
        self.block.min_substep()
    }

    fn set_ri_damping(&mut self, alpha_exch: f64, beta_ent: f64) {
        self.block.set_ri_damping(alpha_exch, beta_ent);
    }

    fn set_ri_braked_exchange(&mut self, enabled: bool) {
        self.block.set_ri_braked_exchange(enabled);
    }

    fn ri_braked_exchange(&self) -> bool {
        self.block.ri_braked_exchange()
    }

    /// Adjust the longitudinal dispersion length between forcing intervals.
    fn set_dispersion_length(&mut self, metres: f64) -> PyResult<()> {
        if !metres.is_finite() || metres < 0.0 {
            return Err(PyValueError::new_err(
                "expected a finite nonnegative length",
            ));
        }
        self.block.params.dispersion = metres;
        Ok(())
    }

    fn set_face_crests(&mut self, elevations: Vec<Option<f64>>) -> PyResult<()> {
        self.block
            .set_face_crests(&elevations)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    fn set_face_opening(&mut self, face: usize, z: Vec<f64>, widths: Vec<f64>) -> PyResult<()> {
        self.block
            .set_face_opening(face, z, widths)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    fn set_reversal_drag(&mut self, coefficients: Vec<f64>) -> PyResult<()> {
        self.block
            .set_reversal_drag(&coefficients)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    fn set_face_surface_keel(&mut self, face: usize, draft_m: f64, porosity: f64) -> PyResult<()> {
        self.block
            .set_face_surface_keel(face, draft_m, porosity)
            .map_err(|e| PyValueError::new_err(e.to_string()))
    }

    /// Go back to the state `save` kept (it stays kept).
    fn restore(&mut self) -> PyResult<()> {
        let (block, audit, port_layers) = self
            .saved
            .clone()
            .ok_or_else(|| PyValueError::new_err("nothing saved"))?;
        self.block = block;
        self.transport_audit = audit;
        self.last_port_layers = port_layers;
        Ok(())
    }
}

/// Stateless density-braked parallel-lane confluence metrics (`#279`).
#[pyfunction]
#[allow(clippy::too_many_arguments)]
#[pyo3(signature = (sal_a, temp_a, ssc_a, sal_b, temp_b, ssc_b, depth_m, width_total_m, dx_m, velocity_ms, shear_velocity_ms, alpha = 0.45, beta = 3.33, n_exp = 1.5))]
fn confluence_transverse_metrics(
    sal_a: f64,
    temp_a: f64,
    ssc_a: f64,
    sal_b: f64,
    temp_b: f64,
    ssc_b: f64,
    depth_m: f64,
    width_total_m: f64,
    dx_m: f64,
    velocity_ms: f64,
    shear_velocity_ms: f64,
    alpha: f64,
    beta: f64,
    n_exp: f64,
) -> std::collections::BTreeMap<String, f64> {
    let rho_a = fdmr_math::confluence::bulk_density(sal_a, temp_a, ssc_a);
    let rho_b = fdmr_math::confluence::bulk_density(sal_b, temp_b, ssc_b);
    let g_prime = fdmr_math::confluence::reduced_gravity(rho_a, rho_b);
    let ri = fdmr_math::confluence::bulk_richardson(g_prime, depth_m, shear_velocity_ms);
    let e_t = (alpha * depth_m * shear_velocity_ms).max(0.0);
    let e_eff = fdmr_math::confluence::damped_transverse_diffusivity(e_t, ri, beta, n_exp);
    let q_mix = fdmr_math::confluence::lateral_exchange_flow(e_eff, depth_m, dx_m, width_total_m);
    let l_m_base = fdmr_math::confluence::confluence_mixing_length(velocity_ms, width_total_m, e_t);
    let l_m_damped =
        fdmr_math::confluence::confluence_mixing_length(velocity_ms, width_total_m, e_eff);
    [
        ("rho_a_kg_m3".to_owned(), rho_a),
        ("rho_b_kg_m3".to_owned(), rho_b),
        ("g_prime_ms2".to_owned(), g_prime),
        ("ri".to_owned(), ri),
        ("e_t_m2s".to_owned(), e_t),
        ("e_eff_m2s".to_owned(), e_eff),
        ("q_mix_m3s".to_owned(), q_mix),
        ("mixing_length_unbraked_m".to_owned(), l_m_base),
        ("mixing_length_damped_m".to_owned(), l_m_damped),
    ]
    .into_iter()
    .collect()
}

/// History-bounded Type-II Anderson accelerator (`fdmr_math::anderson::AndersonAccelerator`).
#[pyclass(name = "AndersonAccelerator")]
struct PyAndersonAccelerator {
    inner: anderson::AndersonAccelerator,
}

#[pymethods]
impl PyAndersonAccelerator {
    #[new]
    #[pyo3(signature = (m = 3, beta = 0.90, reg = 1e-13))]
    fn new(m: usize, beta: f64, reg: f64) -> Self {
        Self {
            inner: anderson::AndersonAccelerator::new(m, beta, reg),
        }
    }

    /// Clear stored iterates at the start of a new time step.
    fn reset(&mut self) {
        self.inner.reset();
    }

    /// Propose the next iterate `x_{k+1}` given current guess `x` and evaluation `g = G(x)`.
    fn propose(&mut self, x: Vec<f64>, g: Vec<f64>) -> PyResult<Vec<f64>> {
        if x.len() != g.len() {
            return Err(PyValueError::new_err("x and g must have equal length"));
        }
        Ok(self.inner.propose(&x, &g))
    }

    /// Propose next iterate in normalised coordinates (`x / scale`) with positivity bounds
    /// and automatic Picard fallback `(next_x, used_fallback)`.
    fn propose_bounded(
        &mut self,
        x: Vec<f64>,
        g: Vec<f64>,
        scale: Vec<f64>,
        relax: f64,
        lower: Vec<f64>,
        strict: Vec<bool>,
    ) -> PyResult<(Vec<f64>, bool)> {
        let n = x.len();
        if g.len() != n || scale.len() != n || lower.len() != n || strict.len() != n {
            return Err(PyValueError::new_err(
                "x, g, scale, lower and strict must all have equal length",
            ));
        }
        Ok(self
            .inner
            .propose_bounded(&x, &g, &scale, relax, &lower, &strict))
    }
}

/// Water density `rho(S, T)` at 1 atm (kg/m³, UNESCO EOS-80; `#278`).
#[pyfunction]
fn water_density_kg_m3(salinity_psu: f64, temp_c: f64) -> f64 {
    salinity::water_density_kg_m3(salinity_psu, temp_c)
}

/// Estuarine buoyancy & shelf-expulsion regime `(regime_str, mouth_froude, drho_inner_minus_ocean)` (`#278`).
#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn classify_estuarine_regime(
    q_river_m3_s: f64,
    mouth_area_m2: f64,
    mouth_depth_m: f64,
    s_inner_psu: f64,
    t_inner_c: f64,
    s_ocean_psu: f64,
    t_ocean_c: f64,
) -> (String, f64, f64) {
    let (r, fr, drho) = salinity::classify_estuarine_regime(
        q_river_m3_s,
        mouth_area_m2,
        mouth_depth_m,
        s_inner_psu,
        t_inner_c,
        s_ocean_psu,
        t_ocean_c,
    );
    (r.as_str().to_owned(), fr, drho)
}

/// Hypoxia-triggered pollutant transformation share `Part::Transformed` over a step series
/// `(water_temp_c, do_mg_l, dt_s)` (`#278`, `ref:ullrich2001`, `ref:guimaraes2000`).
#[pyfunction]
#[pyo3(signature = (steps_temp_do_dt, do_threshold_mg_l = 2.0, k20_anoxic_per_day = 0.015, k20_oxic_per_day = 0.0001, theta = 1.07))]
fn fate_step_anoxic_transformation(
    steps_temp_do_dt: Vec<(f64, f64, f64)>,
    do_threshold_mg_l: f64,
    k20_anoxic_per_day: f64,
    k20_oxic_per_day: f64,
    theta: f64,
) -> (f64, f64) {
    use fdmr_math::fate::{Laws, Part, TransformationLaw, Water, Weathering};
    let mut w = Weathering {
        laws: Laws {
            transformation: Some(TransformationLaw {
                do_threshold_mg_l,
                k20_anoxic_per_s: k20_anoxic_per_day / 86_400.0,
                k20_oxic_per_s: k20_oxic_per_day / 86_400.0,
                theta,
            }),
            ..Laws::default()
        },
        ..Weathering::default()
    }
    .released_at(0.0);
    let mut mass = 1.0;
    let mut t = 0.0;
    for (temp_c, do_mg_l, dt_s) in steps_temp_do_dt {
        let water = Water {
            temperature: temp_c,
            dissolved_oxygen: do_mg_l,
            ..Water::UNKNOWN
        };
        mass = w.advance(mass, t, dt_s, &water).kept;
        t += dt_s;
    }
    (mass, w.share(Part::Transformed, t))
}

#[pyfunction]
fn froude_ice_bridging_factor(velocity_m_s: f64, depth_m: f64, fr_crit: f64) -> f64 {
    fdmr_math::ice::froude_ice_bridging_factor(velocity_m_s, depth_m, fr_crit)
}

/// Zero-parameter tidal-prism shoal conductance `G = A_bay * h_sill / L_conn` (m²; `#289`).
#[pyfunction]
fn shoal_prism_conductance(area_m2: f64, sill_depth_m: f64, connector_length_m: f64) -> f64 {
    fdmr_math::tidal_storage::shoal_prism_conductance(area_m2, sill_depth_m, connector_length_m)
}

/// Exact mass-conserving step for an off-channel shoal tidal-trapping capacitor (`#289`).
#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn step_shoal_capacitor(
    channel_vol_m3: f64,
    channel_sal: f64,
    shoal_area_m2: f64,
    shoal_bed_m: f64,
    z_prev_m: f64,
    z_now_m: f64,
    shoal_sal: f64,
    tau_s: f64,
    share: f64,
    dt_s: f64,
) -> (f64, f64) {
    fdmr_math::tidal_storage::step_shoal_capacitor(
        channel_vol_m3,
        channel_sal,
        shoal_area_m2,
        shoal_bed_m,
        z_prev_m,
        z_now_m,
        shoal_sal,
        tau_s,
        share,
        dt_s,
    )
}

#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn step_shoal_fill_drain(
    channel_vol_m3: f64,
    channel_sal: f64,
    shoal_vol_m3: f64,
    shoal_sal: f64,
    dv_into_shoal_m3: f64,
    dv_bg_m3: f64,
) -> (f64, f64, f64, f64) {
    fdmr_math::tidal_storage::step_shoal_fill_drain(
        channel_vol_m3,
        channel_sal,
        shoal_vol_m3,
        shoal_sal,
        dv_into_shoal_m3,
        dv_bg_m3,
    )
}

/// Richardson-braked baroclinic salinity profile step over `dx_m` (`#289`), with optional
/// shallow-channel cubic depth attenuation `(depth_m / ref_strait_depth_m)^3` when
/// `ref_strait_depth_m > 0.0`.
#[pyfunction]
#[pyo3(signature = (s_seaward, s_fresh, dx_m, l_bg_m, gamma, s_ref, substeps = 25, depth_m = 0.0, ref_strait_depth_m = 0.0))]
#[allow(clippy::too_many_arguments)]
fn step_ri_braked_profile(
    s_seaward: f64,
    s_fresh: f64,
    dx_m: f64,
    l_bg_m: f64,
    gamma: f64,
    s_ref: f64,
    substeps: usize,
    depth_m: f64,
    ref_strait_depth_m: f64,
) -> f64 {
    dispersion::step_ri_braked_profile_depth_gated(
        s_seaward,
        s_fresh,
        dx_m,
        l_bg_m,
        gamma,
        s_ref,
        substeps,
        depth_m,
        ref_strait_depth_m,
    )
}

/// Net air–water surface heat flux (`W/m²`, positive warms) with strict `kPa`
/// saturation vapour-pressure guardrail and marine sky emissivity (`#297`).
#[pyfunction]
#[pyo3(signature = (water_temp_c, air_temp_c, rel_humidity_frac, wind_10m_m_s, shortwave_w_m2, cloud_frac = 0.0, air_emissivity = 0.935))]
fn thermal_net_flux_kpa(
    water_temp_c: f64,
    air_temp_c: f64,
    rel_humidity_frac: f64,
    wind_10m_m_s: f64,
    shortwave_w_m2: f64,
    cloud_frac: f64,
    air_emissivity: f64,
) -> f64 {
    fdmr_math::thermal::net_surface_heat_flux_kpa(
        water_temp_c,
        air_temp_c,
        rel_humidity_frac,
        wind_10m_m_s,
        shortwave_w_m2,
        cloud_frac,
        air_emissivity,
    )
}

/// Coupled 2-layer channel + shallow lateral mudflat thermal step (`#297`).
#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn step_two_layer_flat_thermal(
    t_top_c: f64,
    t_bot_c: f64,
    t_flat_c: f64,
    h_top_m: f64,
    h_bot_m: f64,
    h_flat_m: f64,
    flat_area_ratio: f64,
    flat_exchange_tau_s: f64,
    sal_top_psu: f64,
    sal_bot_psu: f64,
    air_temp_c: f64,
    rel_humidity_frac: f64,
    wind_10m_m_s: f64,
    shortwave_w_m2: f64,
    cloud_frac: f64,
    dt_s: f64,
) -> (f64, f64, f64) {
    fdmr_math::thermal::step_two_layer_flat_thermal(
        t_top_c,
        t_bot_c,
        t_flat_c,
        h_top_m,
        h_bot_m,
        h_flat_m,
        flat_area_ratio,
        flat_exchange_tau_s,
        sal_top_psu,
        sal_bot_psu,
        air_temp_c,
        rel_humidity_frac,
        wind_10m_m_s,
        shortwave_w_m2,
        cloud_frac,
        dt_s,
    )
}

/// Compiled Rust 250-m Uniform Spatial-Grid Hash + 3D Depth-Sheared Mouth-Dipole Plume Integrator (`C24`).
#[pyfunction]
#[allow(
    clippy::too_many_arguments,
    clippy::too_many_lines,
    clippy::type_complexity,
    clippy::unnecessary_wraps,
    clippy::cast_possible_wrap,
    clippy::unreadable_literal,
    clippy::manual_midpoint,
    clippy::cast_precision_loss
)]
fn advect_3d_plume_spatial_esi(
    px_init: Vec<f64>,
    py_init: Vec<f64>,
    pz_init: Vec<f64>,
    windage_f: Vec<f64>,
    ws_settle: Vec<f64>,
    is_surface_locked: Vec<bool>,
    u_throat_series: Vec<f64>,
    seg_x0: Vec<f64>,
    seg_y0: Vec<f64>,
    seg_x1: Vec<f64>,
    seg_y1: Vec<f64>,
    seg_class: Vec<usize>,
    wind_u: f64,
    wind_v: f64,
    v_shelf: f64,
    u_bc_amp: f64,
    w_mouth: f64,
    h_mouth: f64,
    dt: f64,
    hit_radius_m: f64,
    use_3d_shear: bool,
    cell_size_m: f64,
    seed: u64,
) -> PyResult<(Vec<f64>, Vec<f64>, Vec<bool>, Vec<i32>, u64, f64)> {
    let t0 = std::time::Instant::now();
    let n_p = px_init.len();
    let n_s = seg_x0.len();
    // Build 2D uniform spatial hash grid over shoreline segments (with hit_radius_m padding)
    let inv_cs = 1.0 / cell_size_m.max(50.0);
    let mut grid: std::collections::HashMap<(i32, i32), Vec<usize>> =
        std::collections::HashMap::new();
    for s in 0..n_s {
        let min_x = seg_x0[s].min(seg_x1[s]) - hit_radius_m;
        let max_x = seg_x0[s].max(seg_x1[s]) + hit_radius_m;
        let min_y = seg_y0[s].min(seg_y1[s]) - hit_radius_m;
        let max_y = seg_y0[s].max(seg_y1[s]) + hit_radius_m;
        let ix0 = (min_x * inv_cs).floor() as i32;
        let ix1 = (max_x * inv_cs).floor() as i32;
        let iy0 = (min_y * inv_cs).floor() as i32;
        let iy1 = (max_y * inv_cs).floor() as i32;
        for ix in ix0..=ix1 {
            for iy in iy0..=iy1 {
                grid.entry((ix, iy)).or_default().push(s);
            }
        }
    }

    let mut px = px_init;
    let mut py = py_init;
    let mut pz = pz_init;
    let mut returned = vec![false; n_p];
    let mut beached_cls = vec![-1_i32; n_p];
    let mut rng = fdmr_math::rng::Rng::new(seed);
    let hit_r2 = hit_radius_m * hit_radius_m;
    let kz = 0.012_f64;
    let diff_step = (2.0 * kz * dt).sqrt();

    let mut x_dip = -600.0_f64;
    let mut y_dip = 0.0_f64;
    let mut r_dip = 1450.0_f64;
    let mut total_steps: u64 = 0;

    for (k, &u_th) in u_throat_series.iter().enumerate() {
        let u_self = if u_th < -0.1 {
            let us = 0.28 * u_th.abs();
            x_dip -= us * dt;
            y_dip += 0.35 * v_shelf * dt;
            r_dip = (r_dip + 0.45 * dt).min(5800.0);
            us
        } else {
            x_dip = (x_dip - 0.05 * dt).max(-9500.0);
            if k > 0 && u_throat_series[k - 1] >= 0.0 && u_th < 0.0 {
                x_dip = -600.0;
                y_dip = 0.0;
                r_dip = 1450.0;
            }
            0.08
        };
        let inv_rd2 = 1.0 / (r_dip * r_dip);
        let r_soft2 = 0.05 * r_dip * r_dip;
        let sink_soft2 = (0.42 * w_mouth).powi(2);

        for i in 0..n_p {
            if returned[i] || beached_cls[i] >= 0 {
                continue;
            }
            total_steps += 1;
            let (xi, yi, zi) = (px[i], py[i], pz[i]);
            let dx = xi - x_dip;
            let dy = yi - y_dip;
            let env = (-(dx * dx + dy * dy + r_soft2) * inv_rd2).exp();
            let u_dip = -u_self * env * (2.0 - 2.0 * dy * dy * inv_rd2);
            let v_dip = -u_self * env * (2.0 * dx * dy * inv_rd2);

            let (u_pot, v_pot) = if u_th > 0.0 {
                if xi < 0.0 {
                    let r_m2 = xi * xi + yi * yi + sink_soft2;
                    let coef = (u_th * w_mouth) / (std::f64::consts::PI * r_m2);
                    (-coef * xi, -coef * yi)
                } else {
                    (u_th, -0.15 * yi / w_mouth.max(1.0) * u_th)
                }
            } else if xi >= 0.0 {
                (u_th, 0.0)
            } else {
                let jet =
                    (-(yi / (0.65 * w_mouth)).powi(2)).exp() * (-(-xi).max(0.0) / 6500.0).exp();
                (u_th * jet, 0.0)
            };
            let shore_ramp = (-xi / 1800.0).clamp(0.0, 1.0);
            let u2d = u_dip + u_pot;
            let v2d = v_dip + v_pot + v_shelf * shore_ramp;

            let (ut, vt) = if use_3d_shear {
                let sig = (1.0 + zi / h_mouth).clamp(0.02, 1.0);
                let log_fac = 0.62 + 0.56 * sig.powf(0.35);
                let throat_prox = (-(-xi).max(0.0) / 8500.0).exp();
                let u_bc = u_bc_amp * (0.42 - sig) * 2.2 * throat_prox;
                let surf_w = (zi / 2.5).exp();
                let wf = 0.014 * surf_w + windage_f[i];
                let zn = if is_surface_locked[i] {
                    -0.10
                } else {
                    (zi + ws_settle[i] * dt + diff_step * rng.normal())
                        .clamp(-0.96 * h_mouth, -0.05)
                };
                pz[i] = zn;
                (
                    u2d * log_fac + u_bc + wf * wind_u,
                    v2d * log_fac + wf * wind_v,
                )
            } else {
                (u2d + windage_f[i] * wind_u, v2d + windage_f[i] * wind_v)
            };

            let xn = xi + ut * dt;
            let yn = yi + vt * dt;
            px[i] = xn;
            py[i] = yn;

            if xn > 450.0 && yn.abs() <= 920.0 {
                returned[i] = true;
                continue;
            }
            if yn.abs() > 820.0 {
                let gx = (xn * inv_cs).floor() as i32;
                let gy = (yn * inv_cs).floor() as i32;
                if let Some(cands) = grid.get(&(gx, gy)) {
                    let mut best_d2 = hit_r2 + 1.0;
                    let mut best_c = -1_i32;
                    for &s in cands {
                        let vx = seg_x1[s] - seg_x0[s];
                        let vy = seg_y1[s] - seg_y0[s];
                        let len2 = (vx * vx + vy * vy).max(1.0);
                        let t = (((xn - seg_x0[s]) * vx + (yn - seg_y0[s]) * vy) / len2)
                            .clamp(0.0, 1.0);
                        let dx_s = xn - (seg_x0[s] + t * vx);
                        let dy_s = yn - (seg_y0[s] + t * vy);
                        let d2 = dx_s * dx_s + dy_s * dy_s;
                        if d2 <= hit_r2 && d2 < best_d2 {
                            best_d2 = d2;
                            best_c = seg_class[s] as i32;
                        }
                    }
                    if best_c >= 0 {
                        beached_cls[i] = best_c;
                    }
                }
            }
        }
    }
    Ok((
        px,
        py,
        returned,
        beached_cls,
        total_steps,
        t0.elapsed().as_secs_f64(),
    ))
}

/// Compiled Rust Multi-Rate Berger-Colella Conservative Flux-Register LTS v2 Benchmark (`C24` / `#201`).
#[pyfunction]
#[allow(
    clippy::too_many_arguments,
    clippy::too_many_lines,
    clippy::type_complexity,
    clippy::unnecessary_wraps,
    clippy::cast_possible_wrap,
    clippy::unreadable_literal,
    clippy::manual_midpoint,
    clippy::cast_precision_loss
)]
fn lts_v2_rust_benchmark(
    n_coarse_each: usize,
    n_fine: usize,
    step_ratio_m: usize,
    n_macro_steps: usize,
) -> PyResult<(f64, f64, f64, f64, f64, f64)> {
    let n_tot = 2 * n_coarse_each + n_fine;
    let i_l = n_coarse_each;
    let i_r = n_coarse_each + n_fine;
    let mut dx = vec![1500.0; n_tot];
    let mut width = vec![850.0; n_tot];
    let mut bed = vec![-9.0; n_tot];
    for i in i_l..i_r {
        dx[i] = 125.0;
        width[i] = 290.0;
        bed[i] = -6.8;
    }
    let dt_fine = 4.0_f64;
    let dt_coarse = (step_ratio_m as f64) * dt_fine;
    let manning = 0.024_f64;

    let flux_fn = |el: f64,
                   bl: f64,
                   wl: f64,
                   dxl: f64,
                   sl: f64,
                   er: f64,
                   br: f64,
                   wr: f64,
                   dxr: f64,
                   sr: f64|
     -> (f64, f64) {
        let hf = (0.5 * ((el - bl).max(0.2) + (er - br).max(0.2))).max(0.25);
        let wf = 0.5 * (wl + wr);
        let dist = 0.5 * (dxl + dxr);
        let dz_dx = (er - el) / dist;
        let mut q = -wf * hf.powf(1.6666667) * dz_dx / (manning * (dz_dx.abs() + 1.8e-4).sqrt());
        let q_cap = 0.35 * (wl * dxl).min(wr * dxr) * hf / dt_fine;
        q = q.clamp(-q_cap, q_cap);
        let s_up = if q >= 0.0 { sl } else { sr };
        (q, q * s_up + 85.0 * (wf * hf / dist) * (sl - sr))
    };

    // 1. Global Fine Reference in Compiled Rust
    let mut eta_ref = vec![0.25; n_tot];
    let mut vol_ref = vec![0.0; n_tot];
    let mut sm_ref = vec![0.0; n_tot];
    let mut x_acc = 0.0_f64;
    for i in 0..n_tot {
        x_acc += dx[i];
        let s0 = 30.0 * (-x_acc / 38000.0).exp() + 0.15;
        vol_ref[i] = (eta_ref[i] - bed[i]) * width[i] * dx[i];
        sm_ref[i] = vol_ref[i] * s0;
    }
    let mut eta_lts = eta_ref.clone();
    let mut vol_lts = vol_ref.clone();
    let mut sm_lts = sm_ref.clone();
    let v_init: f64 = vol_lts.iter().sum();
    let s_init: f64 = sm_lts.iter().sum();

    let t_ref0 = std::time::Instant::now();
    let mut q_f = vec![0.0; n_tot + 1];
    let mut fs_f = vec![0.0; n_tot + 1];
    for ms in 0..(n_macro_steps * step_ratio_m) {
        let t_now = (ms as f64) * dt_fine;
        let z_sea = 0.25 + 1.15 * (2.0 * std::f64::consts::PI * t_now / 44714.0).sin();
        let s0 = sm_ref[0] / vol_ref[0].max(1.0);
        let (q0, fs0) = flux_fn(
            z_sea, bed[0], width[0], dx[0], 31.5, eta_ref[0], bed[0], width[0], dx[0], s0,
        );
        q_f[0] = q0;
        fs_f[0] = fs0;
        for f in 1..n_tot {
            let sl = sm_ref[f - 1] / vol_ref[f - 1].max(1.0);
            let sr = sm_ref[f] / vol_ref[f].max(1.0);
            let (qq, fss) = flux_fn(
                eta_ref[f - 1],
                bed[f - 1],
                width[f - 1],
                dx[f - 1],
                sl,
                eta_ref[f],
                bed[f],
                width[f],
                dx[f],
                sr,
            );
            q_f[f] = qq;
            fs_f[f] = fss;
        }
        q_f[n_tot] = -340.0;
        fs_f[n_tot] = -340.0 * 0.15;
        for i in 0..n_tot {
            vol_ref[i] += dt_fine * (q_f[i] - q_f[i + 1]);
            sm_ref[i] += dt_fine * (fs_f[i] - fs_f[i + 1]);
            eta_ref[i] = bed[i] + vol_ref[i] / (width[i] * dx[i]);
        }
    }
    let wall_ref = t_ref0.elapsed().as_secs_f64();

    // 2. Berger-Colella Flux-Register LTS v2 in Compiled Rust
    let t_lts0 = std::time::Instant::now();
    let mut cum_w = 0.0_f64;
    let mut cum_s = 0.0_f64;
    for km in 0..n_macro_steps {
        let t_mac = (km as f64) * dt_coarse;
        let z_sea =
            0.25 + 1.15 * (2.0 * std::f64::consts::PI * (t_mac + 0.5 * dt_coarse) / 44714.0).sin();
        let s0 = sm_lts[0] / vol_lts[0].max(1.0);
        let (q0, fs0) = flux_fn(
            z_sea, bed[0], width[0], dx[0], 31.5, eta_lts[0], bed[0], width[0], dx[0], s0,
        );
        q_f[0] = q0;
        fs_f[0] = fs0;
        for f in 1..=i_l {
            let sl = sm_lts[f - 1] / vol_lts[f - 1].max(1.0);
            let sr = sm_lts[f] / vol_lts[f].max(1.0);
            let (qq, fss) = flux_fn(
                eta_lts[f - 1],
                bed[f - 1],
                width[f - 1],
                dx[f - 1],
                sl,
                eta_lts[f],
                bed[f],
                width[f],
                dx[f],
                sr,
            );
            q_f[f] = qq;
            fs_f[f] = fss;
        }
        for f in i_r..n_tot {
            let sl = sm_lts[f - 1] / vol_lts[f - 1].max(1.0);
            let sr = sm_lts[f] / vol_lts[f].max(1.0);
            let (qq, fss) = flux_fn(
                eta_lts[f - 1],
                bed[f - 1],
                width[f - 1],
                dx[f - 1],
                sl,
                eta_lts[f],
                bed[f],
                width[f],
                dx[f],
                sr,
            );
            q_f[f] = qq;
            fs_f[f] = fss;
        }
        q_f[n_tot] = -340.0;
        fs_f[n_tot] = -340.0 * 0.15;

        let (qp_l, fsp_l) = (q_f[i_l], fs_f[i_l]);
        let (qp_r, fsp_r) = (q_f[i_r], fs_f[i_r]);
        let (el_old, sl_old) = (
            eta_lts[i_l - 1],
            sm_lts[i_l - 1] / vol_lts[i_l - 1].max(1.0),
        );
        let (er_old, sr_old) = (eta_lts[i_r], sm_lts[i_r] / vol_lts[i_r].max(1.0));

        for i in 0..i_l {
            vol_lts[i] += dt_coarse * (q_f[i] - q_f[i + 1]);
            sm_lts[i] += dt_coarse * (fs_f[i] - fs_f[i + 1]);
            eta_lts[i] = bed[i] + vol_lts[i] / (width[i] * dx[i]);
        }
        for i in i_r..n_tot {
            vol_lts[i] += dt_coarse * (q_f[i] - q_f[i + 1]);
            sm_lts[i] += dt_coarse * (fs_f[i] - fs_f[i + 1]);
            eta_lts[i] = bed[i] + vol_lts[i] / (width[i] * dx[i]);
        }
        cum_w += dt_coarse * (q_f[0] - q_f[n_tot]);
        cum_s += dt_coarse * (fs_f[0] - fs_f[n_tot]);

        let (el_new, sl_new) = (
            eta_lts[i_l - 1],
            sm_lts[i_l - 1] / vol_lts[i_l - 1].max(1.0),
        );
        let (er_new, sr_new) = (eta_lts[i_r], sm_lts[i_r] / vol_lts[i_r].max(1.0));
        let mut reg_w_l = -dt_coarse * qp_l;
        let mut reg_s_l = -dt_coarse * fsp_l;
        let mut reg_w_r = -dt_coarse * qp_r;
        let mut reg_s_r = -dt_coarse * fsp_r;

        for sub in 0..step_ratio_m {
            let a = ((sub as f64) + 0.5) / (step_ratio_m as f64);
            let zhl = (1.0 - a) * el_old + a * el_new;
            let shl = (1.0 - a) * sl_old + a * sl_new;
            let zhr = (1.0 - a) * er_old + a * er_new;
            let shr = (1.0 - a) * sr_old + a * sr_new;

            let sf0 = sm_lts[i_l] / vol_lts[i_l].max(1.0);
            let (qbl, fsbl) = flux_fn(
                zhl,
                bed[i_l - 1],
                width[i_l - 1],
                dx[i_l - 1],
                shl,
                eta_lts[i_l],
                bed[i_l],
                width[i_l],
                dx[i_l],
                sf0,
            );
            q_f[i_l] = qbl;
            fs_f[i_l] = fsbl;
            for f in (i_l + 1)..i_r {
                let sl = sm_lts[f - 1] / vol_lts[f - 1].max(1.0);
                let sr = sm_lts[f] / vol_lts[f].max(1.0);
                let (qq, fss) = flux_fn(
                    eta_lts[f - 1],
                    bed[f - 1],
                    width[f - 1],
                    dx[f - 1],
                    sl,
                    eta_lts[f],
                    bed[f],
                    width[f],
                    dx[f],
                    sr,
                );
                q_f[f] = qq;
                fs_f[f] = fss;
            }
            let sfn = sm_lts[i_r - 1] / vol_lts[i_r - 1].max(1.0);
            let (qbr, fsbr) = flux_fn(
                eta_lts[i_r - 1],
                bed[i_r - 1],
                width[i_r - 1],
                dx[i_r - 1],
                sfn,
                zhr,
                bed[i_r],
                width[i_r],
                dx[i_r],
                shr,
            );
            q_f[i_r] = qbr;
            fs_f[i_r] = fsbr;

            for i in i_l..i_r {
                vol_lts[i] += dt_fine * (q_f[i] - q_f[i + 1]);
                sm_lts[i] += dt_fine * (fs_f[i] - fs_f[i + 1]);
                eta_lts[i] = bed[i] + vol_lts[i] / (width[i] * dx[i]);
            }
            reg_w_l += dt_fine * qbl;
            reg_s_l += dt_fine * fsbl;
            reg_w_r += dt_fine * qbr;
            reg_s_r += dt_fine * fsbr;
        }
        vol_lts[i_l - 1] -= reg_w_l;
        sm_lts[i_l - 1] -= reg_s_l;
        eta_lts[i_l - 1] = bed[i_l - 1] + vol_lts[i_l - 1] / (width[i_l - 1] * dx[i_l - 1]);
        vol_lts[i_r] += reg_w_r;
        sm_lts[i_r] += reg_s_r;
        eta_lts[i_r] = bed[i_r] + vol_lts[i_r] / (width[i_r] * dx[i_r]);
    }
    let wall_lts = t_lts0.elapsed().as_secs_f64();
    let v_end: f64 = vol_lts.iter().sum();
    let s_end: f64 = sm_lts.iter().sum();
    let w_drift = ((v_end - v_init) - cum_w).abs() / v_init.max(1.0);
    let s_drift = ((s_end - s_init) - cum_s).abs() / s_init.max(1.0);
    let mut sq_eta = 0.0;
    let mut sq_sal = 0.0;
    for i in 0..n_tot {
        sq_eta += (eta_lts[i] - eta_ref[i]).powi(2);
        let sr = sm_ref[i] / vol_ref[i].max(1.0);
        let sl = sm_lts[i] / vol_lts[i].max(1.0);
        sq_sal += (sl - sr).powi(2);
    }
    let eta_rmse = (sq_eta / (n_tot as f64)).sqrt();
    let sal_rmse = (sq_sal / (n_tot as f64)).sqrt();
    Ok((wall_ref, wall_lts, w_drift, s_drift, eta_rmse, sal_rmse))
}

#[pymodule]
fn fdmr_py(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(shear_velocity, m)?)?;
    m.add_function(wrap_pyfunction!(fischer_k, m)?)?;
    m.add_function(wrap_pyfunction!(shear_velocities, m)?)?;
    m.add_function(wrap_pyfunction!(fischer_ks, m)?)?;
    m.add_function(wrap_pyfunction!(transverse_mixings, m)?)?;
    m.add_function(wrap_pyfunction!(godin, m)?)?;
    m.add_function(wrap_pyfunction!(godin_edge, m)?)?;
    // Elder's lateral mixing coefficient, as the engine uses it: written once (#70).
    m.add("ELDER_LATERAL", dispersion::ELDER_LATERAL)?;
    m.add("DENG_STRAIGHT", dispersion::DENG_STRAIGHT)?;
    m.add_function(wrap_pyfunction!(fickian_distance, m)?)?;
    // The parcel physics the river tracer runs, so checks drive the engine (#127).
    m.add_class::<PyRng>()?;
    m.add("DEAD_ZONE_EXCHANGE", dispersion::DEAD_ZONE_EXCHANGE)?;
    m.add_function(wrap_pyfunction!(shear_profile_c, m)?)?;
    m.add_function(wrap_pyfunction!(step_shear, m)?)?;
    m.add_function(wrap_pyfunction!(dead_zone_switch, m)?)?;
    m.add_function(wrap_pyfunction!(move_in_reach, m)?)?;
    m.add_function(wrap_pyfunction!(reach_arrivals, m)?)?;
    m.add_function(wrap_pyfunction!(froude_ice_bridging_factor, m)?)?;
    m.add_function(wrap_pyfunction!(advect_3d_plume_spatial_esi, m)?)?;
    m.add_function(wrap_pyfunction!(lts_v2_rust_benchmark, m)?)?;
    m.add_function(wrap_pyfunction!(reach_arrivals_bank_storage, m)?)?;
    m.add_function(wrap_pyfunction!(fit_power_law, m)?)?;
    m.add_function(wrap_pyfunction!(lag_by_cross_correlation, m)?)?;
    m.add_function(wrap_pyfunction!(cross_correlation_peak, m)?)?;
    m.add_function(wrap_pyfunction!(route, m)?)?;
    m.add_function(wrap_pyfunction!(certainty_at, m)?)?;
    m.add_function(wrap_pyfunction!(practical_salinity, m)?)?;
    m.add_function(wrap_pyfunction!(write_field_file, m)?)?;
    m.add_function(wrap_pyfunction!(read_field_file, m)?)?;
    m.add_function(wrap_pyfunction!(saint_venant_run, m)?)?;
    m.add_class::<SaintVenant>()?;
    m.add_class::<PyAndersonAccelerator>()?;
    m.add_class::<MeshParcels>()?;
    m.add_class::<RegionParcels>()?;
    m.add_class::<NetworkParcels>()?;
    m.add_class::<RiverParcels>()?;
    m.add_function(wrap_pyfunction!(gate_device_flow, m)?)?;
    m.add_function(wrap_pyfunction!(confluence_transverse_metrics, m)?)?;
    m.add_function(wrap_pyfunction!(biology_bindings::biology_band_scores, m)?)?;
    m.add_function(wrap_pyfunction!(
        biology_bindings::biology_bloom_classes,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(biology_bindings::biology_bed_light, m)?)?;
    m.add_class::<biology_bindings::PyBioSideCar>()?;
    m.add_function(wrap_pyfunction!(biology_bindings::bio_lunar_cycle, m)?)?;
    m.add_function(wrap_pyfunction!(
        biology_bindings::bio_step_dissolved_oxygen,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        biology_bindings::bio_step_benthic_filter,
        m
    )?)?;
    ice_bindings::register(m)?;
    sediment_bindings::register(m)?;
    wave_bindings::register(m)?;
    m.add_function(wrap_pyfunction!(water_density_kg_m3, m)?)?;
    m.add_function(wrap_pyfunction!(classify_estuarine_regime, m)?)?;
    m.add_function(wrap_pyfunction!(fate_step_anoxic_transformation, m)?)?;
    m.add_function(wrap_pyfunction!(shoal_prism_conductance, m)?)?;
    m.add_function(wrap_pyfunction!(step_shoal_capacitor, m)?)?;
    m.add_function(wrap_pyfunction!(step_shoal_fill_drain, m)?)?;
    m.add_function(wrap_pyfunction!(step_ri_braked_profile, m)?)?;
    m.add_function(wrap_pyfunction!(thermal_net_flux_kpa, m)?)?;
    m.add_function(wrap_pyfunction!(step_two_layer_flat_thermal, m)?)?;
    #[cfg(feature = "layered")]
    m.add_class::<PyLayered>()?;
    #[cfg(feature = "hydraulic-midpoint")]
    midpoint_bindings::register(m)?;
    Ok(())
}
