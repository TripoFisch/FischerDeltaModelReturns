//! The solver against cases with known answers: uniform flow (Manning's
//! normal depth), a backwater profile (the gradually varied flow equation,
//! integrated finely), a tidal standing wave in a closed channel (linear
//! theory), the water budget of a network with a pool, and a pool draining
//! through an opening (the orifice law, integrated exactly); and reaches
//! integrated at their middles as DSM2 integrates them (#143).

use super::*;
use std::f64::consts::PI;

const WIDTH: f64 = 50.0;
const N: f64 = 0.03;
const S0: f64 = 1e-4;
const LEN: f64 = 10_000.0;

/// A rectangular channel of `m` points falling at `S0` from bed 0 at its upstream end.
fn sloping(up: usize, down: usize, m: usize) -> Channel {
    let dx = LEN / (m - 1) as f64;
    Channel {
        up,
        down,
        length: LEN,
        manning: N,
        sections: (0..m)
            .map(|j| Section::rectangular(-S0 * dx * j as f64, WIDTH, 20.0))
            .collect(),
        midpoints: Vec::new(),
    }
}

/// Flow at depth `y` in the rectangular channel by Manning's formula.
fn manning_q(y: f64, slope: f64) -> f64 {
    let a = WIDTH * y;
    let r = a / (WIDTH + 2.0 * y);
    a * r.powf(2.0 / 3.0) * slope.sqrt() / N
}

/// Manning's normal depth for flow `q`, by bisection.
fn normal_depth(q: f64) -> f64 {
    let (mut lo, mut hi) = (1e-3, 20.0);
    for _ in 0..200 {
        let mid = f64::midpoint(lo, hi);
        if manning_q(mid, S0) < q {
            lo = mid;
        } else {
            hi = mid;
        }
    }
    f64::midpoint(lo, hi)
}

/// Run a sloping channel with flow `q` brought in upstream and the level
/// held at `stage` downstream until it is steady; the depths.
fn steady(q: f64, stage: f64, m: usize) -> Vec<f64> {
    let net = Network::new(2, vec![sloping(0, 1, m)], vec![]).unwrap();
    let mut s = net.at_rest(stage);
    let mut f = Forcing::none(2);
    f.inflow[0] = q;
    f.stage[1] = Some(stage);
    let set = Settings::default();
    for _ in 0..3 * 288 {
        net.step(&mut s, 300.0, &f, &set).unwrap();
    }
    let c = &net.channels()[0];
    (0..m).map(|j| s.z[0][j] - c.sections[j].bed()).collect()
}

#[test]
fn uniform_flow_settles_at_mannings_normal_depth() {
    let q = 100.0;
    let yn = normal_depth(q);
    let depths = steady(q, -S0 * LEN + yn, 21);
    for (j, y) in depths.iter().enumerate() {
        assert!(
            (y - yn).abs() < 1e-3,
            "point {j}: {y} against normal depth {yn}"
        );
    }
}

#[test]
fn a_backwater_profile_matches_the_gradually_varied_flow_equation() {
    // Held 1 m above normal depth at the downstream end: the M1 curve,
    // dy/dx = (S0 - Sf) / (1 - Fr²), integrated upstream by fourth-order
    // Runge-Kutta in 1 m steps.
    let q = 100.0;
    let yn = normal_depth(q);
    let m = 41;
    let depths = steady(q, -S0 * LEN + yn + 1.0, m);
    let slope = |y: f64| {
        let a = WIDTH * y;
        let p = WIDTH + 2.0 * y;
        let sf = q * q * N * N * p.powf(4.0 / 3.0) / a.powf(10.0 / 3.0);
        let fr2 = q * q * WIDTH / (G * a * a * a);
        (S0 - sf) / (1.0 - fr2)
    };
    let dx = LEN / (m - 1) as f64;
    let mut y = yn + 1.0;
    let mut x = LEN;
    let h = -1.0;
    for j in (0..m).rev() {
        let target = dx * j as f64;
        while x > target + 1e-9 {
            let k1 = slope(y);
            let k2 = slope(y + 0.5 * h * k1);
            let k3 = slope(y + 0.5 * h * k2);
            let k4 = slope(y + h * k3);
            y += h * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0;
            x += h;
        }
        assert!(
            (depths[j] - y).abs() < 0.01,
            "point {j}: {} against {y}",
            depths[j]
        );
    }
    // And it is a backwater: deeper than normal everywhere, rising downstream.
    assert!(depths.windows(2).all(|w| w[1] > w[0]) && depths[0] > yn);
}

#[test]
fn a_tide_in_a_closed_channel_stands_as_linear_theory_says() {
    // 80 km of 10 m deep water, closed at the far end, a 5 cm M2 tide at the
    // open end: the closed end's amplitude is a / cos(kL), k = w / sqrt(g h).
    let (len, depth, a) = (80_000.0, 10.0, 0.05);
    let m = 81;
    let c = Channel {
        up: 0,
        down: 1,
        length: len,
        manning: 0.005,
        sections: vec![Section::rectangular(-depth, 100.0, 30.0); m],
        midpoints: Vec::new(),
    };
    let net = Network::new(2, vec![c], vec![]).unwrap();
    let mut s = net.at_rest(0.0);
    let period = 12.42 * 3600.0;
    let w = 2.0 * PI / period;
    let dt = 300.0;
    let set = Settings {
        theta: 0.55,
        ..Settings::default()
    };
    let mut f = Forcing::none(2);
    // The closed end's tide at the forcing's own frequency, fitted over the
    // last 8 of 14 periods: the channel's free oscillation (near its quarter
    // wave, 9 h here, and barely damped) is a different frequency, so it
    // leaves the fit, where the range from high to low water would not.
    let (mut sc, mut ss, mut count) = (0.0, 0.0, 0.0);
    let steps = (14.0 * period / dt) as usize;
    let fit_from = steps - (8.0 * period / dt) as usize;
    for i in 1..=steps {
        let t = dt * i as f64;
        // Ramped in over a period, so the free oscillation is set going little.
        let ramp = 1.0 - (-t / period).exp();
        f.stage[0] = Some(a * ramp * (w * t).sin());
        net.step(&mut s, dt, &f, &set).unwrap();
        if i > fit_from {
            sc += s.node_z[1] * (w * t).cos();
            ss += s.node_z[1] * (w * t).sin();
            count += 1.0;
        }
    }
    let k = w / (G * depth).sqrt();
    let want = a / (k * len).cos();
    let got = 2.0 / count * sc.hypot(ss);
    assert!(
        (got - want).abs() < 0.05 * want,
        "closed-end amplitude {got} against {want}"
    );
}

