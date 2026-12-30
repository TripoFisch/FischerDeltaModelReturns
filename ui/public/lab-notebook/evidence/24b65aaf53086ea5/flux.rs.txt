//! Reproduce pressure prediction followed by the agreed boundary discharge.
#[allow(dead_code)]
#[path = "../../../crates/fdmr-math/src/shallow2d.rs"]
mod water;
use water::{Breach, Grid, Inflow, Scheme, Side};
const G: f64 = 9.81;

fn run(scheme: Scheme, label: &str, h1: f64, h2: f64, mode: &str, dt: f64) {
    // One column with two open faces. No wind, internal advection or external sources.
    let g = Grid {
        nx: 1,
        ny: 2,
        dx: 10.,
        scheme,
        bed: vec![Some(-h1), Some(-h2)],
        manning: vec![0.03; 2],
        kind: vec![None; 2],
        cover: vec![0.; 2],
        vegetation: vec![],
    };
    let mut w = g.at_rest(0.);
    let mut b = Breach::open(0, vec![(0, Side::West), (1, Side::West)]);
    if mode == "bank" {
        b.crest = vec![0.02, 0.02];
    }
    let start = g.volume(&w);
    let level = Inflow::Level(0.15, 0.15);
    let predicted = g
        .advance(
            &mut w.clone(),
            dt,
            std::slice::from_ref(&b),
            &[level],
            (0., 0.),
        )
        .mean[0];
    let rate = match mode {
        "draw" => -0.01,
        "empty" => -1.0,
        "stage" | "coupled" => predicted,
        _ => 0.05,
    };
    let request = match mode {
        "fixed" | "draw" | "empty" => Inflow::Flux(rate),
        "stage" => level,
        _ => Inflow::FluxAt(rate, 0.15),
    };
    let result = g.advance(&mut w, dt, &[b], &[request], (0., 0.));
    let total = result.mean[0] * dt;
    let change = g.volume(&w) - start;
    let faces = result.faces[0] + result.faces[2];
    let net = change - total;
    assert!(net.abs() < 1e-8 && (faces - total).abs() < 1e-8);
    assert!(w.eta[0] >= -h1 - 1e-12 && w.eta[1] >= -h2 - 1e-12);
    let expected = (rate * dt).max(-start);
    println!("{scheme:?} {label} {mode} {dt} {start} {rate} {expected} {total} {change} {faces} {} {} {}",result.faces[0],result.faces[2],result.substeps);
}

fn main() {
    for s in [Scheme::SemiImplicit, Scheme::Explicit] {
        for (label, l, r) in [
            ("dry", 0., 0.),
            ("thin", 0.005, 0.005),
            ("mixed", 0.005, 0.02),
            ("wet", 0.30, 0.30),
        ] {
            for mode in ["fixed", "coupled", "flux_at", "stage", "draw", "bank"] {
                for dt in [1., 30.] {
                    run(s, label, l, r, mode, dt);
                }
            }
            if label == "dry" || label == "thin" {
                run(s, label, l, r, "empty", 5.);
            }
        }
    }
}
