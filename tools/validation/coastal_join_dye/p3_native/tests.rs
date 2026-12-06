use super::super::{MeshPlace, MeshRelease, View};
use super::*;
use fdmr_format::Field;
use fdmr_math::fate::Weathering;

fn topology() -> MeshTopology {
    MeshTopology {
        x: vec![0., 1000., 1000., 0.],
        y: vec![0., 0., 100., 100.],
        depth: vec![2., 3., 3., 2.],
        tri: vec![[0, 1, 2], [0, 2, 3]],
        open: vec![],
        handoff: vec![],
    }
}

fn field(name: &str, unit: &str, values: Vec<f32>) -> Field {
    Field {
        name: name.into(),
        unit: unit.into(),
        encoding: Encoding::F32,
        values,
    }
}

fn bytes(file: &FieldFile) -> Vec<u8> {
    let mut bytes = Vec::new();
    file.write_to(&mut bytes).unwrap();
    bytes
}

fn base(velocity: f32, level_step: f32) -> FieldFile {
    FieldFile {
        reach: "test".into(),
        dims: 2,
        elements: 4,
        layers: 1,
        steps: 3,
        t0: 0,
        step_s: 3600,
        fields: vec![
            field("u", "m/s", vec![velocity; 12]),
            field("v", "m/s", vec![0.; 12]),
            field(
                "level",
                "m",
                (0..3).flat_map(|i| [i as f32 * level_step; 4]).collect(),
            ),
        ],
    }
}

fn views() -> FieldFile {
    FieldFile {
        reach: "test".into(),
        dims: 3,
        elements: 4,
        layers: 2,
        steps: 3,
        t0: 0,
        step_s: 3600,
        fields: vec![
            field(
                "u",
                "m/s",
                (0..3)
                    .flat_map(|_| [vec![0.07; 4], vec![0.03; 4]].concat())
                    .collect(),
            ),
            field("v", "m/s", vec![0.; 24]),
        ],
    }
}

fn coefficients(topo: &MeshTopology, linear: [f64; 3], power: bool, scale: f64) -> Vec<f64> {
    let transport = CubicTransport::new(topo);
    let exponents = [
        [3, 0, 0],
        [0, 3, 0],
        [0, 0, 3],
        [2, 1, 0],
        [1, 2, 0],
        [0, 2, 1],
        [0, 1, 2],
        [1, 0, 2],
        [2, 0, 1],
        [1, 1, 1],
    ];
    let mut values = vec![f64::NAN; transport.count];
    for (cell, nodes) in topo.tri.iter().enumerate() {
        let l = nodes.map(|n| linear[0] + linear[1] * topo.x[n] + linear[2] * topo.y[n]);
        for (j, alpha) in exponents.iter().enumerate() {
            let value: f64 = scale
                * if power {
                    (0..3).map(|k| l[k].powi(alpha[k])).product::<f64>()
                } else {
                    (0..3).map(|k| f64::from(alpha[k]) * l[k] / 3.).sum::<f64>()
                };
            let dof = transport.dofs[cell][j];
            if values[dof].is_finite() {
                assert!((values[dof] - value).abs() < 1e-10);
            }
            values[dof] = value;
        }
    }
    values
}

fn correction(psi: &[f64], scales: [f64; 3], bubbles: [f64; 3]) -> FieldFile {
    let mut fields = Vec::new();
    for (name, factors) in [("cubic_psi", scales), ("cubic_bubble", bubbles)] {
        let values: Vec<f64> = factors
            .into_iter()
            .flat_map(|s| psi.iter().map(move |v| s * v))
            .collect();
        let hi: Vec<f32> = values.iter().map(|v| *v as f32).collect();
        let lo = values
            .iter()
            .zip(&hi)
            .map(|(v, h)| (v - f64::from(*h)) as f32)
            .collect();
        fields.push(field(&format!("{name}_hi"), "m3/s", hi));
        fields.push(field(&format!("{name}_lo"), "m3/s", lo));
    }
    FieldFile {
        reach: "test".into(),
        dims: 2,
        elements: psi.len() as u32,
        layers: 1,
        steps: 3,
        t0: 0,
        step_s: 3600,
        fields,
    }
}

fn tracer(velocity: f32, level_step: f32, with_views: bool) -> MeshTracer {
    let mut tracer = MeshTracer::new(topology(), 0., 816, 0.);
    tracer
        .load_day(&bytes(&base(velocity, level_step)))
        .unwrap();
    if with_views {
        tracer.load_views(&bytes(&views())).unwrap();
    }
    tracer
}

fn positions(tracer: &MeshTracer) -> Vec<(u64, u64)> {
    tracer
        .parcels
        .iter()
        .map(|p| match p.place {
            MeshPlace::In(_, x, y) => (x.to_bits(), y.to_bits()),
            _ => panic!("Manufactured trajectory left its supported channel"),
        })
        .collect()
}

