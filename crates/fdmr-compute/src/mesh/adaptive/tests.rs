use super::*;
use crate::mesh::{MeshRelease, MeshTopology};
use fdmr_format::{Encoding, Field, FieldFile};
use fdmr_math::fate::Weathering;

fn tracer(
    offset: (f64, f64),
    width: f64,
    step_s: u32,
    values: impl Fn(f64, f64, f64) -> (f32, f32, f32),
) -> MeshTracer {
    let x = [0.0, width / 2.0, width, 0.0, width / 2.0, width];
    let y = [0.0, 0.0, 0.0, width, width, width];
    let mut tracer = MeshTracer::new(
        MeshTopology {
            x: x.iter().map(|x| x + offset.0).collect(),
            y: y.iter().map(|y| y + offset.1).collect(),
            depth: vec![10.0; 6],
            tri: vec![[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4]],
            open: Vec::new(),
            handoff: Vec::new(),
        },
        0.0,
        2027,
        0.0,
    );
    let mut uvh = [Vec::new(), Vec::new(), Vec::new()];
    for i in 0..=8 {
        for j in 0..6 {
            let (u, v, h) = values(x[j], y[j], f64::from(i * step_s));
            uvh[0].push(u);
            uvh[1].push(v);
            uvh[2].push(h);
        }
    }
    let fields = ["u", "v", "level"]
        .into_iter()
        .zip(uvh)
        .map(|(name, values)| Field {
            name: name.into(),
            unit: "test".into(),
            encoding: Encoding::F32,
            values,
        })
        .collect();
    tracer.fields.insert(FieldFile {
        reach: "adaptive-test".into(),
        dims: 2,
        elements: 6,
        layers: 1,
        steps: 9,
        t0: 0,
        step_s,
        fields,
    });
    tracer
}

fn position(tracer: &MeshTracer, x: f64, y: f64) -> MeshPlace {
    MeshPlace::In(tracer.locate(x, y).unwrap(), x, y)
}

fn delta(
    tracer: &MeshTracer,
    place: MeshPlace,
    start: f64,
    dt: f64,
    tolerance: f64,
) -> ((f64, f64), AdvectionDiagnostics) {
    let mut stats = AdvectionDiagnostics::default();
    let d = tracer
        .adaptive_displacement(place, start, dt, tolerance, &mut stats)
        .unwrap();
    assert!(stats.max_accepted_error_ratio <= 1.0);
    (d, stats)
}

fn report(tracer: &mut MeshTracer, name: &str, place: MeshPlace, exact: (f64, f64)) {
    let now = tracer.conditions(30.0).unwrap();
    let MeshPlace::In(_, x, y) = place else {
        unreachable!()
    };
    let MeshPlace::In(_, bx, by) = tracer.advance(place, 60.0, &now, 0.0, 60.0) else {
        unreachable!()
    };
    let legacy = (bx - x - exact.0).hypot(by - y - exact.1);
    for tolerance in [0.01, 0.001] {
        let (d, stats) = delta(tracer, place, 0.0, 60.0, tolerance);
        let error = (d.0 - exact.0).hypot(d.1 - exact.1);
        eprintln!("MANUFACTURED {{\"case\":\"{name}\",\"legacy_error_m\":{legacy},\"tolerance_m_per_60s\":{tolerance},\"adaptive_error_m\":{error},\"trials\":{},\"accepted_intervals\":{}}}", stats.trials, stats.accepted_intervals);
    }
}

#[test]
fn uniform_advection_keeps_displacement_without_refinement() {
    let mut tracer = tracer((0.0, 0.0), 2000.0, 60, |_, _, _| (1.0, 0.5, 0.0));
    let (d, stats) = delta(&tracer, position(&tracer, 400.0, 300.0), 0.0, 60.0, 0.001);
    assert_eq!(d, (60.0, 30.0));
    assert_eq!(stats.trials, 1);
    assert_eq!(stats.rejected, 0);
    let place = position(&tracer, 400.0, 300.0);
    report(&mut tracer, "constant", place, (60.0, 30.0));
}