/// A pool joined to node `node` through one opening.
fn pool(node: usize, area: f64, coef_in: f64, coef_out: f64) -> Box<dyn Element> {
    Box::new(Pool {
        basin: Basin::uniform(area),
        openings: vec![Opening::orifice(node, coef_in, coef_out)],
        inflow: None,
    })
}

#[test]
fn a_network_with_a_pool_keeps_its_water_budget() {
    // Two rivers join and flow to a tidal outlet; a pool hangs off the
    // junction. What came in less what left is what is held, to the solver's
    // tolerance, as the scheme counts it (flows weighted theta in time).
    let channels = vec![sloping(0, 2, 11), sloping(1, 2, 11), sloping(2, 3, 11)];
    let net = Network::new(4, channels, vec![pool(2, 2e6, 200.0, 200.0)]).unwrap();
    let mut s = net.at_rest(1.0);
    let set = Settings {
        theta: 0.6,
        tolerance: 1e-9,
        max_iterations: 40,
    };
    let dt = 300.0;
    let mut f = Forcing::none(4);
    f.inflow[0] = 50.0;
    f.inflow[1] = 30.0;
    let v0 = net.volume(&s);
    let (mut balance, mut prev_net) = (0.0, 0.0);
    let period = 12.42 * 3600.0;
    for i in 1..=576 {
        let t = dt * f64::from(i);
        f.stage[3] = Some(1.0 + 0.5 * (2.0 * PI * t / period).sin());
        net.step(&mut s, dt, &f, &set).unwrap();
        let outflow = s.q[2][10];
        let now_net = f.inflow[0] + f.inflow[1] - outflow;
        balance += dt * (set.theta * now_net + (1.0 - set.theta) * prev_net);
        prev_net = now_net;
    }
    let held = net.volume(&s) - v0;
    let through = dt * 576.0 * 80.0;
    assert!(
        (held - balance).abs() < 1e-6 * through,
        "held {held}, came in less went out {balance}"
    );
    // The pool rose and fell with the tide.
    assert!((s.elements[0][0] - 1.0).abs() > 1e-3);
}

#[test]
fn each_channels_water_changes_by_its_time_weighted_end_flows() {
    // What a transport model is handed (#120): over every step, each
    // channel's water changes by the flow in at its upstream end less out at
    // its downstream end, weighted theta in time, to the solver's tolerance.
    let channels = vec![sloping(0, 2, 11), sloping(1, 2, 6), sloping(2, 3, 11)];
    let net = Network::new(4, channels, vec![]).unwrap();
    let mut s = net.at_rest(1.0);
    let set = Settings {
        theta: 0.6,
        tolerance: 1e-9,
        max_iterations: 40,
    };
    let dt = 300.0;
    let mut f = Forcing::none(4);
    f.inflow[0] = 50.0;
    f.inflow[1] = 30.0;
    let period = 12.42 * 3600.0;
    for i in 1..=288 {
        let t = dt * f64::from(i);
        f.stage[3] = Some(1.0 + 0.5 * (2.0 * PI * t / period).sin());
        let (v_old, q_old) = (net.channel_volumes(&s), s.q.clone());
        net.step(&mut s, dt, &f, &set).unwrap();
        for (c, (v0, v1)) in v_old.iter().zip(net.channel_volumes(&s)).enumerate() {
            let m = s.q[c].len() - 1;
            let through = |q: &[f64]| q[0] - q[m];
            let want = dt * (set.theta * through(&s.q[c]) + (1.0 - set.theta) * through(&q_old[c]));
            assert!(
                (v1 - v0 - want).abs() < 1e-6 * v0.abs().max(1.0),
                "step {i}, channel {c}: held {} against {want}",
                v1 - v0
            );
        }
    }
}

#[test]
fn a_pool_drains_through_its_opening_as_the_orifice_law_says() {
    // dV/dt = -C sqrt(2 g dh), V = A dh: sqrt(dh) falls at C sqrt(2g) / (2A).
    let (area, coef) = (1e6, 50.0);
    let net = Network::new(1, vec![], vec![pool(0, area, coef, coef)]).unwrap();
    let mut s = net.at_rest(0.0);
    s.elements[0][0] = 1.0;
    let mut f = Forcing::none(1);
    f.stage[0] = Some(0.0);
    let set = Settings {
        theta: 0.5,
        tolerance: 1e-10,
        max_iterations: 40,
    };
    let dt = 5.0;
    for _ in 0..600 {
        net.step(&mut s, dt, &f, &set).unwrap();
    }
    let t = 600.0 * dt;
    let root = 1.0 - coef * (2.0 * G).sqrt() * t / (2.0 * area);
    let want = root * root;
    assert!(
        (s.elements[0][0] - want).abs() < 1e-3,
        "pool at {} against {want}",
        s.elements[0][0]
    );
}

