//! Follow a constant dissolved marker through the same openings as the coupled river.
mod ice;
mod saint_venant;
mod shallow2d;
use saint_venant::{Channel, Flooded, Forcing, Network, Section, Settings};
use shallow2d::{Breach, Grid, Scheme, Side};
const G: f64 = 9.81;
fn test(scheme: Scheme, ws_mode: bool, river: bool, shape: &str, forcing: &str, dt: f64) {
    let mut channels = vec![];
    if river {
        for up in 0..2 {
            channels.push(Channel {
                up,
                down: up + 1,
                length: 800.,
                manning: 0.028,
                sections: vec![Section::rectangular(-4., 60., 10.); 5],
                midpoints: vec![],
            });
        }
    }
    let node = usize::from(river);
    let h = match shape {
        "deep" => 2.,
        "dry" => -0.03,
        "bank" => -0.02,
        "thin" => 0.005,
        _ => 0.045,
    };
    let g = Grid {
        nx: 3,
        ny: 2,
        dx: 30.,
        scheme,
        bed: vec![Some(-h); 6],
        manning: vec![0.04; 6],
        kind: vec![None; 6],
        cover: vec![0.; 6],
        vegetation: vec![],
    };
    let mut b = Breach::open(node, vec![(0, Side::West), (3, Side::West)]);
    if shape == "bank" {
        b.crest = vec![0.10, 0.12];
    }
    let mut breaches = vec![b];
    if shape == "shared" {
        breaches.push(Breach::open(node, vec![(0, Side::South)]));
    }
    if shape == "opposite" {
        breaches.push(Breach::open(
            if river { 2 } else { 1 },
            vec![(2, Side::East), (5, Side::East)],
        ));
    }
    let nb = breaches.len();
    let nodes = if river { 3 } else { nb };
    if !river && shape == "shared" {
        return;
    }
    let net = Network::new(
        nodes,
        channels,
        vec![Box::new(Flooded {
            grid: g,
            breaches,
            wind: None,
        })],
    )
    .unwrap();
    let mut s = net.at_rest(0.0);
    let mut ws = net.workspace(&s);
    let mut f = Forcing::none(nodes);
    let (_, a) = net.flooded_areas()[0];
    let l = a.layout();
    let (mut held, mut passed) = a.cell_water(&s.elements[0], &l);
    let set = Settings {
        theta: if std::env::args().nth(1).as_deref() == Some("implicit") {
            1.
        } else {
            0.6
        },
        tolerance: 1e-10,
        max_iterations: 40,
    };
    let t = set.theta;
    let mut prev = 0.;
    let mut vol = net.volume(&s);
    let mut bad = 0;
    let mut worst = 0.0_f64;
    let mut total = 0.;
    let mut cell = 0.0_f64;
    let mut domain = 0.0_f64;
    let mut low = 1e9_f64;
    let mut high = 0.0_f64;
    let mut maxq = 0.0_f64;
    let mut plus = 0.;
    let mut minus = 0.;
    let mut iter = 0;
    let mut steps = 0;
    let period = if forcing == "tide" { 44700. } else { 3600. };
    let n = (period / dt).round() as i32;
    let mut peak = 0.0_f64;
    let mut at = 0;
    let mut sample = String::new();
    for i in 1..=n {
        let y = |j: f64| 0.24 * (j * std::f64::consts::TAU / n as f64).sin();
        f.stage[0] = Some(y(f64::from(i)));
        if nodes > 1 {
            f.stage[nodes - 1] = Some(y((f64::from(i) - 120. / dt).max(0.)));
        }
        let prior = s.elements[0][..nb].to_vec();
        let r = if ws_mode {
            net.step_fast(&mut s, &mut ws, dt, &f, &set, 0., 1)
        } else {
            net.step(&mut s, dt, &f, &set)
        };
        let Ok(k) = r else {
            break;
        };
        iter += k;
        steps += 1;
        let (new, p) = a.cell_water(&s.elements[0], &l);
        let mut dv = vec![0.; new.len()];
        let mut measured = vec![0.; nb];
        for (k, &(_, u, v)) in l.faces.iter().enumerate() {
            let d = p[k] - passed[k];
            dv[u] -= d;
            dv[v] += d;
        }
        for (k, &(_, b, c, sign)) in l.breach_faces.iter().enumerate() {
            let j = k + l.faces.len();
            let d = sign * (p[j] - passed[j]);
            measured[b] += d;
            dv[c] += d;
        }
        for j in 0..new.len() {
            cell = cell.max((new[j] - held[j] - dv[j]).abs());
            low = low.min(new[j]);
            assert!(new[j].is_finite());
        }
        let mut external = 0.;
        for b in 0..nb {
            let q = s.elements[0][b];
            let given = dt * (t * q + (1. - t) * prior[b]);
            let err = (given - measured[b]).abs();
            if err > 1e-7 {
                bad += 1;
            }
            if err > worst {
                worst = err;
                at = i;
            }
            total += err;
            plus += measured[b].max(0.);
            minus += (-measured[b]).max(0.);
            maxq = maxq.max(q.abs());
            if !river || a.breaches[b].node != node {
                external += given;
            }
        }
        if river {
            let q = s.q[0][0] - s.q[1][4];
            external += dt * (t * q + (1. - t) * prev);
            prev = q;
        }
        let v = net.volume(&s);
        domain = domain.max((v - vol - external).abs());
        vol = v;
        high = high.max(new.iter().sum());
        peak = peak.max(s.node_z[node]);
        if forcing == "pulse" && i % (n / 12) == 0 {
            use std::fmt::Write;
            write!(sample, " {:.12e}", new.iter().sum::<f64>()).unwrap();
        }
        held = new;
        passed = p;
    }
    let last: f64 = held.iter().sum();
    let path = if ws_mode { "workspace" } else { "standard" };
    let link = if river { "river" } else { "stage" };
    println!("{scheme:?} {path} {link} {shape} {forcing} {dt} {n} {steps} {iter} {bad} {worst:.12e} {at} {total:.12e} {cell:.12e} {domain:.12e} {low:.12e} {high:.12e} {last:.12e} {plus:.12e} {minus:.12e} {peak:.12e} {maxq:.12e}{sample}");
}
fn main() {
    println!("scheme path link bed wave dt planned steps iterations misses max_m3 step abs_m3 cell_m3 net_m3 min_m3 high_m3 end_m3 in_m3 out_m3 peak_m max_q sample_m3");
    let timing = std::env::args().nth(1).is_some();
    for g in [Scheme::SemiImplicit, Scheme::Explicit] {
        for fast in [false, true] {
            for river in [false, true] {
                for shape in [
                    "deep", "thin", "shallow", "dry", "shared", "opposite", "bank",
                ] {
                    for wave in ["tide", "pulse"] {
                        if timing && (fast || wave == "tide") {
                            continue;
                        }
                        for dt in [300., 60., 15., 5.] {
                            if !timing && dt < 60. {
                                continue;
                            }
                            test(g, fast, river, shape, wave, dt);
                        }
                    }
                }
            }
        }
    }
}
