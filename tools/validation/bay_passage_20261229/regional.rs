//! Deterministic two-interface test of the unchanged regional tracer.
//! All mesh coordinates and depths match the serialized working grid.

use fdmr_compute::mesh::{MeshTopology, MeshTracer};
use fdmr_compute::network::{NetworkTracer, Topology};
use fdmr_compute::region::{Entry, Region};
use fdmr_compute::Weathering;
use fdmr_format::{Encoding, Field, FieldFile};
use std::cell::RefCell;
use std::io::{self, Read};
use std::rc::Rc;

const STEPS: usize = 25;
const DELTA: f64 = 300.;
const END: f64 = DELTA * ((STEPS - 1) as f64);
const U: f64 = 0.5;
const ID: u32 = 7;

struct Aperture {
    post: usize,
    outward: [f64; 2],
    area: f64,
    setback: f64,
    cell: usize,
}

struct Link {
    id: usize,
    span: f64,
    ends: [Aperture; 2],
}

struct Grid {
    x: Vec<f64>,
    y: Vec<f64>,
    depth: Vec<f64>,
    tri: Vec<[usize; 3]>,
    open: Vec<(usize, usize)>,
    join: Vec<(usize, usize, u32)>,
    posts: Vec<(f64, f64)>,
}

#[derive(Clone, Copy)]
struct Test {
    start: usize,
    back: bool,
    turn: bool,
    dt: f64,
    mode: &'static str,
}

fn file(name: &str, dim: u8, n: usize, rows: Vec<(&str, &str, Vec<f32>)>) -> Vec<u8> {
    let body = FieldFile {
        reach: name.into(),
        dims: dim,
        elements: n as u32,
        layers: 1,
        steps: STEPS as u32,
        t0: 0,
        step_s: DELTA as u32,
        fields: rows
            .into_iter()
            .map(|(label, unit, values)| Field {
                name: label.into(),
                unit: unit.into(),
                encoding: Encoding::F32,
                values,
            })
            .collect(),
    };
    let mut bytes = vec![];
    body.write_to(&mut bytes).unwrap();
    bytes
}

fn distance(a: (f64, f64), b: (f64, f64)) -> f64 {
    (a.0 - b.0).hypot(a.1 - b.1)
}