#[test]
fn an_opening_that_passes_the_flood_more_easily_than_the_ebb_lifts_its_pool() {
    // Tidal rectification: equal openings leave the pool's mean level at the
    // tide's mean; an opening that lets water in more easily than out holds
    // the pool higher. The mechanism the flooded-island element rests on (#115).
    let mean_level = |coef_in: f64, coef_out: f64| {
        let net = Network::new(1, vec![], vec![pool(0, 1e6, coef_in, coef_out)]).unwrap();
        let mut s = net.at_rest(0.0);
        let mut f = Forcing::none(1);
        let set = Settings {
            theta: 0.5,
            tolerance: 1e-9,
            max_iterations: 40,
        };
        let period = 12.42 * 3600.0;
        let dt = 60.0;
        let steps = (6.0 * period / dt) as usize;
        let (mut sum, mut count) = (0.0, 0.0);
        for i in 1..=steps {
            let t = dt * i as f64;
            f.stage[0] = Some(0.5 * (2.0 * PI * t / period).sin());
            net.step(&mut s, dt, &f, &set).unwrap();
            if t > 5.0 * period {
                sum += s.elements[0][0];
                count += 1.0;
            }
        }
        sum / count
    };
    let even = mean_level(20.0, 20.0);
    let lopsided = mean_level(30.0, 15.0);
    assert!(even.abs() < 0.01, "equal openings: mean {even}");
    assert!(
        lopsided > even + 0.03,
        "lopsided openings: mean {lopsided} against {even}"
    );
}

#[test]
fn a_prescribed_opening_fills_its_pool_by_exactly_what_it_is_given() {
    // 5 m³/s into a 1e5 m² pool for 1000 s: 5 cm, less the first step's
    // share from before the flow began (storage weights flow by theta in
    // time, and the opening starts at no flow): 5 (1000 - 0.4 x 10) / 1e5.
    let pool = Pool {
        basin: Basin::uniform(1e5),
        openings: vec![Opening::prescribed(0, 0)],
        inflow: None,
    };
    let net = Network::new(1, vec![], vec![Box::new(pool)]).unwrap();
    let mut s = net.at_rest(0.0);
    let mut f = Forcing::none(1);
    f.stage[0] = Some(0.0);
    f.params = vec![vec![5.0]];
    for _ in 0..100 {
        net.step(&mut s, 10.0, &f, &Settings::default()).unwrap();
    }
    assert!(
        (s.elements[0][0] - 5.0 * (1000.0 - 0.4 * 10.0) / 1e5).abs() < 1e-9,
        "{}",
        s.elements[0][0]
    );
}

#[test]
fn a_link_carries_its_given_flow_between_two_channels() {
    // A tide-free pair of channels joined by a link carrying 10 m³/s: once
    // steady, both channels carry it.
    let channels = vec![sloping(0, 1, 11), sloping(2, 3, 11)];
    let link: Box<dyn Element> = Box::new(Link {
        from: 1,
        to: 2,
        param: 0,
    });
    let net = Network::new(4, channels, vec![link]).unwrap();
    let mut s = net.at_rest(2.0);
    let mut f = Forcing::none(4);
    f.stage[0] = Some(2.0);
    f.stage[3] = Some(2.0 - S0 * LEN);
    f.params = vec![vec![10.0]];
    for _ in 0..2 * 288 {
        net.step(&mut s, 300.0, &f, &Settings::default()).unwrap();
    }
    for (c, qs) in s.q.iter().enumerate() {
        for q in qs {
            assert!((q - 10.0).abs() < 1e-3, "channel {c}: {q}");
        }
    }
}

#[test]
fn a_pool_whose_opening_faces_the_current_stands_one_velocity_head_above_the_node() {
    // 100 m³/s runs down a channel straight into a pool's opening at its end
    // (and on, out at a held level). With no net flow into the pool once
    // steady, the orifice law's head is nothing: the pool stands above the
    // node by the arriving water's velocity head, u² / 2g, u = Q / A.
    let channel = sloping(0, 1, 11);
    let mut opening = Opening::orifice(1, 50.0, 50.0);
    opening.facing = vec![Facing {
        channel: 0,
        end: 1,
        cos: 1.0,
    }];
    let pool: Box<dyn Element> = Box::new(Pool {
        basin: Basin::uniform(1e5),
        openings: vec![opening],
        inflow: None,
    });
    let out = sloping(1, 2, 11);
    let net = Network::new(3, vec![channel, out], vec![pool]).unwrap();
    let stage = -2.0 * S0 * LEN + normal_depth(100.0);
    let mut s = net.at_rest(stage);
    let mut f = Forcing::none(3);
    f.inflow[0] = 100.0;
    f.stage[2] = Some(stage);
    for _ in 0..4 * 288 {
        net.step(&mut s, 300.0, &f, &Settings::default()).unwrap();
    }
    let c = &net.channels()[0];
    let area = c.sections[10].props(s.z[0][10]).area;
    let u = s.q[0][10] / area;
    let lift = s.elements[0][0] - s.node_z[1];
    assert!(
        (lift - u * u / (2.0 * G)).abs() < 1e-4,
        "pool {lift} m above the node; u²/2g = {}",
        u * u / (2.0 * G)
    );
    assert!(lift > 1e-3);
}

/// A square 2D basin of `n` x `n` cells of `dx` m, `depth` deep, with a
/// breach along its west side's middle cells, joined to `node`.
fn flooded(node: usize, n: usize, dx: f64, depth: f64, breach_cells: usize) -> Box<dyn Element> {
    use crate::shallow2d::{Breach, Grid, Scheme, Side};
    let grid = Grid {
        nx: n,
        ny: n,
        dx,
        bed: vec![Some(-depth); n * n],
        manning: vec![0.025; n * n],
        kind: vec![None; n * n],
        cover: vec![0.0; n * n],
        vegetation: Vec::new(),
        scheme: Scheme::default(),
    };
    let first = (n - breach_cells) / 2;
    let faces = (first..first + breach_cells)
        .map(|j| (j * n, Side::West))
        .collect();
    Box::new(Flooded {
        grid,
        breaches: vec![Breach::open(node, faces)],
        wind: None,
    })
}

