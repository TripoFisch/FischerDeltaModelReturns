//! Manufactured carriers through the actual scalar kernel, without momentum.
//! This is a transport accuracy control, not a dynamically predicted flow.

#![cfg(test)]
#![allow(clippy::float_cmp)] // Exact equality certifies unchanged uniform carriers.

use super::*;
use std::f64::consts::PI;
use std::fs::{self, File};
use std::io::{self, BufWriter, Write};
use std::path::Path;

const LENGTH: f64 = 4000.0;
const WIDTH: f64 = 500.0;
const LAYER_DEPTH: f64 = 20.0;
const PERIOD: f64 = 44_712.0;
const UMAX: f64 = 0.12;
const LAYERS: usize = 2;
const PLAN_SHA256: &str = "3b074e25b7e111ff907de10cdf25dce0ab5be590be6d20dd4e159e93854b6157";

fn ring(dx: f64, hat: bool) -> Block {
    let nc = (LENGTH / dx).round() as usize;
    let cells = (0..nc)
        .map(|_| Cell {
            section: Section::rectangular(-40.0, WIDTH, 50.0),
            length: dx,
        })
        .collect();
    let faces = (0..nc)
        .map(|c| Face {
            from: End::Cell(c),
            to: End::Cell((c + 1) % nc),
            dx,
            azimuth: 90.0,
            prev: Some((c + nc - 1) % nc),
            next: Some((c + 1) % nc),
        })
        .collect();
    let params = Params {
        layers: LAYERS,
        manning: 0.0,
        interfacial: 0.0,
        ..Params::default()
    };
    let mut block = Block::new(params, cells, faces, 0).unwrap();
    block.set_still(0.0, &[-20.0], &[30.0, 30.0]).unwrap();
    let mean = 50.0 / (WIDTH * LAYER_DEPTH * LENGTH);
    let theta = PI * dx / LENGTH;
    let sinc = theta.sin() / theta;
    let dye = (0..nc)
        .map(|c| {
            let lo = c as f64 * dx;
            let hi = lo + dx;
            let concentration = if hat {
                let overlap = (hi.min(2500.0) - lo.max(1500.0)).max(0.0);
                50.0 / (WIDTH * LAYER_DEPTH * 1000.0) * overlap / dx
            } else {
                mean * (1.0
                    + 0.5
                        * sinc
                        * (2.0 * PI * (f64::midpoint(lo, hi) - LENGTH / 2.0) / LENGTH).cos())
            };
            vec![concentration; LAYERS]
        })
        .collect::<Vec<_>>();
    block.set_tracer(&dye).unwrap();
    block
}

#[derive(Debug, Clone, Copy, PartialEq)]
struct CarrierAudit {
    accepted_q: [f64; LAYERS],
    max_spatial_deviation: f64,
    cap_count: usize,
    min_q_ratio: f64,
    max_donor_fraction: f64,
    min_volume: f64,
    max_volume_deviation: f64,
}

