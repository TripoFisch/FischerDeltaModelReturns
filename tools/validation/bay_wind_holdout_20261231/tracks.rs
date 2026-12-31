//! Private two-mesh windage sensitivity harness, with the published transport engine.
//! No stochastic mixing, vertical views, storage, waves or shore retention are loaded.
use fdmr_compute::mesh::{MeshRelease, MeshTopology, MeshTracer, View};
use fdmr_compute::region::Region;
use fdmr_compute::Weathering;
use std::cell::RefCell;
use std::io::{self, BufWriter, Read, Write};
use std::rc::Rc;
use std::str::{FromStr, SplitWhitespace};

fn next<T: FromStr>(data: &mut SplitWhitespace<'_>) -> T {
    data.next().expect("missing value").parse().ok().expect("invalid value")
}

fn mesh(data: &mut SplitWhitespace<'_>, start: f64) -> MeshTracer {
    let n: usize = next(data);
    let x = (0..n).map(|_| next(data)).collect();
    let y = (0..n).map(|_| next(data)).collect();
    let depth = (0..n).map(|_| next(data)).collect();
    let tri = (0..next::<usize>(data)).map(|_| [next(data),next(data),next(data)]).collect();
    let open = (0..next::<usize>(data)).map(|_| (next(data),next(data))).collect();
    let handoff = (0..next::<usize>(data)).map(|_| (next(data),next(data),0)).collect();
    let topology = MeshTopology {x, y, depth, tri, open, handoff};
    let mut m = MeshTracer::new(topology, start, 7, 0.);
    for _ in 0..next::<usize>(data) {
        let file = std::fs::read(data.next().expect("flow path")).expect("flow bytes");
        m.load_day(&file).expect("flow");
    }
    for _ in 0..next::<usize>(data) {
        let file = std::fs::read(data.next().expect("wind path")).expect("wind bytes");
        m.load_wind(&file).expect("wind");
    }
    m
}

fn main() -> io::Result<()> {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input)?;
    let mut data = input.split_whitespace();
    let start: f64 = next(&mut data);
    let share: f32 = next(&mut data);
    let mut region = Region::new();
    let meshes: Vec<_> = (0..2).map(|i| {
        let m = Rc::new(RefCell::new(mesh(&mut data, start)));
        assert_eq!(region.add_mesh(m.clone()), i);
        m
    }).collect();
    region.set_mesh_edge(0,0,1);
    region.set_mesh_edge(1,0,0);
    let mut out = BufWriter::new(io::stdout().lock());
    for hour in 0..=336 {
        let t = start + 3600.*f64::from(hour);
        region.step_to(t);
        let mass = region.balance();
        assert!(mass.transport_complete() && mass.lost_at_join == 0., "incomplete transfer");
        assert!((mass.released - mass.accounted()).abs() < 1e-8, "mass");
        assert!((mass.released - mass.in_water - mass.mesh_to_sea).abs() < 1e-8, "extra sink");
        let additions: usize = next(&mut data);
        for _ in 0..additions {
            let i: usize = next(&mut data);
            let mut w = Weathering {
                floats: true, windage: [share,share], leeway: false,
                ..Weathering::default()
            };
            w.visits.tag = next(&mut data);
            let r = MeshRelease {
                x:next(&mut data), y:next(&mut data),
                start:t, duration:0., mass:1., parcels:1, weathering:w,
            };
            assert!(meshes[i].borrow_mut().add_release_in(r,View::Mean), "bad release");
        }
        let mut live = 0;
        for (i, handle) in meshes.iter().enumerate() {
            let m = handle.borrow();
            for ((x,y,fate,_),v) in m.parcel_states().into_iter().zip(m.parcel_visits()) {
                if fate < 0 {
                    live += 1;
                    assert!(x.is_finite() && y.is_finite(), "bad position");
                    writeln!(out,"{hour},{i},{},{x},{y}",v.tag)?;
                }
            }
        }
        assert_eq!(live, mass.in_water as usize + additions, "live mass disagrees with count");
        writeln!(out,"{hour},-1,0,{},{}",mass.released,mass.mesh_to_sea)?;
    }
    assert!(data.next().is_none(), "trailing input");
    out.flush()
}