#[test]
fn predicted_entry_into_a_dry_basin_matches_the_committed_volume() {
    let area = flooded(0, 3, 10.0, 0.0, 2);
    let mut own = area.at_rest(0.0);
    let old = own.clone();
    let dt = 1.0;
    area.predict(&mut own, &|_| 0.15, dt, &[]);
    // Hold the channel at the same stage used to predict the opening's mean flow.
    own[0] = own[1];
    let agreed = own[0] * dt;
    assert!(agreed > 0.0);
    area.advance(&mut own, &old, dt, 1.0, &[]);
    assert!((area.volume(&own) - agreed).abs() < 1e-10);
}

#[test]
fn a_network_with_a_flooded_basin_keeps_its_water_budget() {
    // A river and a tidal outlet, with a 2D basin hung off their junction:
    // what came in less what left is what is held, channels and basin.
    let channels = vec![sloping(0, 1, 11), sloping(1, 2, 11)];
    let net = Network::new(3, channels, vec![flooded(1, 20, 100.0, 3.0, 4)]).unwrap();
    let mut s = net.at_rest(2.0);
    let set = Settings {
        theta: 0.6,
        tolerance: 1e-9,
        max_iterations: 40,
    };
    let dt = 300.0;
    let mut f = Forcing::none(3);
    f.inflow[0] = 40.0;
    let v0 = net.volume(&s);
    let (mut balance, mut prev) = (0.0, 0.0);
    let period = 12.42 * 3600.0;
    for i in 1..=288 {
        let t = dt * f64::from(i);
        f.stage[2] = Some(2.0 + 0.3 * (2.0 * PI * t / period).sin());
        net.step(&mut s, dt, &f, &set).unwrap();
        let now = f.inflow[0] - s.q[1][10];
        balance += dt * (set.theta * now + (1.0 - set.theta) * prev);
        prev = now;
    }
    let held = net.volume(&s) - v0;
    assert!(
        (held - balance).abs() < 1e-6 * dt * 288.0 * 40.0,
        "held {held}, came in less went out {balance}"
    );
}

/// Ground beside a river (#125): `n` x `n` cells of 100 m, its ground at
/// 1.5 m, behind a bank 3 m high along its west side, joined to `node`.
fn floodplain(node: usize, n: usize) -> Box<dyn Element> {
    use crate::shallow2d::{Breach, Grid, Scheme, Side};
    let grid = Grid {
        nx: n,
        ny: n,
        dx: 100.0,
        bed: vec![Some(1.5); n * n],
        manning: vec![0.05; n * n],
        kind: vec![None; n * n],
        cover: vec![0.0; n * n],
        vegetation: Vec::new(),
        scheme: Scheme::default(),
    };
    let faces: Vec<_> = (0..n).map(|j| (j * n, Side::West)).collect();
    let crest = vec![3.0; n];
    Box::new(Flooded {
        grid,
        breaches: vec![Breach { node, faces, crest }],
        wind: None,
    })
}

/// A flood down two reaches to a fixed level: the downstream reach's
/// outflow at each step, and the water the ground holds at each step (zero
/// without ground).
fn flood_through(with_ground: bool) -> (Vec<f64>, Vec<f64>, f64, f64) {
    let channels = vec![sloping(0, 1, 11), sloping(1, 2, 11)];
    let elements = if with_ground {
        vec![floodplain(1, 15)]
    } else {
        vec![]
    };
    let net = Network::new(3, channels, elements).unwrap();
    let mut s = net.at_rest(2.0);
    let set = Settings {
        theta: 0.6,
        tolerance: 1e-9,
        max_iterations: 40,
    };
    let dt = 300.0;
    let mut f = Forcing::none(3);
    f.stage[2] = Some(2.0);
    let v0 = net.volume(&s);
    let (mut balance, mut prev) = (0.0, 0.0);
    let (mut out, mut ground) = (Vec::new(), Vec::new());
    for i in 1..=576 {
        // 40 m³/s, rising to 400 over a day and falling back over the next.
        let t = dt * f64::from(i) / 86_400.0;
        f.inflow[0] = 40.0 + 360.0 * (PI * t.min(2.0) / 2.0).sin().powi(2);
        net.step(&mut s, dt, &f, &set).unwrap();
        let now = f.inflow[0] - s.q[1][10];
        balance += dt * (set.theta * now + (1.0 - set.theta) * prev);
        prev = now;
        out.push(s.q[1][10]);
        ground.push(if with_ground {
            net.element_summary(&s)[1]
        } else {
            0.0
        });
    }
    (out, ground, net.volume(&s) - v0, balance)
}

#[test]
fn a_river_over_its_bank_floods_the_ground_and_the_flood_downstream_is_lower() {
    let (out, ground, held, balance) = flood_through(true);
    let (bare, _, _, _) = flood_through(false);
    // Below the bank, nothing goes onto the ground.
    assert!(ground[..12].iter().all(|v| v.abs() < f64::EPSILON));
    let most = ground.iter().copied().fold(0.0, f64::max);
    assert!(most > 1e6, "the ground took {most} m³");
    // What came in less what left is what the channels and the ground hold.
    assert!(
        (held - balance).abs() < 1e-6 * 300.0 * 576.0 * 400.0,
        "held {held}, came in less went out {balance}"
    );
    let peak = |q: &[f64]| q.iter().copied().fold(f64::MIN, f64::max);
    assert!(
        peak(&out) < peak(&bare) - 5.0,
        "the flood's peak downstream {} with the ground, {} without",
        peak(&out),
        peak(&bare)
    );
}