fn imposed_step(block: &mut Block, h: f64, velocity: [f64; LAYERS]) -> (Report, CarrierAudit) {
    let cols = (0..block.cells.len())
        .map(|c| block.cell_column(c))
        .collect::<Vec<_>>();
    let requested = velocity.map(|u| u * WIDTH * LAYER_DEPTH);
    // These velocities are declared carrier values, not results of momentum.
    block.u.fill(velocity.to_vec());
    let mut report = Report::default();
    block.transport(
        h,
        &[],
        &[],
        &cols,
        &[],
        vec![requested.to_vec(); block.faces.len()],
        &mut report,
    );
    let accepted_q = [block.q[0][0], block.q[0][1]];
    let mut audit = CarrierAudit {
        accepted_q,
        max_spatial_deviation: 0.0,
        cap_count: 0,
        min_q_ratio: 1.0,
        max_donor_fraction: 0.0,
        min_volume: f64::INFINITY,
        max_volume_deviation: 0.0,
    };
    for face in &block.q {
        for k in 0..LAYERS {
            audit.max_spatial_deviation = audit
                .max_spatial_deviation
                .max((face[k] - accepted_q[k]).abs());
            audit.cap_count += usize::from(face[k] != requested[k]);
            if requested[k] != 0.0 {
                audit.min_q_ratio = audit.min_q_ratio.min(face[k] / requested[k]);
            }
        }
    }
    for c in 0..block.cells.len() {
        let expected_volume = WIDTH * LAYER_DEPTH * block.cells[c].length;
        for k in 0..LAYERS {
            let volume = block.area[c][k] * block.cells[c].length;
            audit.min_volume = audit.min_volume.min(volume);
            audit.max_volume_deviation = audit
                .max_volume_deviation
                .max((volume - expected_volume).abs());
            let outward = block.cell_faces[c]
                .iter()
                .map(|&f| {
                    let sign = if block.faces[f].from == End::Cell(c) {
                        1.0
                    } else {
                        -1.0
                    };
                    (sign * block.q[f][k]).max(0.0) * h
                })
                .sum::<f64>();
            audit.max_donor_fraction = audit.max_donor_fraction.max(outward / expected_volume);
            assert!(block.salt[c][k].is_finite() && block.salt[c][k] >= 0.0);
            assert!(block.tracer[c][k].is_finite() && block.tracer[c][k] >= 0.0);
        }
    }
    assert_eq!(audit.max_spatial_deviation, 0.0);
    assert_eq!(audit.cap_count, 0);
    assert_eq!(audit.min_q_ratio, 1.0);
    assert_eq!(audit.max_volume_deviation, 0.0);
    assert!(audit.max_donor_fraction <= 0.2 + 1e-14);
    (report, audit)
}

fn snapshots(writer: &mut impl Write, time: f64, blocks: &[Block; 2]) -> io::Result<()> {
    for (profile, block) in ["smooth", "hat"].iter().zip(blocks) {
        for c in 0..block.cells.len() {
            let dx = block.cells[c].length;
            for k in 0..LAYERS {
                writeln!(
                    writer,
                    "{time:.17e},{profile},{c},{k},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e}",
                    c as f64 * dx,
                    (c + 1) as f64 * dx,
                    block.area[c][k] * dx,
                    block.salt[c][k],
                    block.tracer[c][k]
                )?;
            }
        }
    }
    Ok(())
}