#[test]
fn linear_strain_refines_against_the_exact_exponential() {
    let mut tracer = tracer((0.0, 0.0), 200.0, 60, |x, _, _| {
        ((x / 64.0) as f32, 0.0, 0.0)
    });
    let place = position(&tracer, 20.0, 30.0);
    let exact = 20.0 * ((60.0_f64 / 64.0).exp() - 1.0);
    let (coarse, a) = delta(&tracer, place, 0.0, 60.0, 0.01);
    let (fine, b) = delta(&tracer, place, 0.0, 60.0, 0.001);
    assert!((fine.0 - exact).abs() < (coarse.0 - exact).abs());
    assert!((fine.0 - exact).abs() < 0.003);
    assert!(a.rejected > 0 && b.trials >= a.trials);
    report(&mut tracer, "strain", place, (exact, 0.0));
}

#[test]
fn rotation_is_translation_invariant_and_matches_the_exact_orbit() {
    let make = |offset| {
        tracer(offset, 2000.0, 60, |x, y, _| {
            (
                -((y - 1000.0) / 128.0) as f32,
                ((x - 1000.0) / 128.0) as f32,
                0.0,
            )
        })
    };
    let mut local = make((0.0, 0.0));
    let translated = make((2_000_000.0, -3_000_000.0));
    let a = delta(&local, position(&local, 1100.0, 1000.0), 0.0, 60.0, 0.001).0;
    let b = delta(
        &translated,
        position(&translated, 2_001_100.0, -2_999_000.0),
        0.0,
        60.0,
        0.001,
    )
    .0;
    let angle = 60.0_f64 / 128.0;
    let exact = (100.0 * (angle.cos() - 1.0), 100.0 * angle.sin());
    assert!((a.0 - exact.0).hypot(a.1 - exact.1) < 0.002);
    assert!((a.0 - b.0).hypot(a.1 - b.1) < 1e-6);
    let place = position(&local, 1100.0, 1000.0);
    report(&mut local, "rotation", place, exact);
}

#[test]
fn internal_gradient_kink_uses_both_triangles() {
    let mut tracer = tracer((0.0, 0.0), 200.0, 60, |x, _, _| {
        ((1.0 + (x - 100.0).max(0.0) / 64.0) as f32, 0.0, 0.0)
    });
    let place = position(&tracer, 80.0, 60.0);
    let exact_x = 100.0 + 64.0 * ((40.0_f64 / 64.0).exp() - 1.0);
    let (d, stats) = delta(&tracer, place, 0.0, 60.0, 0.001);
    assert!((80.0 + d.0 - exact_x).abs() < 0.003);
    assert!(stats.triangle_changes > 0 && stats.rejected > 0);
    report(
        &mut tracer,
        "triangle_gradient_kink",
        place,
        (exact_x - 80.0, 0.0),
    );
}

#[test]
fn time_knots_and_late_birth_use_the_actual_parcel_interval() {
    let mut tracer = tracer((0.0, 0.0), 2000.0, 20, |_, _, time| {
        ((time.min(20.0) / 20.0) as f32, 0.0, 0.0)
    });
    let place = position(&tracer, 400.0, 300.0);
    let (d, stats) = delta(&tracer, place, 0.0, 60.0, 0.001);
    assert!((d.0 - 50.0).abs() < 1e-10);
    assert_eq!(stats.time_splits, 2);
    report(&mut tracer, "time_knot", place, (50.0, 0.0));
    tracer.set_advection_tolerance(Some(0.001));
    tracer.add_release(MeshRelease {
        x: 400.0,
        y: 300.0,
        start: 10.0,
        duration: 0.0,
        mass: 1.0,
        weathering: Weathering::default(),
        parcels: 1,
    });
    tracer.step_to(60.0);
    let MeshPlace::In(_, x, _) = tracer.parcels[0].place else {
        panic!("still interior")
    };
    assert!((x - 447.5).abs() < 1e-10, "late birth x={x}");
}