#[test]
fn a_basin_behind_a_wide_breach_follows_a_slow_tide() {
    // A deep basin, 1 km square, open along most of one side, on a node whose
    // level rises and falls 0.5 m over 12.42 h: its water stays within about
    // half a step's change of the node's level (the join is first-order in
    // time: 2 cm a step at most here, so a lag of 1 cm, 2.5 minutes).
    let net = Network::new(1, vec![], vec![flooded(0, 10, 100.0, 5.0, 8)]).unwrap();
    let mut s = net.at_rest(0.0);
    let mut f = Forcing::none(1);
    let period = 12.42 * 3600.0;
    let dt = 300.0;
    let mut worst: f64 = 0.0;
    for i in 1..=300 {
        let t = dt * f64::from(i);
        let level = 0.5 * (2.0 * PI * t / period).sin();
        f.stage[0] = Some(level);
        net.step(&mut s, dt, &f, &Settings::default()).unwrap();
        let k = 1; // one breach
        let eta = &s.elements[0][5 * k..5 * k + 100];
        let mean = eta.iter().sum::<f64>() / 100.0;
        if i > 50 {
            worst = worst.max((mean - level).abs());
        }
    }
    assert!(worst < 0.015, "basin off the tide by {worst} m");
}

#[test]
fn a_step_taken_in_parts_matches_its_halves_and_a_whole_step_that_works() {
    // A tide in a closed channel: where a whole step converges, the adaptive
    // step is that step; taken as two halves by hand with the forcing drawn
    // between, it matches step_adaptive forced to split (one more failure
    // than the whole step allows: no iterations).
    let c = Channel {
        up: 0,
        down: 1,
        length: 20_000.0,
        manning: 0.02,
        sections: vec![Section::rectangular(-8.0, 100.0, 30.0); 21],
        midpoints: Vec::new(),
    };
    let net = Network::new(2, vec![c], vec![]).unwrap();
    let set = Settings::default();
    let (mut a, mut b) = (net.at_rest(0.0), net.at_rest(0.0));
    let mut before = Forcing::none(2);
    before.stage[0] = Some(0.0);
    let mut after = Forcing::none(2);
    after.stage[0] = Some(0.3);
    assert_eq!(
        net.step_adaptive(&mut a, 600.0, &before, &after, &set, 3)
            .unwrap(),
        1
    );
    net.step(&mut b, 600.0, &after, &set).unwrap();
    assert_eq!(a.node_z, b.node_z);
    // Forced to split: a step allowed no iterations fails, so it halves.
    let none = Settings {
        max_iterations: 0,
        ..set
    };
    let mut c2 = net.at_rest(0.0);
    let err = net
        .step_adaptive(&mut c2, 600.0, &before, &after, &none, 2)
        .unwrap_err();
    assert!(matches!(err, StepError::NoConvergence { .. }));
    assert!(err.to_string().contains("largest at"));
    let mid = Forcing::between(&before, &after, 0.5);
    assert_eq!(mid.stage[0], Some(0.15));
}

// Gates: DSM2's device laws (hydrolib/gate_calc.f90, ref:dsm2).

fn weir(width: f64, base: f64, height: f64) -> Device {
    Device {
        shape: Shape::Weir,
        width,
        base,
        height,
        count: 2.0,
        coef: [0.8, 0.6],
        op: [1.0, 1.0],
    }
}

fn pipe(radius: f64, invert: f64) -> Device {
    Device {
        shape: Shape::Pipe,
        width: radius,
        base: invert,
        height: 0.0,
        count: 3.0,
        coef: [0.5, 0.5],
        op: [1.0, 0.5],
    }
}

#[test]
fn a_weir_passes_its_law_in_free_fall_drowned_and_under_its_gate() {
    let c = |coef: f64| coef * 2.0 * (2.0 * G).sqrt();
    let w = weir(10.0, 0.0, 1.5);
    // Free fall: the low side below the crest, head the depth over it.
    let free = c(0.8) * 10.0 * 1.0 * 1.0;
    assert!((w.flow(1.0, -1.0) - free).abs() < 1e-12);
    // Drowned: head the levels' difference, area still the high side's depth.
    let drowned = c(0.8) * 10.0 * 1.0 * 0.5_f64.sqrt();
    assert!((w.flow(1.0, 0.5) - drowned).abs() < 1e-12);
    // Back the other way, with the other coefficient.
    assert!((w.flow(0.5, 1.0) + c(0.6) * 10.0 * 0.5_f64.sqrt()).abs() < 1e-12);
    // Above its gate's height the area stops growing.
    let under = c(0.8) * 10.0 * 1.5 * 1.0;
    assert!((w.flow(3.0, 2.0) - under).abs() < 1e-12);
    // Dry, or shut one way.
    assert!(w.flow(-0.5, -1.0).abs() < 1e-300);
    let mut one_way = w;
    one_way.op = [1.0, 0.0];
    assert!(one_way.flow(0.0, 1.0).abs() < 1e-300);
    assert!(one_way.flow(1.0, 0.0) > 0.0);
}

#[test]
fn a_pipe_runs_half_full_and_full_by_the_circle_it_is() {
    let p = pipe(0.5, -1.0);
    let c = 0.5 * 3.0 * (2.0 * G).sqrt();
    // Half full, free fall: area half the circle, head its depth.
    let half = c * PI * 0.25 / 2.0 * 0.5_f64.sqrt();
    assert!((p.flow(-0.5, -2.0) - half).abs() < 1e-9);
    // Full and drowned: the whole circle, the levels' difference.
    let full = c * PI * 0.25 * 0.3_f64.sqrt();
    assert!((p.flow(1.0, 0.7) - full).abs() < 1e-9);
    // Back the other way at half its opening.
    assert!((p.flow(0.7, 1.0) + 0.5 * full).abs() < 1e-9);
}