#[allow(clippy::too_many_lines)]
fn export_case(
    destination: &Path,
    carrier: &str,
    dx: f64,
    courant: f64,
    scheme: TransportScheme,
) -> io::Result<()> {
    fs::create_dir(destination)?;
    let reversing = carrier.starts_with("reversing");
    let opposed = carrier.ends_with("opposed");
    let mut blocks = [ring(dx, false), ring(dx, true)];
    for block in &mut blocks {
        block.set_transport_scheme(scheme);
    }
    let mut scalar_audit = super::transport_control_audit::AuditWriter::new(destination)?;
    let mut witness_steps = Vec::new();
    let mut state = BufWriter::new(File::create(destination.join("snapshots.csv"))?);
    writeln!(
        state,
        "time_s,profile,cell,layer,x_left_m,x_right_m,volume_m3,salt_psu_m3,dye_kg"
    )?;
    snapshots(&mut state, 0.0, &blocks)?;
    let mut steps = BufWriter::new(File::create(destination.join("steps.csv"))?);
    writeln!(steps, "step,t0_s,dt_s,requested_q0_m3s,requested_q1_m3s,accepted_q0_m3s,accepted_q1_m3s,max_q_spatial_deviation_m3s,water_cap_count,min_q_ratio,max_donor_fraction,min_volume_m3,max_volume_deviation_m3,dispersion_exchange_m3")?;
    let omega = 2.0 * PI / PERIOD;
    let maximum_h = courant * dx / UMAX;
    let mut t = 0.0;
    let mut step = 0;
    for snapshot in 1..=8 {
        let stop = PERIOD * f64::from(snapshot) / 8.0;
        while t < stop {
            let h = maximum_h.min(stop - t);
            assert!(h > 0.0 && t + h > t);
            // Exact step-integrated displacement. Snapshot boundaries include
            // both sign changes, so no step conceals a reversal of the carrier.
            let mean_u = if reversing {
                UMAX * ((omega * (t + h)).sin() - (omega * t).sin()) / (omega * h)
            } else {
                UMAX
            };
            let velocity = [mean_u, if opposed { -mean_u } else { mean_u }];
            let witness = t == PERIOD * f64::from(snapshot - 1) / 8.0 || t + h == stop;
            if witness {
                witness_steps.push(step);
            }
            let mut audits = Vec::new();
            for (profile, block) in ["smooth", "hat"].into_iter().zip(&mut blocks) {
                block.record_transport_trace = witness;
                let mirror = if witness {
                    let mut off = block.clone();
                    off.record_transport_trace = false;
                    let (report, audit) = imposed_step(&mut off, h, velocity);
                    Some((off, report, audit))
                } else {
                    None
                };
                let (report, audit) = imposed_step(block, h, velocity);
                if let Some((off, other_report, other_audit)) = mirror {
                    super::transport_control_audit::assert_state_bits(block, &off);
                    let mut without_trace = report.clone();
                    without_trace.transport_traces.clear();
                    assert_eq!(without_trace, other_report);
                    assert_eq!(audit, other_audit);
                }
                scalar_audit.record(step, t, h, profile, block, &report, witness)?;
                audits.push(audit);
            }
            let (audit, other) = (audits[0], audits[1]);
            assert_eq!(audit, other, "dye must not change any carrier coefficients");
            let requested = velocity.map(|u| u * WIDTH * LAYER_DEPTH);
            writeln!(steps, "{step},{t:.17e},{h:.17e},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e},{},{:.17e},{:.17e},{:.17e},{:.17e},0",
                     requested[0], requested[1], audit.accepted_q[0], audit.accepted_q[1],
                     audit.max_spatial_deviation, audit.cap_count, audit.min_q_ratio,
                     audit.max_donor_fraction, audit.min_volume, audit.max_volume_deviation)?;
            t += h;
            step += 1;
        }
        assert_eq!(t, stop);
        snapshots(&mut state, t, &blocks)?;
    }
    state.flush()?;
    steps.flush()?;
    scalar_audit.flush()?;
    let metadata = format!(
        concat!(
            "{{\n  \"schema\": 1,\n  \"plan_sha256\": \"{}\",\n  \"carrier\": \"{}\",\n",
            "  \"dx_m\": {}, \"u_max_ms\": {}, \"period_s\": {}, \"duration_s\": {},\n",
            "  \"target_advection_courant\": {}, \"length_m\": {}, \"width_m\": {},\n",
            "  \"layer_depth_m\": {}, \"layers\": {}, \"salinity_psu\": 30,\n",
            "  \"closures\": {{\"dispersion_m\": 0, \"exchange_ms\": 0, \"entrainment\": 0, \"instability_exchange_ms\": 0}},\n",
            "  \"steps\": {}, \"snapshot_times_s\": [0,5589,11178,16767,22356,27945,33534,39123,44712],\n",
            "  \"profiles\": [\"smooth\", \"hat\"], \"initial_dye_kg_per_layer\": 50,\n",
            "  \"smooth\": \"Cmean*(1+0.5*sinc(pi*dx/L)*cos(2*pi*(xc-L/2)/L)); Cmean=50/(W*Hlayer*L)\",\n",
            "  \"hat\": \"Exact cell overlap of [1500,2500) with concentration 50/(W*Hlayer*1000)\",\n",
            "  \"boundary\": \"periodic ring, no ports\",\n",
            "  \"operator\": \"Actual shared native water/scalar kernel; momentum bypassed; exact integrated imposed carrier per step\",\n",
            "  \"support_limit\": \"Uniform-depth two-layer controls; not the original top-10m release, hydraulic prediction or physical mixing validation\"\n}}\n"
        ),
        PLAN_SHA256, carrier, dx, UMAX, PERIOD, PERIOD, courant, LENGTH, WIDTH, LAYER_DEPTH, LAYERS, step
    );
    let metadata = metadata.replacen("  \"schema\": 1,", &format!(
        "  \"schema\": 1,\n  \"scheme\": \"{scheme:?}\",\n  \"comparison_plan_sha256\": \"{}\",\n  \"witness_steps\": {witness_steps:?},",
        super::transport_control_audit::PLAN), 1);
    fs::write(destination.join("metadata.json"), metadata)?;
    println!("transport control {carrier} dx={dx} advective_courant={courant}: {step} steps");
    Ok(())
}

