//! Fixed held-out schedule controls; no production default changes.
#![cfg(test)]
#![allow(clippy::float_cmp)]

use super::*;
use std::f64::consts::PI;
use std::fs::{self, File};
use std::io::{BufWriter, Write};
use std::path::Path;

#[derive(Clone)]
struct Case {
    name: &'static str,
    mode: usize,
    exchange: Vec<f64>,
    courant: f64,
    duration: f64,
    kind: &'static str,
    fine: Option<f64>,
}

fn cases() -> Vec<Case> {
    vec![
        Case {
            name: "wave_mode3_dt17",
            mode: 3,
            exchange: vec![17.],
            courant: 0.4,
            duration: 12000.,
            kind: "wave",
            fine: None,
        },
        Case {
            name: "wave_mode11_dt37",
            mode: 11,
            exchange: vec![37.],
            courant: 0.7,
            duration: 12000.,
            kind: "wave",
            fine: None,
        },
        Case {
            name: "wave_mode15_dt53",
            mode: 15,
            exchange: vec![53.],
            courant: 0.9,
            duration: 12000.,
            kind: "wave",
            fine: None,
        },
        Case {
            name: "wave_variable_exchange",
            mode: 11,
            exchange: vec![17., 37., 53., 11.],
            courant: 0.7,
            duration: 12000.,
            kind: "wave",
            fine: None,
        },
        Case {
            name: "wave_variable_cfl",
            mode: 11,
            exchange: vec![37.],
            courant: 0.4,
            duration: 12000.,
            kind: "variable_cfl",
            fine: None,
        },
        Case {
            name: "wave_varying_depth",
            mode: 2,
            exchange: vec![37.],
            courant: 0.7,
            duration: 12000.,
            kind: "depth",
            fine: Some(0.25),
        },
        Case {
            name: "stratified_lake",
            mode: 0,
            exchange: vec![53.],
            courant: 0.9,
            duration: 12000.,
            kind: "lake",
            fine: None,
        },
        Case {
            name: "wet_dry_release",
            mode: 0,
            exchange: vec![23.],
            courant: 0.7,
            duration: 1000.,
            kind: "dry",
            fine: Some(0.05),
        },
        Case {
            name: "reversing_ports",
            mode: 0,
            exchange: vec![37.],
            courant: 0.9,
            duration: 3600.,
            kind: "ports",
            fine: Some(0.1),
        },
    ]
}

fn make(case: &Case) -> Block {
    let nc = if case.kind == "ports" { 16 } else { 32 };
    let width = if case.kind == "ports" { 100. } else { 500. };
    let n = if case.kind == "lake" { 2 } else { 1 };
    let beds = (0..nc)
        .map(|c| match case.kind {
            "depth" | "lake" => -(12. + 4. * (2. * PI * (c as f64 + 0.5) / nc as f64).cos()),
            "dry" => 0.,
            "ports" => -4.,
            _ => -40.,
        })
        .collect::<Vec<_>>();
    let cells = beds
        .iter()
        .map(|&bed| Cell {
            section: Section::rectangular(bed, width, 100.),
            length: 125.,
        })
        .collect();
    let faces = if case.kind == "ports" {
        let mut f = vec![Face {
            from: End::Port(0),
            to: End::Cell(0),
            dx: 62.5,
            azimuth: 90.,
            prev: None,
            next: Some(1),
        }];
        f.extend((1..nc).map(|c| Face {
            from: End::Cell(c - 1),
            to: End::Cell(c),
            dx: 125.,
            azimuth: 90.,
            prev: Some(c - 1),
            next: Some(c + 1),
        }));
        f.push(Face {
            from: End::Cell(nc - 1),
            to: End::Port(1),
            dx: 62.5,
            azimuth: 90.,
            prev: Some(nc - 1),
            next: None,
        });
        f
    } else {
        (0..nc)
            .map(|c| Face {
                from: End::Cell(c),
                to: End::Cell((c + 1) % nc),
                dx: 125.,
                azimuth: 90.,
                prev: Some((c + nc - 1) % nc),
                next: Some((c + 1) % nc),
            })
            .collect()
    };
    let mut block = Block::new(
        Params {
            layers: n,
            manning: 0.,
            interfacial: 0.,
            courant: case.courant,
            ..Params::default()
        },
        cells,
        faces,
        if case.kind == "ports" { 2 } else { 0 },
    )
    .unwrap();
    for (c, &bed) in beds.iter().enumerate() {
        let theta = 2. * PI * case.mode as f64 * (c as f64 + 0.5) / nc as f64;
        let area = match case.kind {
            "lake" => vec![4. * width, (-bed - 4.) * width],
            "dry" => vec![if c < 8 { width } else { 0. }],
            "ports" => vec![4. * width],
            "depth" => vec![(-bed + 0.5 * theta.cos()) * width],
            _ => vec![(-bed + 0.0001 * theta.cos()) * width],
        };
        block
            .set_cell(c, &area, &if n == 2 { vec![20., 30.] } else { vec![30.] })
            .unwrap();
    }
    for fi in 0..block.faces.len() {
        // Ring face fi lies at (fi+1)*dx, while cell c is at (c+1/2)*dx.
        let theta = 2. * PI * case.mode as f64 * (fi as f64 + 1.) / nc as f64;
        block.u[fi].fill(match case.kind {
            "wave" | "variable_cfl" => 0.0001 * (G / 40.).sqrt() * theta.cos(),
            "depth" => 0.5 * (G / 12.).sqrt() * theta.cos(),
            _ => 0.,
        });
    }
    block.set_tracer(&vec![vec![0.000_002; n]; nc]).unwrap();
    block
}