#[test]
fn the_device_laws_slopes_are_their_derivatives() {
    // Every regime: free and drowned, both ways, below and above a gate's
    // height, a pipe part full and full.
    let devices = [weir(10.0, 0.0, 1.5), pipe(0.5, -1.0)];
    let levels = [
        (1.0, -1.3),
        (1.0, 0.5),
        (0.5, 1.0),
        (3.0, 2.0),
        (-0.5, -0.8),
        (-0.8, -0.2),
        (2.0, 1.2),
    ];
    let h = 1e-6;
    for d in devices {
        for (zf, zt) in levels {
            let l = d.law(zf, zt);
            let df = (d.law(zf + h, zt).qq - d.law(zf - h, zt).qq) / (2.0 * h);
            let dt = (d.law(zf, zt + h).qq - d.law(zf, zt - h).qq) / (2.0 * h);
            let scale = 1.0 + l.d_from.abs() + l.d_to.abs();
            assert!(
                (l.d_from - df).abs() < 1e-5 * scale,
                "{d:?} at {zf}, {zt}: {} against {df}",
                l.d_from
            );
            assert!(
                (l.d_to - dt).abs() < 1e-5 * scale,
                "{d:?} at {zf}, {zt}: {} against {dt}",
                l.d_to
            );
        }
    }
}

#[test]
fn a_gate_between_two_held_levels_carries_its_devices_flows() {
    let structure = Structure {
        devices: vec![weir(10.0, 0.0, 9999.0), pipe(0.5, -1.0)],
        settings: None,
    };
    let gate: Box<dyn Element> = Box::new(Gate {
        from: 0,
        to: 1,
        structure: structure.clone(),
    });
    let net = Network::new(2, vec![], vec![gate]).unwrap();
    let mut s = net.at_rest(0.0);
    let mut f = Forcing::none(2);
    f.stage = vec![Some(1.0), Some(0.2)];
    net.step(&mut s, 300.0, &f, &Settings::default()).unwrap();
    let want = structure.devices[0].flow(1.0, 0.2) + structure.devices[1].flow(1.0, 0.2);
    assert!(
        (s.elements[0][0] - want).abs() < 1e-6 * want,
        "{} against {want}",
        s.elements[0][0]
    );
}

#[test]
fn a_wide_gate_opened_from_no_flow_settles_in_a_few_iterations() {
    // Five 60 m gates opened with 1 m of head already across them
    // (thousands of m³/s), as when a forebay's gates reopen: from no flow,
    // Newton's method must not leap far past the law.
    let mut w = weir(60.0, -4.0, 9999.0);
    w.count = 5.0;
    let gate: Box<dyn Element> = Box::new(Gate {
        from: 0,
        to: 1,
        structure: Structure {
            devices: vec![w],
            settings: None,
        },
    });
    let net = Network::new(2, vec![], vec![gate]).unwrap();
    let mut s = net.at_rest(0.0);
    s.node_z = vec![1.0, 0.0];
    let mut f = Forcing::none(2);
    f.stage = vec![Some(1.0), Some(0.0)];
    let iterations = net.step(&mut s, 300.0, &f, &Settings::default()).unwrap();
    assert!(iterations <= 8, "{iterations} iterations");
    assert!((s.elements[0][0] - w.flow(1.0, 0.0)).abs() < 1e-6 * w.flow(1.0, 0.0));
}

#[test]
fn a_gates_settings_come_from_its_parameters_and_taken_out_it_joins_its_nodes_at_one_level() {
    // A river of 20 m³/s runs through a gate at node 1 into a channel held
    // downstream. Shut both ways, the gate passes nothing; taken out, nodes
    // 1 and 2 stand at one level and the gate carries the river.
    let channels = vec![sloping(0, 1, 11), sloping(2, 3, 11)];
    let w = weir(30.0, -5.0, 9999.0);
    let gate: Box<dyn Element> = Box::new(Gate {
        from: 1,
        to: 2,
        structure: Structure {
            devices: vec![w],
            settings: Some(0),
        },
    });
    let net = Network::new(4, channels, vec![gate]).unwrap();
    let mut s = net.at_rest(2.0);
    let mut f = Forcing::none(4);
    f.inflow[0] = 20.0;
    f.stage[3] = Some(2.0 - S0 * LEN);
    let mut shut = w;
    shut.op = [0.0, 0.0];
    f.params = vec![std::iter::once(1.0).chain(shut.settings()).collect()];
    for _ in 0..12 {
        net.step(&mut s, 300.0, &f, &Settings::default()).unwrap();
    }
    assert!(
        s.elements[0][0].abs() < 1e-9,
        "shut, it passed {}",
        s.elements[0][0]
    );
    f.params[0][0] = 0.0;
    for _ in 0..3 * 288 {
        net.step(&mut s, 300.0, &f, &Settings::default()).unwrap();
    }
    assert!((s.node_z[1] - s.node_z[2]).abs() < 1e-9);
    assert!(
        (s.elements[0][0] - 20.0).abs() < 1e-3,
        "{}",
        s.elements[0][0]
    );
}

#[test]
fn a_pool_drains_through_its_gate_by_the_devices_law_and_keeps_its_water() {
    // A 1e6 m² pool 1 m above a held node, draining through a weir: at every
    // step the device's flow is its law at the step's levels, the opening
    // carries it into the node, and the basin loses what flowed out
    // (weighted in time as the scheme weights it).
    let w = weir(5.0, -2.0, 9999.0);
    let pool: Box<dyn Element> = Box::new(Pool {
        basin: Basin::uniform(1e6),
        openings: vec![Opening::gated(
            0,
            Structure {
                devices: vec![w],
                settings: None,
            },
        )],
        inflow: None,
    });
    let net = Network::new(1, vec![], vec![pool]).unwrap();
    let mut s = net.at_rest(0.0);
    s.elements[0][0] = 1.0;
    let mut f = Forcing::none(1);
    f.stage[0] = Some(0.0);
    let set = Settings {
        theta: 0.6,
        tolerance: 1e-10,
        max_iterations: 30,
    };
    let (mut lost, mut q_old) = (0.0, 0.0);
    for _ in 0..200 {
        net.step(&mut s, 60.0, &f, &set).unwrap();
        let (zp, q_in, q_dev) = (s.elements[0][0], s.elements[0][1], s.elements[0][2]);
        assert!((q_in + q_dev).abs() < 1e-9);
        assert!(
            (q_dev - w.flow(zp, 0.0)).abs() < 1e-6 * (1.0 + q_dev.abs()),
            "{q_dev} against {}",
            w.flow(zp, 0.0)
        );
        lost += 60.0 * (0.6 * q_dev + 0.4 * q_old);
        q_old = q_dev;
    }
    let level = s.elements[0][0];
    assert!(level > 0.0 && level < 1.0);
    assert!(((1.0 - level) * 1e6 - lost).abs() < 1e-6 * lost);
}