#[test]
fn shared_kernel_matches_a_force_free_native_substep_bitwise() {
    let mut direct = ring(125.0, true);
    direct.u.fill(vec![UMAX, -UMAX]);
    let mut native = direct.clone();
    let native_report = native
        .advance_transport(0.1, &[], &[], (0.0, 0.0), (0.0, 0.0), &[], &[])
        .unwrap();
    let (direct_report, _) = imposed_step(&mut direct, 0.1, [UMAX, -UMAX]);
    assert_eq!(native_report.substeps, 1);
    assert_eq!(native_report.unstable, direct_report.unstable);
    assert_eq!(native.area, direct.area);
    assert_eq!(native.salt, direct.salt);
    assert_eq!(native.tracer, direct.tracer);
    assert_eq!(native.u, direct.u);
    assert_eq!(native.q, direct.q);
    assert_eq!(native.guess, direct.guess);
}

#[test]
fn periodic_counterflow_preserves_constant_concentration_and_layer_inventories() {
    let mut block = ring(125.0, true);
    block
        .set_tracer(&vec![vec![0.125; LAYERS]; block.cells.len()])
        .unwrap();
    let before = block.clone();
    for sign in [1.0, -1.0] {
        imposed_step(
            &mut block,
            0.125 * 125.0 / UMAX,
            [sign * UMAX, -sign * UMAX],
        );
    }
    assert_eq!(block.area, before.area);
    assert_eq!(block.salt, before.salt);
    assert_eq!(block.tracer, before.tracer);
}

/// Export the frozen 3-grid x 2-Courant x 4-carrier matrix, each carrying two
/// separate tracer profiles. The destination must not exist; no overwrites.
#[test]
#[ignore = "research exporter; set FDMR_TRANSPORT_CONTROLS_OUT to a new directory"]
fn export_transport_controls() {
    let destination = std::env::var_os("FDMR_TRANSPORT_CONTROLS_OUT")
        .expect("FDMR_TRANSPORT_CONTROLS_OUT is required");
    let destination = Path::new(&destination);
    fs::create_dir(destination).expect("new output directory with an existing parent required");
    let scheme = match std::env::var("FDMR_TRANSPORT_SCHEME").as_deref() {
        Ok("LimitedLinearMinmod") => TransportScheme::LimitedLinearMinmod,
        Ok("DonorCell") | Err(_) => TransportScheme::DonorCell,
        _ => panic!("FDMR_TRANSPORT_SCHEME must be DonorCell or LimitedLinearMinmod"),
    };
    for carrier in [
        "constant_same",
        "constant_opposed",
        "reversing_same",
        "reversing_opposed",
    ] {
        for dx in [500.0, 250.0, 125.0] {
            for courant in [0.002, 0.2] {
                let id = format!("{carrier}-dx{dx}-c{courant}");
                export_case(&destination.join(id), carrier, dx, courant, scheme)
                    .expect("exported control");
            }
        }
    }
}
