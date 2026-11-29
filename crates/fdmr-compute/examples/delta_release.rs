//! Run a release through a published network reach, from the command line.
//!
//! `cargo run --release --example delta_release -- TOPOLOGY REACH_DIR CHANNEL START DAYS`
//!
//! TOPOLOGY is a plain text layout of the network (examples/topology).
//!
//! Loads every day file in `REACH_DIR`, releases 100 kg at the upstream end of
//! channel index `CHANNEL` at `START` (s since 1970), and reports where the mass
//! has gone each day for `DAYS` days. A check on real published data, not part
//! of the app.

use std::{env, fs};

use fdmr_compute::network::{NetRelease, NetworkTracer, Place};
use fdmr_compute::Weathering;

mod topology;

// File names are our own, always lower case.
#[allow(clippy::case_sensitive_file_extension_comparisons)]
fn main() {
    let a: Vec<String> = env::args().collect();
    let (topo_file, dir) = (&a[1], &a[2]);
    let channel: usize = a[3].parse().unwrap();
    let start: f64 = a[4].parse().unwrap();
    let days: u32 = a[5].parse().unwrap();

    let topo = topology::parse(&fs::read_to_string(topo_file).unwrap());
    let mut t = NetworkTracer::new(topo, start, 2027, 50.0);

    let mut files: Vec<_> = fs::read_dir(dir)
        .unwrap()
        .map(|e| e.unwrap().path())
        .collect();
    files.sort();
    for f in &files {
        let name = f.file_name().unwrap().to_string_lossy().to_string();
        let b = fs::read(f).unwrap();
        if name.ends_with(".nodes.fdf") {
            t.load_nodes(&b).unwrap();
        } else if name.ends_with(".links.fdf") {
            t.load_links(&b).unwrap();
        } else if name.ends_with(".fdf") {
            t.load_channels(&b).unwrap();
        }
    }
    t.add_release(NetRelease {
        at: Place::Channel(channel, 0.0),
        start,
        duration: 0.0,
        mass: 100.0,
        weathering: Weathering::default(),
        parcels: 20_000,
    });
    println!("day  in water  pumps  diversions  to sea   (kg)");
    for d in 1..=days {
        t.step_to(start + f64::from(d) * 86_400.0);
        let b = t.balance();
        println!(
            "{d:3}  {:8.1}  {:5.1}  {:10.1}  {:6.1}",
            b.in_water, b.exported, b.diverted, b.to_sea
        );
    }
}