/// `c` with a rectangular section `width` wide at the middle of each reach,
/// its bed midway between the reach's ends' (DSM2's virtual section between
/// two computational points, #143).
fn with_middles(mut c: Channel, width: f64) -> Channel {
    c.midpoints = c
        .sections
        .windows(2)
        .map(|w| Section::rectangular(f64::midpoint(w[0].bed(), w[1].bed()), width, 20.0))
        .collect();
    c
}

#[test]
fn a_middle_section_for_every_reach_or_none() {
    let mut c = sloping(0, 1, 5);
    c.midpoints = vec![Section::rectangular(0.0, WIDTH, 20.0); 3];
    assert!(Network::new(2, vec![c], vec![]).is_err());
    assert!(Network::new(2, vec![with_middles(sloping(0, 1, 5), 30.0)], vec![]).is_ok());
}

#[test]
fn a_steady_reach_balances_fourpts_three_point_momentum() {
    // One reach of 10 km, its middle section narrower than its ends (30 m
    // against 50), steady flow from upstream to a held level. Each reach's
    // momentum is then FOURPT's, integrated at three points: a quarter at
    // each end, a half at the middle with the ends' mean level and flow
    // (DSM2's hydrolib/floweq1d.f90). Worked here from the rectangle's own
    // area and perimeter.
    let q = 100.0;
    let stage = -S0 * LEN + 3.0;
    let run = |c: Channel| {
        let net = Network::new(2, vec![c], vec![]).unwrap();
        let mut s = net.at_rest(stage);
        let mut f = Forcing::none(2);
        f.inflow[0] = q;
        f.stage[1] = Some(stage);
        let set = Settings {
            tolerance: 1e-10,
            ..Settings::default()
        };
        for _ in 0..3 * 288 {
            net.step(&mut s, 300.0, &f, &set).unwrap();
        }
        s
    };
    let s = run(with_middles(sloping(0, 1, 2), 30.0));
    let (za, zb) = (s.z[0][0], s.z[0][1]);
    assert!((s.q[0][0] - q).abs() < 1e-6 && (s.q[0][1] - q).abs() < 1e-6);
    let rect = |bed: f64, w: f64, z: f64| {
        let a = w * (z - bed);
        let p = w + 2.0 * (z - bed);
        (
            a,
            a * q * q / (a.powf(5.0 / 3.0) * p.powf(-2.0 / 3.0) / N).powi(2),
        )
    };
    let (aa, fa) = rect(0.0, WIDTH, za);
    let (ab, fb) = rect(-S0 * LEN, WIDTH, zb);
    let (am, fm) = rect(-S0 * LEN / 2.0, 30.0, f64::midpoint(za, zb));
    let area = 0.25 * (aa + ab) + 0.5 * am;
    let gradient = G * area * (zb - za) / LEN;
    let rest = (q * q / ab - q * q / aa) / LEN + G * (0.25 * (fa + fb) + 0.5 * fm);
    assert!(
        (gradient + rest).abs() < 1e-6 * gradient.abs(),
        "level's slope {gradient} against advection and friction {rest}"
    );
    // The narrow middle holds the water back: the level falls more over the
    // reach than with the ends' sections alone.
    let plain = run(sloping(0, 1, 2));
    assert!(za - zb > 1.2 * (plain.z[0][0] - plain.z[0][1]));
}

/// A tidal network of three channels, each reach given a middle section
/// `widths` wide (or none): stepped a day, checking each channel's water
/// against its time-weighted end flows at every step. The most Newton
/// iterations any step after the first took.
fn tidal_three(widths: Option<[f64; 3]>) -> usize {
    let plain = [sloping(0, 2, 6), sloping(1, 2, 3), sloping(2, 3, 6)];
    let channels = plain
        .into_iter()
        .enumerate()
        .map(|(k, c)| match widths {
            Some(w) => with_middles(c, w[k]),
            None => c,
        })
        .collect();
    let net = Network::new(4, channels, vec![]).unwrap();
    let mut s = net.at_rest(1.0);
    let set = Settings {
        theta: 0.6,
        tolerance: 1e-9,
        max_iterations: 40,
    };
    let dt = 300.0;
    let mut f = Forcing::none(4);
    f.inflow[0] = 50.0;
    f.inflow[1] = 30.0;
    let period = 12.42 * 3600.0;
    let mut most = 0;
    for i in 1..=288 {
        let t = dt * f64::from(i);
        f.stage[3] = Some(1.0 + 0.5 * (2.0 * PI * t / period).sin());
        let (v_old, q_old) = (net.channel_volumes(&s), s.q.clone());
        let iterations = net.step(&mut s, dt, &f, &set).unwrap();
        if i > 1 {
            most = most.max(iterations);
        }
        for (c, (v0, v1)) in v_old.iter().zip(net.channel_volumes(&s)).enumerate() {
            let m = s.q[c].len() - 1;
            let through = |q: &[f64]| q[0] - q[m];
            let want = dt * (set.theta * through(&s.q[c]) + (1.0 - set.theta) * through(&q_old[c]));
            assert!(
                (v1 - v0 - want).abs() < 1e-6 * v0.abs().max(1.0),
                "step {i}, channel {c}: held {} against {want}",
                v1 - v0
            );
        }
    }
    most
}