#[test]
fn transport_bubble_keeps_quadratic_time_dependence() {
    let mut tracer = tracer((0.0, 0.0), 2000.0, 60, |_, _, _| (0.0, 0.0, 0.0));
    // q_x = 10 * 4 f(1-f), H=10, so displacement over the first
    // interval is 60 * integral_0^1 4f(1-f) df = 40 metres.
    let bubble: Vec<f32> = (0..9)
        .flat_map(|_| tracer.topo.y.iter().map(|y| (10.0 * y) as f32))
        .collect();
    let mut file = FieldFile {
        reach: "bubble".into(),
        dims: 2,
        elements: 6,
        layers: 1,
        steps: 9,
        t0: 0,
        step_s: 60,
        fields: Vec::new(),
    };
    for name in [
        "u",
        "v",
        "level",
        "transport_psi_hi",
        "transport_psi_lo",
        "transport_bubble_lo",
    ] {
        file.fields.push(Field {
            name: name.into(),
            unit: "test".into(),
            encoding: Encoding::F32,
            values: vec![0.0; 54],
        });
    }
    file.fields.push(Field {
        name: "transport_bubble_hi".into(),
        unit: "test".into(),
        encoding: Encoding::F32,
        values: bubble,
    });
    tracer.fields = crate::series::Series::default();
    tracer.fields.insert(file);
    for t in [0.0, 7.5, 30.0, 59.0, 60.0] {
        let full = tracer.fields.transport_at(t).unwrap();
        let local = tracer.fields.transport_at_nodes(t, [0, 2, 5]).unwrap();
        assert_eq!(local, [full[0], full[2], full[5]]);
    }
    let (d, stats) = delta(&tracer, position(&tracer, 400.0, 300.0), 0.0, 60.0, 0.001);
    assert!((d.0 - 40.0).abs() < 0.001);
    assert!(stats.rejected > 0);
    let place = position(&tracer, 400.0, 300.0);
    report(
        &mut tracer,
        "quadratic_transport_bubble",
        place,
        (40.0, 0.0),
    );
}

#[test]
fn unsupported_events_are_counted_and_preserve_the_legacy_rng_step() {
    for (x, y, level, handoff) in [
        (1990.0, 300.0, 0.0, false),
        (400.0, 300.0, -9.95, false),
        (1990.0, 300.0, 0.0, true),
    ] {
        let make = || {
            let mut t = tracer((0.0, 0.0), 2000.0, 60, |_, _, _| (1.0, 0.0, level));
            if handoff {
                t.sides[2][1] = super::super::Side::Handoff(1);
            }
            t
        };
        let mut old = make();
        let mut new = make();
        new.set_advection_tolerance(Some(0.001));
        let place = position(&old, x, y);
        let now = old.conditions(30.0).unwrap();
        let expected = old.advance(place, 60.0, &now, 0.5, 60.0);
        let actual = new.advance_adaptive(place, 60.0, &now, 0.5, 60.0);
        assert_eq!(actual, expected);
        assert_eq!(old.rng.next_u64(), new.rng.next_u64());
        let s = new.advection_diagnostics();
        assert_eq!(s.attempted, 1);
        assert_eq!(s.completed, 0);
        assert_eq!(s.boundary_fallback + s.dry_fallback, 1);
    }
}

#[test]
fn trials_do_not_redraw_diffusion_or_change_the_storage_clock() {
    let make = || {
        let mut t = tracer((0.0, 0.0), 2000.0, 60, |_, _, time| {
            (0.0, 0.0, (time / 3600.0) as f32)
        });
        t.diffusivity = 0.5;
        t.set_storage(&[(1, 300.0, vec![0.0, 1.0], vec![0.0, 2e5])]);
        t.add_release(MeshRelease {
            x: 1000.0,
            y: 100.0,
            start: 0.0,
            duration: 0.0,
            mass: 200.0,
            weathering: Weathering::default(),
            parcels: 200,
        });
        t
    };
    let mut old = make();
    let mut new = make();
    new.set_advection_tolerance(Some(0.001));
    old.step_to(300.0);
    new.step_to(300.0);
    let bits = |t: &MeshTracer| {
        t.parcel_states()
            .into_iter()
            .map(|(x, y, state, left)| (x.to_bits(), y.to_bits(), state, left.to_bits()))
            .collect::<Vec<_>>()
    };
    assert_eq!(bits(&old), bits(&new));
    assert_eq!(old.stored_mass(), new.stored_mass());
    assert_eq!(old.rng.next_u64(), new.rng.next_u64());
    assert!(new.advection_diagnostics().completed > 0);
}