#[test]
fn cubic_native_values_match_independent_analytic_space_time_and_views() {
    let topo = topology();
    let psi = coefficients(&topo, [0.2, 0.002, 0.003], true, 1.);
    let mut tracer = tracer(0.05, 0.5, true);
    tracer
        .load_cubic_transport(&bytes(&correction(&psi, [1., 2., 3.], [0.2, -0.1, 0.])))
        .unwrap();
    let points = [
        [1., 0., 0.],
        [0., 1., 0.],
        [0., 0., 1.],
        [0.5, 0.5, 0.],
        [0., 0.5, 0.5],
        [0.5, 0., 0.5],
        [0.2, 0.3, 0.5],
    ];
    for hour in [0., 0.25, 0.5, 0.75, 1., 1.25, 1.5, 1.75, 2.] {
        let (index, f) = if hour < 1. { (0, hour) } else { (1, hour - 1.) };
        let multiplier = 1. + index as f64 + f + 4. * f * (1. - f) * [0.2, -0.1][index];
        for (cell, nodes) in topo.tri.iter().enumerate() {
            for w in points {
                let x: f64 = (0..3).map(|j| w[j] * topo.x[nodes[j]]).sum();
                let y: f64 = (0..3).map(|j| w[j] * topo.y[nodes[j]]).sum();
                let l = 0.2 + 0.002 * x + 0.003 * y;
                let expected_q = [multiplier * 0.009 * l * l, -multiplier * 0.006 * l * l];
                for (view, base) in [
                    (View::Mean, 0.05_f32),
                    (View::Surface, 0.07),
                    (View::Bed, 0.03),
                ] {
                    let [u, v, h] = tracer
                        .velocity_in_triangle(cell, w, hour * 3600., view)
                        .unwrap();
                    assert_eq!(
                        Some([u, v, h]),
                        tracer.research_sample_batch(hour * 3600., view, &[(cell, w)])[0]
                    );
                    assert!((h - (2. + 0.001 * x + 0.5 * hour)).abs() < 1e-12);
                    assert!((u - (f64::from(base) + expected_q[0] / h)).abs() < 1e-12);
                    assert!((v - expected_q[1] / h).abs() < 1e-12);
                }
            }
        }
    }
}

#[test]
fn cubic_shared_edge_reversal_preserves_normal_transport() {
    let mut tracer = tracer(0., 0., false);
    let psi = coefficients(&topology(), [0.2, 0.002, 0.003], true, 1.);
    tracer
        .load_cubic_transport(&bytes(&correction(&psi, [1.; 3], [0.; 3])))
        .unwrap();
    for i in 0..17 {
        let a = f64::from(i) / 16.;
        let left = tracer
            .velocity_in_triangle(0, [1. - a, 0., a], 1800., View::Mean)
            .unwrap();
        let right = tracer
            .velocity_in_triangle(1, [1. - a, a, 0.], 1800., View::Mean)
            .unwrap();
        let normal = [100., -1000.];
        assert!(
            (normal[0] * (left[0] * left[2] - right[0] * right[2])
                + normal[1] * (left[1] * left[2] - right[1] * right[2]))
                .abs()
                < 1e-11
        );
    }
}

#[test]
fn zero_cubic_is_exactly_legacy_including_diffusion_rng_and_all_views() {
    for view in [View::Mean, View::Surface, View::Bed] {
        let mut plain = tracer(0.05, 0., true);
        let mut cubic = tracer(0.05, 0., true);
        let zeros = vec![0.; CubicTransport::new(&topology()).count];
        cubic
            .load_cubic_transport(&bytes(&correction(&zeros, [1.; 3], [0.; 3])))
            .unwrap();
        for engine in [&mut plain, &mut cubic] {
            engine.diffusivity = 0.25;
            assert!(engine.add_release_in(
                MeshRelease {
                    x: 400.,
                    y: 50.,
                    start: 0.,
                    duration: 0.,
                    mass: 32.,
                    weathering: Weathering::default(),
                    parcels: 32
                },
                view
            ));
        }
        for time in [300., 600., 900.] {
            // Diagnostic queries must not advance time or consume random draws.
            let queries = cubic.research_sample_batch(
                time,
                view,
                &[
                    (0, [0.2, 0.3, 0.5]),
                    (1, [0.2, 0.3, 0.5]),
                    (7, [0., 0., 1.]),
                    (0, [f64::NAN, 0., 1.]),
                ],
            );
            assert!(
                queries[0].is_some()
                    && queries[1].is_some()
                    && queries[2].is_none()
                    && queries[3].is_none()
            );
            plain.step_to(time);
            cubic.step_to(time);
            assert_eq!(positions(&plain), positions(&cubic));
            assert_eq!(
                plain.balance().in_water.to_bits(),
                cubic.balance().in_water.to_bits()
            );
        }
    }
}