impl Test {
    fn time(&self, elapsed: f64) -> f64 {
        if self.back {
            END - elapsed
        } else {
            elapsed
        }
    }
    fn factors(&self) -> Vec<f64> {
        (0..STEPS)
            .map(|j| {
                let elapsed = self.time(j as f64 * DELTA);
                let dir = if self.back { -1. } else { 1. };
                if self.turn {
                    dir * ((600. - elapsed) / 300.).clamp(-1., 1.)
                } else {
                    dir
                }
            })
            .collect()
    }
    fn branch(&self, passage: &Link, through: f64) -> NetworkTracer {
        let topology = Topology {
            up: vec![0, 1, 2],
            down: vec![1, 2, 3],
            length: vec![1., passage.span, 1.],
            nodes: 4,
            sea: vec![],
            pools: 0,
            link_pool: vec![],
            link_node: vec![],
        };
        let mut net = NetworkTracer::new(topology, self.time(0.), 19, 0.);
        let q = if self.start == 0 { through } else { -through };
        let flow: Vec<f32> = self
            .factors()
            .into_iter()
            .flat_map(|sign| [(sign * q) as f32; 3])
            .collect();
        let data = file(
            "delta",
            1,
            3,
            vec![
                ("flow_up", "m3/s", flow.clone()),
                ("flow_down", "m3/s", flow),
                ("area", "m2", vec![(through / U) as f32; 3 * STEPS]),
            ],
        );
        net.load_channels(&data).unwrap();
        if self.mode == "junction" {
            net.set_handoff(&[0, 2]);
        } else {
            net.set_cuts(&[(0, 1., false), (2, 0., true)]);
        }
        net
    }
    fn bay(&self, g: &Grid, passage: &Link, through: f64) -> MeshTracer {
        let n = g.x.len();
        let mut topo = MeshTopology {
            x: g.x.clone(),
            y: g.y.clone(),
            depth: g.depth.clone(),
            tri: g.tri.clone(),
            open: g.open.clone(),
            handoff: g.join.clone(),
        };
        if self.mode == "closed" {
            topo.handoff.truncate(g.join.len() - 6);
        }
        let mut mesh = MeshTracer::new(topo, self.time(0.), 19, 0.);
        let component = |axis: usize| {
            let a = g.posts[passage.ends[0].post];
            let b = g.posts[passage.ends[1].post];
            let nodes: Vec<f64> = (0..n)
                .map(|i| {
                    let p = (g.x[i], g.y[i]);
                    let k = usize::from(distance(p, b) < distance(p, a));
                    let e = &passage.ends[k];
                    let sign = if k == self.start { 1. } else { -1. };
                    sign * through / e.area * e.outward[axis]
                })
                .collect();
            self.factors()
                .into_iter()
                .flat_map(|s| nodes.iter().map(move |v| (v * s) as f32))
                .collect::<Vec<f32>>()
        };
        let raw = file(
            "bay",
            2,
            n,
            vec![
                ("u", "m/s", component(0)),
                ("v", "m/s", component(1)),
                ("level", "m", vec![0.; n * STEPS]),
            ],
        );
        mesh.load_day(&raw).unwrap();
        for end in &passage.ends {
            let (x, y) = g.posts[end.post];
            assert_eq!(mesh.locate(x, y), Some(end.cell));
        }
        let (x, y) = g.posts[passage.ends[self.start].post];
        assert!(mesh.take_parcel(x, y, 1., self.time(0.), Weathering::default()));
        mesh
    }
    fn run(&self, g: &Grid, b: &Link) {
        let through = 0.25 * b.ends[0].area.min(b.ends[1].area);
        let from = &b.ends[self.start];
        let first = from.setback * from.area / through;
        assert!(first > 0. && first < 15.);
        let end = if self.turn {
            self.start
        } else {
            1 - self.start
        };
        let desired = b.ends[end].post;
        let expected = if self.turn {
            1200. - first
        } else {
            first + b.span / U
        };
        let mesh = Rc::new(RefCell::new(self.bay(g, b, through)));
        let net = Rc::new(RefCell::new(self.branch(b, through)));
        let mut region = Region::new();
        let n = region.add_network(net.clone(), false);
        let m = region.add_mesh(mesh.clone());
        region.set_edge(m, ID, n);
        for (i, &(x, y)) in g.posts.iter().enumerate() {
            if self.mode == "closed" && i >= g.posts.len() - 6 {
                continue;
            }
            let entry = if let Some(k) = b.ends.iter().position(|e| e.post == i) {
                if self.mode == "junction" {
                    region.set_junction_out(n, k + 1, m, x, y);
                    Entry::Junction(k + 1)
                } else {
                    region.set_cut_out(n, k, m, x, y);
                    Entry::Cut(k)
                }
            } else {
                // Off-test crossings use a sentinel. Any stray transfer must fail.
                Entry::Cut(usize::MAX)
            };
            region.add_crossing_back(m, n, entry, x, y);
        }
        let mut entered = -1.;
        let mut arrived = -1.;
        let mut destination = -1;
        let mut offset = -1.;
        let mut basin_mass = 0_f64;
        let mut worst = 0_f64;
        let mut elapsed = 0_f64;
        let limit = if self.mode == "closed" { 300. } else { END };
        while elapsed < limit {
            elapsed = (elapsed + self.dt).min(limit);
            if self.back {
                region.step_back_to(self.time(elapsed));
            } else {
                region.step_to(elapsed);
            }
            assert_eq!(region.time(), self.time(elapsed));
            let balance = region.balance();
            let mass = region.mass_in_water_back();
            worst = worst
                .max((mass - 1.).abs())
                .max(balance.lost_at_join + balance.unsupported_at_join);
            if !self.back {
                worst = worst
                    .max((balance.accounted() - 1.).abs())
                    .max((balance.released - 1.).abs());
            }
            let n_transfer = net.borrow().balance().released;
            if n_transfer > 0. && entered < 0. {
                entered = elapsed;
            }
            let basin = mesh.borrow();
            basin_mass = basin.balance().released;
            if basin_mass > 1. {
                arrived = elapsed;
                if let [(x, y, -1, _)] = basin.parcel_states().as_slice() {
                    let pt = (*x, *y);
                    destination = g
                        .posts
                        .iter()
                        .enumerate()
                        .min_by(|(_, p), (_, q)| distance(**p, pt).total_cmp(&distance(**q, pt)))
                        .unwrap()
                        .0 as i32;
                    offset = distance(pt, g.posts[desired]);
                }
                break;
            }
            if worst > 1.e - 9 {
                break;
            }
        }
        let received = net.borrow().balance().released;
        println!(
            "{} {} {} {} {} {} {} {} {} {} {} {} {} {} {} {}",
            b.id,
            self.mode,
            self.start,
            self.back,
            self.turn,
            self.dt,
            first,
            entered,
            expected,
            arrived,
            desired,
            destination,
            offset,
            received,
            basin_mass,
            worst
        );
    }
}

fn main() {
    let mut text = String::new();
    io::stdin().read_to_string(&mut text).unwrap();
    let mut items = text.split_whitespace();
    macro_rules! number {
        ($t:ty) => {
            items.next().unwrap().parse::<$t>().unwrap()
        };
    }
    let n = number!(usize);
    let mut g = Grid {
        x: Vec::new(),
        y: Vec::new(),
        depth: Vec::new(),
        tri: Vec::new(),
        open: Vec::new(),
        join: Vec::new(),
        posts: Vec::new(),
    };
    for _ in 0..n {
        g.x.push(number!(f64));
        g.y.push(number!(f64));
        g.depth.push(number!(f64));
    }
    for _ in 0..number!(usize) {
        g.tri.push([number!(usize), number!(usize), number!(usize)]);
    }
    for _ in 0..number!(usize) {
        g.open.push((number!(usize), number!(usize)));
    }
    for _ in 0..number!(usize) {
        g.join.push((number!(usize), number!(usize), ID));
    }
    for _ in 0..number!(usize) {
        g.posts.push((number!(f64), number!(f64)));
    }
    let links = number!(usize);
    for _ in 0..links {
        let id = number!(usize);
        let span = number!(f64);
        let mut leg = || Aperture {
            post: number!(usize),
            outward: [number!(f64), number!(f64)],
            area: number!(f64),
            setback: number!(f64),
            cell: number!(usize),
        };
        let b = Link {
            id,
            span,
            ends: [leg(), leg()],
        };
        for start in 0..2 {
            for back in [false, true] {
                Test {
                    start,
                    back,
                    turn: false,
                    mode: "closed",
                    dt: 300.,
                }
                .run(&g, &b);
                for turn in [false, true] {
                    for mode in ["junction", "cut"] {
                        for dt in [300., 60., 15.] {
                            Test {
                                start,
                                back,
                                turn,
                                mode,
                                dt,
                            }
                            .run(&g, &b);
                        }
                    }
                }
            }
        }
    }
    assert!(items.next().is_none());
}
