//! Offline bench. Compile directly with rustc, outside the operational build.
#[allow(dead_code)]
#[path = "../../../crates/fdmr-math/src/shallow2d.rs"]
mod water;
use std::env;
use water::{Breach, Grid, Inflow, Scheme, Side};
const G: f64 = 9.81;
const TIMES: [f64; 15] = [
    0.04, 0.08, 0.12, 0.2, 0.3, 0.4, 0.6, 0.8, 1., 1.5, 2., 3., 4., 5., 6.,
];
const FLUME: f64 = 0.30;

struct Trial {
    scheme: Scheme,
    dx: f64,
    radius: f64,
    lanes: usize,
    north: bool,
    dt_factor: f64,
    delay: f64,
}

impl Trial {
    fn simulate(&self) {
        let Self {
            scheme,
            dx,
            radius,
            lanes,
            north,
            dt_factor,
            delay,
        } = *self;
        let n = (6. / dx).round() as usize;
        let (nx, ny) = if north { (lanes, n) } else { (n, lanes) };
        let size = nx * ny;
        let index = |i: usize, j: usize| if north { i * nx + j } else { j * nx + i };
        let x = |k: usize| (if north { k / nx } else { k % nx }) as f64 * dx + 0.5 * dx;
        let z: Vec<f64> = (0..size)
            .map(|k| (radius * radius - (x(k) - 2.52).powi(2)).max(0.).sqrt())
            .collect();
        let grid = Grid {
            nx,
            ny,
            dx,
            scheme,
            bed: z.iter().copied().map(Some).collect(),
            manning: vec![0.; size],
            kind: vec![None; size],
            cover: vec![0.; size],
            vegetation: vec![],
        };
        let mut rest = grid.at_rest(0.12);
        grid.advance(&mut rest, 0.15, &[], &[], (0., 0.));
        let rest_error = rest
            .eta
            .iter()
            .map(|a| (a - 0.12).abs())
            .chain(rest.u.iter().chain(&rest.v).map(|a| a.abs()))
            .fold(0., f64::max);
        assert!(rest_error < 1e-8, "still water");
        let mut w = grid.at_rest(0.);
        let area = dx * dx;
        let scale = FLUME / (lanes as f64 * dx);
        for (k, a) in w.eta.iter_mut().enumerate() {
            if x(k) < 1.52 {
                *a = 0.3;
            }
        }
        let mass = grid.volume(&w);
        let mut dye: Vec<f64> = (0..size)
            .map(|k| if x(k) < 0.76 { 0.3 * area } else { 0. })
            .collect();
        let init = dye.iter().sum::<f64>();
        assert!((mass * scale - 0.1368).abs() < 1e-10 && (2. * init - mass).abs() < 1e-10);
        let ports: Vec<_> = (0..lanes)
            .map(|j| {
                Breach::open(
                    j,
                    vec![(
                        index(n - 1, j),
                        if north { Side::North } else { Side::East },
                    )],
                )
            })
            .collect();
        let mut t = 0.;
        let (mut water_out, mut dye_out) = (0., 0.);
        let (mut budget, mut closure, mut local, mut low, mut overshoot, mut missed, mut asymmetry) =
            (0_f64, 0_f64, 0_f64, 0_f64, 0_f64, 0_f64, 0_f64);
        let mut steps = 0;
        let mut old = vec![0.; size];
        let mut conc = vec![0.; size];
        for at in TIMES {
            let target = (at - delay).max(0.);
            while target - t > 1e-9 {
                let speed = w.u.iter().chain(&w.v).map(|v| v.abs()).fold(0., f64::max);
                assert!(speed < 200. && steps < 100000);
                let mut depth = 0.01_f64;
                for k in 0..size {
                    let h = (w.eta[k] - z[k]).max(0.);
                    depth = depth.max(h);
                    old[k] = area * h;
                    conc[k] = if h > 0. { dye[k] / old[k] } else { 0. };
                }
                let wave = (G * depth).sqrt();
                let stable = match scheme {
                    Scheme::Explicit => 0.5 * dx / (wave + speed),
                    Scheme::SemiImplicit => (0.5 * dx / speed.max(1e-9)).min(5. * dx / wave),
                };
                let dt = (dt_factor * stable).min(target - t);
                let inflows: Vec<_> = (0..lanes)
                    .map(|j| {
                        let u = if north {
                            w.v[(n - 1) * nx + j]
                        } else {
                            w.u[j * (nx + 1) + n - 1]
                        };
                        Inflow::Flux(-u.max(0.) * old[index(n - 1, j)] / dx)
                    })
                    .collect();
                let step = grid.advance(&mut w, dt, &ports, &inflows, (0., 0.));
                assert_eq!(step.substeps, 1);
                let (u, v) = step.faces.split_at((nx + 1) * ny);
                for j in 0..lanes {
                    let f = if north {
                        v[n * nx + j]
                    } else {
                        u[j * (nx + 1) + n]
                    };
                    let Inflow::Flux(requested) = inflows[j] else {
                        unreachable!()
                    };
                    missed += (requested * dt + f).abs();
                    assert!(f >= 0. && (f + step.mean[j] * dt).abs() < 1e-12);
                    water_out += f;
                    dye_out += f * conc[index(n - 1, j)];
                }
                // Use the delivered face volumes exactly once and old donor concentrations.
                for j in 0..ny {
                    for i in 0..nx {
                        let c = j * nx + i;
                        let l = u[j * (nx + 1) + i];
                        let r = u[j * (nx + 1) + i + 1];
                        let b = v[c];
                        let a = v[c + nx];
                        let h = w.eta[c] - z[c];
                        assert!(h.is_finite() && h >= -1e-12);
                        low = low.min(h);
                        local = local.max((old[c] + l - r + b - a - h * area).abs());
                        dye[c] += l * conc[if l > 0. { c - 1 } else { c }]
                            - r * conc[if r < 0. { c + 1 } else { c }]
                            + b * conc[if b > 0. { c - nx } else { c }]
                            - a * conc[if a < 0. { c + nx } else { c }];
                        assert!(dye[c].is_finite() && dye[c] >= -1e-12);
                        if h >= 1e-7 {
                            let s = dye[c] / (h * area);
                            overshoot = overshoot.max(s - 1.).max(-s);
                        } else {
                            assert!(dye[c] <= h.max(0.) * area + 1e-12);
                        }
                    }
                }
                budget = budget.max((grid.volume(&w) + water_out - mass).abs());
                closure = closure.max((dye.iter().sum::<f64>() + dye_out - init).abs());
                t += dt;
                steps += 1;
            }
            let mut line = String::new();
            for i in 0..n {
                let level = w.eta[index(i, 0)];
                for j in 1..lanes {
                    asymmetry = asymmetry.max((w.eta[index(i, j)] - level).abs());
                }
                line.push_str(&format!(" {level:.15}"));
            }
            println!("{at}{line}");
        }
        assert!(budget * scale < 1e-8 && closure * scale < 1e-8 && overshoot < 1e-6);
        println!(
            "{steps} {} {} {} {} {} {low} {overshoot} {} {asymmetry} {rest_error}",
            water_out * scale,
            dye_out * scale,
            budget * scale,
            closure * scale,
            local * scale,
            missed * scale
        );
    }
}

fn main() {
    let a: Vec<String> = env::args().collect();
    let scheme = match a[1].as_str() {
        "explicit" => Scheme::Explicit,
        "implicit" => Scheme::SemiImplicit,
        _ => panic!(),
    };
    Trial {
        scheme,
        dx: a[2].parse().unwrap(),
        radius: a[3].parse().unwrap(),
        lanes: a[4].parse().unwrap(),
        north: a[5] == "north",
        dt_factor: a[6].parse().unwrap(),
        delay: a[7].parse().unwrap(),
    }
    .simulate();
}