#[test]
fn missing_nodes_and_internal_time_gaps_are_not_accuracy_successes() {
    let mut nan = tracer((0.0, 0.0), 2000.0, 60, |_, _, _| (f32::NAN, 0.0, 0.0));
    nan.set_advection_tolerance(Some(0.001));
    let now = nan.conditions(30.0).unwrap();
    nan.advance_adaptive(position(&nan, 400.0, 300.0), 60.0, &now, 0.0, 60.0);
    assert_eq!(nan.advection_diagnostics().missing_field_fallback, 1);
    assert_eq!(nan.advection_diagnostics().completed, 0);

    let mut gap = tracer((0.0, 0.0), 2000.0, 60, |_, _, _| (1.0, 0.0, 0.0));
    gap.fields = crate::series::Series::default();
    for t0 in [0, 180] {
        gap.fields.insert(FieldFile {
            reach: "gap".into(),
            dims: 2,
            elements: 6,
            layers: 1,
            steps: 2,
            t0,
            step_s: 60,
            fields: ["u", "v", "level"]
                .into_iter()
                .map(|name| Field {
                    name: name.into(),
                    unit: "test".into(),
                    encoding: Encoding::F32,
                    values: vec![if name == "u" { 1.0 } else { 0.0 }; 12],
                })
                .collect(),
        });
    }
    assert!(!gap.fields.covered(90.0));
    assert!(gap.fields.covered(60.0) && gap.fields.covered(180.0));
    gap.set_advection_tolerance(Some(0.001));
    let now = gap.conditions(90.0).unwrap();
    gap.advance_adaptive(position(&gap, 400.0, 300.0), 60.0, &now, 0.0, 120.0);
    assert_eq!(gap.advection_diagnostics().missing_field_fallback, 1);
    assert_eq!(gap.advection_diagnostics().completed, 0);
}

#[test]
fn a_dry_intermediate_cell_cannot_be_skipped_between_wet_stages() {
    let columns = [0.0, 10.0, 14.0, 16.0, 20.0, 30.0, 40.0, 60.0];
    let n = columns.len();
    let x: Vec<_> = columns.into_iter().cycle().take(2 * n).collect();
    let y: Vec<_> = (0..2 * n)
        .map(|i| if i < n { 0.0 } else { 100.0 })
        .collect();
    let depth = x
        .iter()
        .map(|&x| {
            if (14.0..=16.0).contains(&x) {
                0.0
            } else {
                10.0
            }
        })
        .collect();
    let tri = (0..n - 1)
        .flat_map(|i| [[i, i + 1, n + i + 1], [i, n + i + 1, n + i]])
        .collect();
    let mut t = MeshTracer::new(
        MeshTopology {
            x,
            y,
            depth,
            tri,
            open: Vec::new(),
            handoff: Vec::new(),
        },
        0.0,
        1,
        0.0,
    );
    t.fields.insert(FieldFile {
        reach: "dry-strip".into(),
        dims: 2,
        elements: (2 * n) as u32,
        layers: 1,
        steps: 2,
        t0: 0,
        step_s: 60,
        fields: ["u", "v", "level"]
            .into_iter()
            .map(|name| Field {
                name: name.into(),
                unit: "test".into(),
                encoding: Encoding::F32,
                values: vec![if name == "u" { 1.0 } else { 0.0 }; 4 * n],
            })
            .collect(),
    });
    for x in [5.0, 11.25, 17.5, 30.0, 42.5, 55.0] {
        assert!(t.local_velocity(position(&t, x, 50.0), 0.0).is_ok());
    }
    assert!(matches!(
        t.interior_walk(position(&t, 5.0, 50.0), 50.0, 0.0, 0.0, 50.0),
        Err(Unsupported::Dry)
    ));
}