#[test]
fn with_middle_sections_each_channels_water_changes_by_its_time_weighted_end_flows() {
    // As without them: the water a channel holds is counted by the same
    // quadrature as its continuity (a quarter of each end's area, half the
    // middle's at the mean level), so over every step it changes by its end
    // flows weighted theta in time. And Newton settles in as few iterations
    // as without them, as it does when the middles' slopes are exact.
    let with = tidal_three(Some([30.0, 80.0, 40.0]));
    let without = tidal_three(None);
    assert!(
        with <= without,
        "Newton took {with} iterations, {without} without middles"
    );
}

#[test]
fn ground_in_a_network_records_each_cells_water_and_what_its_faces_passed() {
    // #174: a river over its bank, as `flood_through`. Each step, each of the
    // ground's cells changes by exactly what its faces passed, and its bank's
    // faces pass what the network gave the ground over the step.
    let channels = vec![sloping(0, 1, 11), sloping(1, 2, 11)];
    let net = Network::new(3, channels, vec![floodplain(1, 15)]).unwrap();
    let mut s = net.at_rest(2.0);
    let set = Settings {
        theta: 0.6,
        tolerance: 1e-9,
        max_iterations: 40,
    };
    let dt = 300.0;
    let mut f = Forcing::none(3);
    f.stage[2] = Some(2.0);
    let (e, area) = net.flooded_areas()[0];
    let layout = area.layout();
    assert_eq!(layout.cells.len(), 225);
    assert_eq!(layout.faces.len(), 2 * 15 * 14);
    assert_eq!(layout.breach_faces.len(), 15);
    let (mut held, mut passed) = area.cell_water(&s.elements[e], &layout);
    let mut wet = 0;
    for i in 1..=288 {
        let t = dt * f64::from(i) / 86_400.0;
        f.inflow[0] = 40.0 + 360.0 * (PI * t).sin().powi(2);
        let old = s.elements[e][0];
        net.step(&mut s, dt, &f, &set).unwrap();
        let (h1, p1) = area.cell_water(&s.elements[e], &layout);
        let d: Vec<f64> = p1.iter().zip(&passed).map(|(a, b)| a - b).collect();
        let mut net_in = vec![0.0; layout.cells.len()];
        for (k, &(_, a, b)) in layout.faces.iter().enumerate() {
            net_in[a] -= d[k];
            net_in[b] += d[k];
        }
        let nf = layout.faces.len();
        let mut bank = 0.0;
        for (k, &(_, _, c, into)) in layout.breach_faces.iter().enumerate() {
            net_in[c] += into * d[nf + k];
            bank += into * d[nf + k];
        }
        for (c, n) in net_in.iter().enumerate() {
            assert!((h1[c] - held[c] - n).abs() < 1e-6, "step {i}, cell {c}");
        }
        let given = dt * (set.theta * s.elements[e][0] + (1.0 - set.theta) * old);
        assert!(
            (bank - given).abs() < 1e-6 * given.abs().max(1.0),
            "step {i}: {bank} against {given}"
        );
        wet += usize::from(bank.abs() > 1.0);
        (held, passed) = (h1, p1);
    }
    assert!(wet > 50, "the bank passed water in {wet} steps");
}

/// A shallow floodplain can empty before the end of a long falling
/// step. Both the river and a second, deeper basin must see exactly
/// the water that crossed the banks, even when Newton has to resume.
#[test]
fn a_drying_basin_only_returns_the_water_it_delivers() {
    for fast in [false, true] {
        let channels = (0..2)
            .map(|up| Channel {
                up,
                down: up + 1,
                length: 800.0,
                manning: 0.028,
                sections: vec![Section::rectangular(-4.0, 60.0, 10.0); 5],
                midpoints: Vec::new(),
            })
            .collect();
        let net = Network::new(
            3,
            channels,
            vec![flooded(1, 2, 30.0, 0.005, 2), flooded(1, 2, 30.0, 2.0, 2)],
        )
        .unwrap();
        let mut s = net.at_rest(0.0);
        let mut ws = net.workspace(&s);
        let set = Settings {
            tolerance: 1e-10,
            max_iterations: 40,
            ..Settings::default()
        };
        let mut f = Forcing::none(3);
        let dt = 300.0;
        let weighted = |old: f64, new: f64| dt * ((1.0 - set.theta) * old + set.theta * new);
        let tide = |j: f64| 0.24 * (PI * j / 6.0).sin();
        let through = |s: &State| s.q[0][0] - s.q[1][4];
        let mut drained = false;
        for i in 1..=12 {
            let old = s.clone();
            f.stage[0] = Some(tide(f64::from(i)));
            f.stage[2] = Some(tide(f64::from(i) - 0.4));
            if fast {
                net.step_fast(&mut s, &mut ws, dt, &f, &set, 0.0, 1)
                    .unwrap();
            } else {
                net.step(&mut s, dt, &f, &set).unwrap();
            }
            for (e, area) in net.flooded_areas() {
                let expected = weighted(old.elements[e][0], s.elements[e][0]);
                let held = area.volume(&s.elements[e]) - area.volume(&old.elements[e]);
                let layout = area.layout();
                let passed = |x: &State| {
                    area.cell_water(&x.elements[e], &layout).1[layout.faces.len()..]
                        .iter()
                        .sum::<f64>()
                };
                let moved = passed(&s) - passed(&old); // Both openings face west.
                assert!((held - moved).abs() < 1e-7);
                assert!(
                    (held - expected).abs() < 1e-7,
                    "step {i} basin {e} stored {held}, river gave {expected}"
                );
                drained |= e == 0 && held < -10.0;
            }
            let change = net.volume(&s) - net.volume(&old);
            assert!((change - weighted(through(&old), through(&s))).abs() < 1e-6);
        }
        assert!(drained);
    }
}