fn boundaries(case: &Case, t: f64) -> Vec<Boundary> {
    if case.kind != "ports" {
        return Vec::new();
    }
    vec![
        Boundary::Level {
            level: 0.,
            interfaces: vec![],
            salinity: vec![30.],
        },
        Boundary::Level {
            level: 0.2 * (2. * PI * t / 600.).sin(),
            interfaces: vec![],
            salinity: vec![30.],
        },
    ]
}

fn snapshot(out: &mut impl Write, t: f64, block: &Block) {
    let z = block.levels();
    for (c, col) in z.iter().enumerate() {
        for k in 0..block.params.layers {
            writeln!(
                out,
                "{t:.17e},{c},{k},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e}",
                block.area[c][k],
                block.salt[c][k],
                block.tracer[c][k],
                col[k],
                col[k + 1],
                block.cells[c].section.bed()
            )
            .unwrap();
        }
    }
}

fn velocities(out: &mut impl Write, t: f64, block: &Block) {
    for f in 0..block.faces.len() {
        for k in 0..block.params.layers {
            writeln!(
                out,
                "{t:.17e},{f},{k},{:.17e},{:.17e}",
                block.u[f][k], block.q[f][k]
            )
            .unwrap();
        }
    }
}

fn run(case: &Case, scheme: &str, root: &Path) {
    let dest = root.join(format!("{}-{scheme}", case.name));
    fs::create_dir(&dest).unwrap();
    let mut block = make(case);
    block.set_hydraulic_diagnostic(true, scheme == "equal");
    let mut state = BufWriter::new(File::create(dest.join("state.csv")).unwrap());
    let mut velocity = BufWriter::new(File::create(dest.join("velocity.csv")).unwrap());
    let mut steps = BufWriter::new(File::create(dest.join("steps.csv")).unwrap());
    let mut ports = BufWriter::new(File::create(dest.join("ports.csv")).unwrap());
    writeln!(
        state,
        "time_s,cell,layer,area_m2,salt_psum3,dye_kg,z_top_m,z_bottom_m,bed_m"
    )
    .unwrap();
    writeln!(velocity, "time_s,face,layer,u_ms,q_m3s").unwrap();
    writeln!(steps, "exchange,time_s,h_s,cfl_limit_s,courant").unwrap();
    writeln!(
        ports,
        "exchange,start_s,end_s,port,layer,vin,vout,sin,sout,din,dout"
    )
    .unwrap();
    let mut t = 0.;
    let mut exchange = 0usize;
    snapshot(&mut state, t, &block);
    velocities(&mut velocity, t, &block);
    while t < case.duration - 1e-9 {
        if case.kind == "variable_cfl" {
            block.params.courant = [0.4, 0.9, 0.55, 0.7][(t / 3000.).floor().min(3.) as usize];
        }
        let mut dt = case.exchange[exchange % case.exchange.len()].min(case.duration - t);
        if case.kind == "variable_cfl" {
            let next = ((t / 3000.).floor() + 1.) * 3000.;
            dt = dt.min(next - t);
        }
        let begin = boundaries(case, t);
        let end = boundaries(case, t + dt);
        let dye = vec![vec![0.000_002; block.params.layers]; block.ports];
        let mut elapsed = 0.;
        while elapsed < dt - 1e-9 {
            let piece = if scheme == "fine" {
                case.fine.unwrap().min(dt - elapsed)
            } else {
                dt - elapsed
            };
            let a = begin
                .iter()
                .zip(&end)
                .map(|(a, b)| between(a, b, elapsed / dt))
                .collect::<Vec<_>>();
            let b = begin
                .iter()
                .zip(&end)
                .map(|(a, b)| between(a, b, (elapsed + piece) / dt))
                .collect::<Vec<_>>();
            let report = block
                .advance_transport(piece, &a, &b, (0., 0.), (0., 0.), &dye, &dye)
                .unwrap();
            assert!(
                block
                    .area
                    .iter()
                    .chain(&block.salt)
                    .chain(&block.tracer)
                    .flatten()
                    .all(|x| x.is_finite() && *x >= 0.),
                "finite nonnegative inventory"
            );
            assert!(
                block.u.iter().flatten().all(|x| x.is_finite()),
                "finite velocity"
            );
            for row in block.hydraulic_trace() {
                writeln!(
                    steps,
                    "{exchange},{:.17e},{:.17e},{:.17e},{:.17e}",
                    t + elapsed + row[0],
                    row[1],
                    row[3],
                    block.params.courant
                )
                .unwrap();
            }
            for (p, row) in report.port_layers.iter().enumerate() {
                for (k, a) in row.iter().enumerate() {
                    writeln!(ports,"{exchange},{:.17e},{:.17e},{p},{k},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e}",t+elapsed,t+elapsed+piece,
                    a.volume_in,a.volume_out,a.salt_in,a.salt_out,a.tracer_in,a.tracer_out).unwrap();
                }
            }
            elapsed += piece;
        }
        t += dt;
        exchange += 1;
        snapshot(&mut state, t, &block);
        velocities(&mut velocity, t, &block);
    }
    fs::write(dest.join("metadata.json"),format!("{{\"case\":\"{}\",\"scheme\":\"{scheme}\",\"mode\":{},\"kind\":\"{}\",\"cells\":{},\"layers\":{},\"duration_s\":{},\"dx_m\":125,\"width_m\":{},\"exchanges\":{exchange},\"status\":\"completed\"}}\n",
        case.name,case.mode,case.kind,block.cells.len(),block.params.layers,case.duration,if case.kind=="ports"{100}else{500})).unwrap();
    println!("completed {} {scheme}", case.name);
}

#[test]
#[ignore = "predeclared held-out hydraulic schedule validation"]
fn export_heldout_schedule_controls() {
    let root = std::env::var("FDMR_HYDRAULIC_VALIDATION").expect("explicit new output root");
    fs::create_dir(&root).unwrap();
    for case in cases() {
        let schemes = if case.fine.is_some() {
            vec!["baseline", "equal", "fine"]
        } else {
            vec!["baseline", "equal"]
        };
        for scheme in schemes {
            if std::panic::catch_unwind(|| run(&case, scheme, Path::new(&root))).is_err() {
                let dest = Path::new(&root).join(format!("{}-{scheme}", case.name));
                fs::write(dest.join("failure.json"),"{\"status\":\"failed\",\"reason\":\"native panic or invalid inventory; partial raw files retained\"}\n").unwrap();
                eprintln!(
                    "failed {} {scheme}; retaining and continuing controls",
                    case.name
                );
            }
        }
    }
}