#[test]
fn actual_legacy_adaptive_and_reverse_parcels_use_quadratic_transport() {
    let mut errors = Vec::new();
    let psi = coefficients(&topology(), [0., 0., 1.], true, 1e-4);
    let q = 0.75; // d/dy (1e-4*y^3) at y=50, exactly.
    let expected = (((2. + 0.001_f64 * 100.).powi(2) + 2. * 0.001 * q * 600.).sqrt() - 2.) / 0.001;
    for dt in [60., 30., 15.] {
        let mut engine = tracer(0., 0., false);
        engine
            .load_cubic_transport(&bytes(&correction(&psi, [1.; 3], [0.; 3])))
            .unwrap();
        assert!(engine.take_parcel(100., 50., 1., 0., Weathering::default()));
        let mut time: f64 = 0.;
        while time < 600. {
            time = (time + dt).min(600.);
            engine.step_to(time);
        }
        let MeshPlace::In(_, x, y) = engine.parcels[0].place else {
            panic!("lost supported parcel")
        };
        assert!((y - 50.).abs() < 1e-12);
        errors.push((x - expected).abs());
        engine.step_back_to(0.);
        let MeshPlace::In(_, back, _) = engine.parcels[0].place else {
            panic!("lost reverse parcel")
        };
        assert!((back - 100.).abs() < 0.01);
    }
    assert!(
        errors[2] < errors[0] / 3. && errors[2] < 0.001,
        "{errors:?}"
    );
    let mut engine = tracer(0., 0., false);
    engine
        .load_cubic_transport(&bytes(&correction(&psi, [1.; 3], [0.; 3])))
        .unwrap();
    engine.set_advection_tolerance(Some(1e-5));
    assert!(engine.take_parcel(100., 50., 1., 0., Weathering::default()));
    engine.step_to(600.);
    let MeshPlace::In(_, x, _) = engine.parcels[0].place else {
        panic!("lost adaptive parcel")
    };
    assert!((x - expected).abs() < 0.001);
    let stats = engine.advection_diagnostics();
    assert!(
        stats.completed > 0 && stats.missing_field_fallback == 0 && stats.boundary_fallback == 0
    );
}

#[test]
fn schema_clock_failures_are_atomic_and_missing_neighbors_do_not_hold() {
    let psi = coefficients(&topology(), [0., 0., 1.], false, 1.);
    let mut engine = tracer(0., 0., false);
    let valid = correction(&psi, [1.; 3], [0.; 3]);
    let mut invalid = valid.clone();
    invalid.fields.pop();
    assert!(engine.load_cubic_transport(&bytes(&invalid)).is_err());
    assert!(engine.cubic.is_none());
    let mut first = valid.clone();
    first.steps = 1;
    for f in &mut first.fields {
        f.values.truncate(psi.len());
    }
    engine.load_cubic_transport(&bytes(&first)).unwrap();
    let before = engine
        .velocity_in_triangle(0, [0.2, 0.3, 0.5], 0., View::Mean)
        .unwrap();
    assert!(engine.load_cubic_transport(&bytes(&first)).is_err());
    assert_eq!(
        before,
        engine
            .velocity_in_triangle(0, [0.2, 0.3, 0.5], 0., View::Mean)
            .unwrap()
    );
    assert!(engine
        .velocity_in_triangle(0, [0.2, 0.3, 0.5], 1800., View::Mean)
        .is_none());
    let mut last = first.clone();
    last.t0 = 7200;
    engine.load_cubic_transport(&bytes(&last)).unwrap();
    assert!(engine
        .velocity_in_triangle(0, [0.2, 0.3, 0.5], 3600., View::Mean)
        .is_none());
    assert!(engine
        .velocity_in_triangle(0, [0.2, 0.3, 0.5], 7200.1, View::Mean)
        .is_none());
    assert!(engine.load_day(&bytes(&base(0., 0.))).is_err());
    // Base is one 3-hour file; the companion uses 1-hour files. Expiry must
    // apply to the companion even when no base file expires at this cutoff.
    assert!(engine.fields.at(0., "u").is_some());
    engine.forget_before(7200., true);
    assert!(engine.fields.at(0., "u").is_some());
    assert!(engine
        .velocity_in_triangle(0, [0.2, 0.3, 0.5], 0., View::Mean)
        .is_none());
    assert!(engine
        .velocity_in_triangle(0, [0.2, 0.3, 0.5], 7200., View::Mean)
        .is_some());
}
