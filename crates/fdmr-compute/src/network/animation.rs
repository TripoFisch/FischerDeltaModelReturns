//! Changing the view must not change an identical, seeded physical release.

use super::tests::{file, split, with_pool};
use super::{NetRelease, NetworkTracer, Place, Series, Weathering};

#[derive(Clone, Copy, Debug)]
enum View {
    Plain,
    Drift,
    Tidal,
    Handoff,
}

fn run(case: &str, n: usize, view: View) -> NetworkTracer {
    let pool = case == "pool";
    let mut t = if pool {
        // One cubic metre per second through a mixed 300 m³ reservoir.
        let mut t = with_pool(100_000.0, 0.0);
        t.nodes = Series::default();
        t.load_nodes(&file(
            0,
            2,
            3,
            vec![
                ("export", [0.0, 0.0, 1.0].repeat(2)),
                ("inflow", [0.0, 0.0, 1.0].repeat(2)),
                ("withdrawal", vec![0.0; 6]),
                ("volume", [f32::NAN, f32::NAN, 300.0].repeat(2)),
            ],
        ))
        .unwrap();
        t
    } else {
        let mut t = split();
        t.set_cuts(&[(2, 0.95, true)]);
        if case == "spread" {
            t.dispersion = 2.0;
        }
        t
    };
    t.add_release(NetRelease {
        at: if pool {
            Place::Pool(0)
        } else {
            Place::Channel(0, 0.0)
        },
        start: 0.0,
        duration: 0.0,
        mass: 1.0,
        weathering: Weathering::default(),
        parcels: 1024,
    });
    if n > 0 {
        t.seed_flow_particles(n);
    }
    t.step_to(120.0);
    match view {
        View::Plain => (),
        View::Drift | View::Tidal => {
            t.set_net_flow(matches!(view, View::Tidal));
            let old = t.flow.places.clone();
            for _ in 0..15 {
                t.drift_frozen(60.0);
            }
            assert_eq!(t.time().to_bits(), 120.0_f64.to_bits());
            assert_ne!(old, t.flow.places);
        }
        View::Handoff => {
            assert!(t.take_particle(1));
            if !pool {
                assert!(t.take_particle_at_cut(0));
            }
        }
    }
    if !pool {
        t.take_parcel(1, 0.5, Weathering::default());
    }
    t.step_to(420.0);
    assert_eq!(t.flow.len(), n);
    let b = t.balance();
    assert_eq!(
        b.released.to_bits(),
        if pool { 1.0_f64 } else { 1.5_f64 }.to_bits()
    );
    assert_eq!(
        b.released.to_bits(),
        (b.in_water + b.exported + b.handed_on).to_bits()
    );
    t
}

fn probe(t: &NetworkTracer) -> [u64; 3] {
    let mut r = t.rng.clone();
    [r.next_u64(), r.normal().to_bits(), r.next_u64()]
}

#[test]
fn spill_is_independent_of_animation() {
    let mut failures = 0;
    for case in ["split", "spread", "pool"] {
        let base = run(case, 0, View::Plain);
        let count = base
            .parcels
            .iter()
            .filter(|p| matches!(p.place, Place::Channel(1, _) | Place::Pool(_)))
            .count();
        assert!(count > 0 && count < 1024);
        eprintln!(
            "control {case} {count} {:x?} {:?}",
            probe(&base),
            base.balance()
        );
        let plain = run(case, 32, View::Plain);
        for (n, view) in [
            (32, View::Plain),
            (1024, View::Plain),
            (32, View::Drift),
            (32, View::Tidal),
            (32, View::Handoff),
        ] {
            let t = run(case, n, view);
            assert_eq!(t.parcels.len(), base.parcels.len());
            let differences = |other: &NetworkTracer| {
                t.parcels
                    .iter()
                    .zip(&other.parcels)
                    .filter(|(a, b)| a.place != b.place || a.mass.to_bits() != b.mass.to_bits())
                    .count()
            };
            let changed = differences(&base);
            let against_plain = differences(&plain);
            let water = t.balance().in_water;
            let draws = probe(&t) == probe(&base);
            let ledger = t.balance() == base.balance();
            eprintln!(
                "compare {case} {n} {view:?} {changed} {against_plain} {draws} {ledger} {water}"
            );
            if changed != 0 || against_plain != 0 || !draws || !ledger {
                failures += 1;
            }
        }
    }
    assert_eq!(failures, 0);
}
