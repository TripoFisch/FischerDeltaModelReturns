//! Unmodified Sturgeon transport in candidate passage topologies.
//! Input lines contain the channel ID, physical length and split point fraction.

use fdmr_compute::network::{NetRelease, NetworkTracer, Place, Topology, Via};
use fdmr_compute::Weathering;
use fdmr_format::{Encoding, Field, FieldFile};
use std::io::{self, BufRead};

fn model(
    mode: &str,
    span: f64,
    mid: f64,
    speed: f32,
    turn: bool,
    disp: f64,
    seed: u64,
) -> NetworkTracer {
    let lengths = match mode {
        "child" => vec![span * mid, span * (1. - mid)],
        "junction" | "endpoint" => vec![1., span, 1.],
        "parent" | "overwrite" => vec![span],
        _ => panic!("unknown"),
    };
    let n = lengths.len();
    let topo = Topology {
        up: (0..n).collect(),
        down: (1..=n).collect(),
        length: lengths,
        nodes: n + 1,
        sea: vec![],
        pools: 0,
        link_pool: vec![],
        link_node: vec![],
    };
    let mut t = NetworkTracer::new(topo, 0., seed, disp);
    let steps = 160;
    let mut flows = Vec::new();
    for i in 0..steps {
        let u = if turn && i > 5 { -speed } else { speed };
        flows.extend(vec![10. * u; n]);
    }
    let data = FieldFile {
        reach: "delta".into(),
        dims: 1,
        elements: n as u32,
        layers: 1,
        steps: steps as u32,
        t0: 0,
        step_s: 60,
        fields: [
            ("flow_up", flows.clone(), "m3/s"),
            ("flow_down", flows, "m3/s"),
            ("area", vec![10.; n * steps], "m2"),
        ]
        .into_iter()
        .map(|(tag, values, unit)| Field {
            name: tag.into(),
            unit: unit.into(),
            encoding: Encoding::F32,
            values,
        })
        .collect(),
    };
    let mut bytes = Vec::new();
    data.write_to(&mut bytes).unwrap();
    t.load_channels(&bytes).unwrap();
    match mode {
        "child" => t.set_cuts(&[(0, 0., false), (1, 1., true)]),
        "junction" => t.set_handoff(&[0, 2]),
        "endpoint" => t.set_cuts(&[(0, 1., false), (2, 0., true)]),
        "overwrite" => t.set_cuts(&[(0, 0., false), (0, 1., true)]),
        _ => {}
    }
    t
}

fn steady(mode: &str, span: f64, mid: f64, dt: f64, speed: f32, turn: bool) {
    let mut t = model(mode, span, mid, speed, turn, 0., 7);
    let from = usize::from(speed < 0.);
    let to = if turn { from } else { 1 - from };
    let chemistry = Weathering::default().released_at(-17.);
    if mode == "junction" {
        t.take_parcel(from + 1, 1., chemistry);
    } else {
        t.take_parcel_at_cut(from, 1., chemistry);
    }
    let expected = if turn { 660. } else { span / 0.5 };
    let mut now = 0.;
    let mut checked = 0.;
    let mut into = -1;
    let mut arrival = -1.;
    let mut count = 0;
    while now <= expected + dt * 3. {
        now += dt;
        t.step_to(now);
        for p in t.take_handed() {
            assert!(!p.bound && p.weathering.origin == Some(-17.));
            into = match p.via {
                Via::Cut(k) => k as i32,
                Via::Junction(j) => j as i32 - 1,
                _ => panic!("not a registered interface"),
            };
            checked += p.mass;
            arrival = p.t;
            count += 1;
        }
    }
    let b = t.balance();
    assert!((b.in_water + checked - 1.).abs() < 1e-9);
    assert!((b.handed_on - checked).abs() < 1e-9);
    let ok = into == to as i32 && (arrival - expected).abs() <= dt + 2. && count == 1;
    print!(
        " {mode} {dt} {speed} {turn} {expected} {arrival} {to} {into} {checked} {} {ok}",
        b.in_water
    );
}

fn diffusion(mode: &str, span: f64, mid: f64, seed: u64) {
    let mut t = model(mode, span, mid, 0., false, 2., seed);
    let n = 4096;
    let x = span * mid - 3.;
    let start = if mode == "junction" || mode == "endpoint" {
        1
    } else {
        0
    };
    t.add_release(NetRelease {
        at: Place::Channel(start, x),
        start: 0.,
        duration: 0.,
        mass: 1.,
        weathering: Weathering::default(),
        parcels: n,
    });
    print!(" {mode} {seed}");
    for now in [60., 600.] {
        t.step_to(now);
        let (ch, f) = t.parcels();
        assert_eq!(ch.len(), n);
        let past = ch
            .iter()
            .zip(f)
            .filter(|&(idx, pos)| {
                if mode == "child" {
                    *idx == 1
                } else {
                    assert_eq!(*idx as usize, start);
                    f64::from(pos) > mid
                }
            })
            .count();
        assert!((t.balance().in_water - 1.).abs() < 1e-9);
        print!(" {past}");
    }
}

fn main() {
    for input in io::stdin().lock().lines() {
        let params = input
            .unwrap()
            .split_whitespace()
            .map(|v| v.parse::<f64>().unwrap())
            .collect::<Vec<_>>();
        let (id, span, mid) = (params[0], params[1], params[2]);
        assert!(span >= 300. && mid > 0.3 && mid < 0.7);
        for mode in ["child", "junction", "endpoint", "overwrite"] {
            for dt in [60., 15.] {
                for speed in [-0.5, 0.5] {
                    for turn in [false, true] {
                        print!("travel {id} {span} {mid}");
                        steady(mode, span, mid, dt, speed, turn);
                        println!();
                    }
                }
            }
        }
        for mode in ["parent", "child", "junction", "endpoint"] {
            for seed in [91, 205, 356] {
                print!("mixed {id} {span} {mid}");
                diffusion(mode, span, mid, seed);
                println!();
            }
        }
    }
}
