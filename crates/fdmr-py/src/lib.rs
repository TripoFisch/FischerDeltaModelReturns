//! Python bindings to the math library and the published format
//! (specification section 4.2).
//!
//! Thin wrappers only: every calculation lives in `fdmr-math` and every byte
//! of the format in `fdmr-format`, so the model runner (Python) and the compute
//! engine (Rust, in the browser) share the same code. Arguments and results are
//! plain numbers, strings and lists.

#![allow(clippy::needless_pass_by_value)] // PyO3 hands over owned lists

use std::fs::File;
use std::io::{BufReader, BufWriter};

use fdmr_format::{Encoding, Field, FieldFile};
use fdmr_math::saint_venant::{
    Basin, Channel, Element, Facing, Flooded, Forcing, Link, Network, Opening, Pool, Section,
    Settings, State,
};
use fdmr_math::shallow2d::{Breach, Grid, Side};
use fdmr_math::{certainty, dispersion, geometry, routing, salinity, signal};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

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

/// How far below a release Fischer's dispersion holds, m (Fischer 1966, eq. 57, t/T > 6).
#[pyfunction]
fn fickian_distance(velocity: f64, length: f64, hydraulic_radius: f64, shear_velocity: f64) -> f64 {
    dispersion::fickian_distance(velocity, length, hydraulic_radius, shear_velocity)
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
/// bed (m; NaN for land), each cell's Manning's n, its breaches (node, and
/// faces: cell and side, 0 west, 1 east, 2 south, 3 north), and the
/// parameters giving the wind east and north (-1 for none).
type FloodedSpec = (
    usize,
    usize,
    f64,
    Vec<f64>,
    Vec<f64>,
    Vec<(usize, Vec<(usize, u8)>)>,
    (i64, i64),
);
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

/// Run a channel network (`fdmr_math::saint_venant`) for `steps` steps of `dt`
/// s. Elements are the pools, then one link per `links` entry (from node, to
/// node; its flow is its parameter 0). `stage` sets nodes' levels, `inflow`
/// brings flow to nodes (several entries for one node add), `params` gives
/// (element, parameter, series). All series hold a value per step. With
/// `points`, every channel's state is returned too, at the start and every
/// `every` steps; without, that list is empty.
#[pyfunction]
#[pyo3(signature = (nodes, channels, pools, links, flooded, initial, dt, steps, every, theta, tolerance, stage, inflow, params, points=false))]
#[allow(
    clippy::too_many_arguments,
    clippy::type_complexity,
    clippy::too_many_lines
)]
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
) -> PyResult<RunOutput> {
    let err = PyValueError::new_err;
    let mut chans = Vec::with_capacity(channels.len());
    for (i, (up, down, length, manning, secs)) in channels.into_iter().enumerate() {
        let sections = secs
            .into_iter()
            .map(|(z, w, p)| Section::new(z, w, p))
            .collect::<Result<Vec<_>, _>>()
            .map_err(|e| err(format!("channel {i}: {e}")))?;
        chans.push(Channel {
            up,
            down,
            length,
            manning,
            sections,
        });
    }
    let mut elements: Vec<Box<dyn Element>> = Vec::new();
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
        elements.push(Box::new(Pool {
            basin,
            openings,
            inflow: usize::try_from(inflow).ok(),
        }));
    }
    for (from, to) in links {
        elements.push(Box::new(Link { from, to, param: 0 }));
    }
    let first_flooded = elements.len();
    for (nx, ny, dx, bed, manning, breaches, (wx, wy)) in flooded {
        let cells = nx * ny;
        if bed.len() != cells || manning.len() != cells {
            return Err(err(
                "a flooded area needs a bed and a Manning's n per cell".to_string()
            ));
        }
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
            kind: vec![None; cells],
            cover: vec![0.0; cells],
            vegetation: Vec::new(),
        };
        let breaches = breaches
            .into_iter()
            .map(|(node, faces)| Breach {
                node,
                faces: faces.into_iter().map(|(c, s)| (c, side(s))).collect(),
            })
            .collect();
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
    let mut f = Forcing::none(nodes);
    f.params = vec![Vec::new(); n_el];
    for (e, k, _) in &params {
        if f.params[*e].len() <= *k {
            f.params[*e].resize(k + 1, 0.0);
        }
    }
    let set = Settings {
        theta,
        tolerance,
        max_iterations: 40,
    };
    let every = every.max(1);
    let (mut out_z, mut out_q, mut out_e) = (Vec::new(), Vec::new(), Vec::new());
    let mut out_p = Vec::new();
    if points {
        out_p.push(channel_state(&net, &s));
    }
    // The forcing at the step's end, and at its start (for a step taken in parts).
    let fill = |f: &mut Forcing, i: usize| {
        f.stage.iter_mut().for_each(|x| *x = None);
        for (n, v) in &stage {
            f.stage[*n] = Some(v[i]);
        }
        f.inflow.iter_mut().for_each(|x| *x = 0.0);
        for (n, v) in &inflow {
            f.inflow[*n] += v[i];
        }
        for (e, k, v) in &params {
            f.params[*e][*k] = v[i];
        }
    };
    let mut before = f.clone();
    fill(&mut before, 0);
    let mut in_parts = 0usize;
    for i in 0..steps {
        fill(&mut f, i);
        let taken = net
            .step_adaptive(&mut s, dt, &before, &f, &set, HALVINGS)
            .map_err(|e| err(format!("step {i}: {e}")))?;
        if taken > 1 {
            in_parts += 1;
        }
        std::mem::swap(&mut before, &mut f);
        if (i + 1) % every == 0 {
            out_z.push(s.node_z.clone());
            out_q.push(s.q.iter().flat_map(|q| [q[0], q[q.len() - 1]]).collect());
            out_e.push(net.element_summary(&s));
            if points {
                out_p.push(channel_state(&net, &s));
            }
        }
    }
    if in_parts > 0 {
        eprintln!("saint_venant_run: {in_parts} of {steps} steps taken in parts");
    }
    Ok((out_z, out_q, out_e, out_p))
}

/// How many times a failing step is halved before the run gives up (#120):
/// up to 16 parts.
const HALVINGS: u32 = 4;

#[pymodule]
fn fdmr_py(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(shear_velocity, m)?)?;
    m.add_function(wrap_pyfunction!(fischer_k, m)?)?;
    m.add_function(wrap_pyfunction!(shear_velocities, m)?)?;
    m.add_function(wrap_pyfunction!(fischer_ks, m)?)?;
    m.add_function(wrap_pyfunction!(godin, m)?)?;
    m.add_function(wrap_pyfunction!(godin_edge, m)?)?;
    // Elder's lateral mixing coefficient, as the engine uses it: written once (#70).
    m.add("ELDER_LATERAL", dispersion::ELDER_LATERAL)?;
    m.add_function(wrap_pyfunction!(fickian_distance, m)?)?;
    m.add_function(wrap_pyfunction!(fit_power_law, m)?)?;
    m.add_function(wrap_pyfunction!(lag_by_cross_correlation, m)?)?;
    m.add_function(wrap_pyfunction!(cross_correlation_peak, m)?)?;
    m.add_function(wrap_pyfunction!(route, m)?)?;
    m.add_function(wrap_pyfunction!(certainty_at, m)?)?;
    m.add_function(wrap_pyfunction!(practical_salinity, m)?)?;
    m.add_function(wrap_pyfunction!(write_field_file, m)?)?;
    m.add_function(wrap_pyfunction!(read_field_file, m)?)?;
    m.add_function(wrap_pyfunction!(saint_venant_run, m)?)?;
    Ok(())
}
