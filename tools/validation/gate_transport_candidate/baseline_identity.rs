//! Same public-API witness compiled against baseline and candidate default.
#![cfg(feature = "layered")]

use fdmr_math::layered::{Block, Boundary, Cell, End, Face, Params, Report};
use fdmr_math::saint_venant::Section;
use std::fs::OpenOptions;
use std::io::{BufWriter, Write};

fn record(out: &mut impl Write, case: &str, step: usize, block: &Block, report: &Report) {
    writeln!(out, "{case},{step},substeps,{}", report.substeps).unwrap();
    writeln!(out, "{case},{step},unstable,{}", report.unstable).unwrap();
    let levels = block.levels();
    for (field, rows) in [
        ("areas", block.areas()),
        ("salt", block.salt_mass()),
        ("dye", block.tracer_mass()),
        ("velocity", block.velocities()),
        ("flow", block.flows()),
        ("levels", levels.as_slice()),
    ] {
        for (i, row) in rows.iter().enumerate() {
            for (k, value) in row.iter().enumerate() {
                writeln!(
                    out,
                    "{case},{step},{field},{i},{k},{:016x}",
                    value.to_bits()
                )
                .unwrap();
            }
        }
    }
    for (p, layers) in report.port_layers.iter().enumerate() {
        for (k, budget) in layers.iter().enumerate() {
            for (field, value) in [
                ("water_in", budget.volume_in),
                ("water_out", budget.volume_out),
                ("salt_in", budget.salt_in),
                ("salt_out", budget.salt_out),
                ("dye_in", budget.tracer_in),
                ("dye_out", budget.tracer_out),
            ] {
                writeln!(
                    out,
                    "{case},{step},{field},{p},{k},{:016x}",
                    value.to_bits()
                )
                .unwrap();
            }
        }
    }
}

fn channel(mixing: bool) -> Block {
    let cells = (0..5)
        .map(|c| Cell {
            section: Section::rectangular(-2.0, 10.0, 10.0),
            length: 2.0 + f64::from(c),
        })
        .collect();
    let faces = (0..6)
        .map(|f| Face {
            from: if f == 0 {
                End::Port(0)
            } else {
                End::Cell(f - 1)
            },
            to: if f == 5 { End::Port(1) } else { End::Cell(f) },
            dx: 2.0,
            azimuth: 90.0,
            prev: f.checked_sub(1),
            next: if f < 5 { Some(f + 1) } else { None },
        })
        .collect();
    let mut block = Block::new(
        Params {
            layers: 2,
            manning: 0.01,
            interfacial: 0.002,
            dispersion: if mixing { 0.7 } else { 0.0 },
            entrainment: if mixing { 0.003 } else { 0.0 },
            exchange: if mixing { 0.002 } else { 0.0 },
            instability_exchange: if mixing { 0.01 } else { 0.0 },
            ..Params::default()
        },
        cells,
        faces,
        2,
    )
    .unwrap();
    block.set_still(0.0, &[-1.0], &[1.0, 20.0]).unwrap();
    for c in 0..5 {
        block
            .set_cell(c, &[10.0, 10.0], &[1.0 + c as f64, 20.0 + c as f64])
            .unwrap();
    }
    block
        .set_tracer(
            &(0..5)
                .map(|c| vec![0.1 * f64::from(c), 0.25])
                .collect::<Vec<_>>(),
        )
        .unwrap();
    block
}

#[test]
fn default_transport_identity() {
    let path = std::env::var("FDMR_IDENTITY_OUT").expect("explicit fresh witness path");
    let mut out = BufWriter::new(
        OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(path)
            .unwrap(),
    );
    for mixing in [false, true] {
        let mut block = channel(mixing);
        let name = if mixing {
            "mixed_channel"
        } else {
            "advective_channel"
        };
        for step in 0..40 {
            let sign = if step % 8 < 4 { 1.0 } else { -1.0 };
            let boundaries = vec![
                Boundary::Level {
                    level: sign * 0.08,
                    interfaces: vec![-0.8],
                    salinity: vec![0.0, 32.0],
                },
                Boundary::Level {
                    level: -sign * 0.03,
                    interfaces: vec![-1.2],
                    salinity: vec![35.0, 5.0],
                },
            ];
            let dye = vec![vec![0.0, 1.0], vec![0.5, 0.0]];
            let dt = [0.01, 0.1, 1.0, 3.0, 0.001, 2.0][step % 6];
            let report = block
                .advance_transport(
                    dt,
                    &boundaries,
                    &boundaries,
                    (0.0, 0.0),
                    (0.0, 0.0),
                    &dye,
                    &dye,
                )
                .unwrap();
            record(&mut out, name, step, &block, &report);
        }
    }
    let cells = vec![Cell {
        section: Section::rectangular(-10.0, 10.0, 20.0),
        length: 1.0,
    }];
    let faces = (0..4)
        .map(|p| Face {
            from: End::Cell(0),
            to: End::Port(p),
            dx: 1.0,
            azimuth: 90.0,
            prev: None,
            next: None,
        })
        .collect();
    let mut block = Block::new(
        Params {
            layers: 1,
            manning: 0.0,
            interfacial: 0.0,
            dispersion: 100.0,
            ..Params::default()
        },
        cells,
        faces,
        4,
    )
    .unwrap();
    block.set_still(0.0, &[], &[1.0]).unwrap();
    block.set_tracer(&[vec![0.25]]).unwrap();
    for (step, q) in [-1000.0, 20.0, -100_000.0, 20.0, -10.0]
        .into_iter()
        .enumerate()
    {
        let boundaries = vec![Boundary::Flow { q, salinity: 1.0 }; 4];
        let dye = vec![vec![0.25]; 4];
        let report = block
            .advance_transport(
                0.01,
                &boundaries,
                &boundaries,
                (0.0, 0.0),
                (0.0, 0.0),
                &dye,
                &dye,
            )
            .unwrap();
        record(&mut out, "drain_fanout_reversal", step, &block, &report);
    }
    out.flush().unwrap();
}
