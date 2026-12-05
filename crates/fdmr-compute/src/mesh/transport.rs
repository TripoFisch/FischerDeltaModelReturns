//! Optional compatible transport correction, carried by a continuous P1
//! streamfunction. Its rotated gradient is a constant vector in each cell,
//! with continuous normal transport across shared edges. Sampling q/H directly
//! avoids the nonconservative nodal velocity projection.

use super::{MeshTopology, MeshTracer, View, MIN_DEPTH};
use crate::series::Series;
use fdmr_format::{Encoding, FieldFile, FormatError};

const NAMES: [&str; 4] = [
    "transport_psi_hi",
    "transport_psi_lo",
    "transport_bubble_hi",
    "transport_bubble_lo",
];

pub(super) fn validate(
    f: &FieldFile,
    topo: &MeshTopology,
    held: &Series,
) -> Result<(), FormatError> {
    let count = NAMES.iter().filter(|name| f.field(name).is_some()).count();
    if count == 0 {
        if !held.is_empty() && held.has(NAMES[0]) {
            return Err(FormatError::Invalid(
                "missing transport correction in a corrected mesh day".into(),
            ));
        }
        return Ok(());
    }
    if count != NAMES.len() || (!held.is_empty() && !held.has(NAMES[0])) {
        return Err(FormatError::Invalid(
            "transport correction must be complete and present on every mesh day".into(),
        ));
    }
    if f.elements as usize != topo.x.len()
        || f.layers != 1
        || f.dims != 2
        || f.step_s == 0
        || f.steps == 0
    {
        return Err(FormatError::Invalid(
            "transport correction does not match the mesh clock or nodes".into(),
        ));
    }
    held.check_transport_clock(f)?;
    for name in NAMES {
        let field = f.field(name).expect("all transport fields checked");
        if field.unit != "m3/s"
            || field.encoding != Encoding::F32
            || field.values.iter().any(|v| !v.is_finite())
        {
            return Err(FormatError::Invalid(
                "transport correction requires finite, unquantized m3/s fields".into(),
            ));
        }
    }
    for name in ["u", "v", "level"] {
        let field = f
            .field(name)
            .ok_or_else(|| FormatError::Invalid(format!("transport day has no {name}")))?;
        if field.values.iter().any(|v| !v.is_finite()) {
            return Err(FormatError::Invalid(
                "transport correction cannot use missing carrier fields".into(),
            ));
        }
    }
    if f.field("level")
        .expect("level checked")
        .values
        .chunks_exact(topo.x.len())
        .any(|row| {
            row.iter()
                .zip(&topo.depth)
                .any(|(&level, &depth)| !depth.is_finite() || depth + f64::from(level) < MIN_DEPTH)
        })
    {
        return Err(FormatError::Invalid(
            "transport correction requires a fully wet carrier".into(),
        ));
    }
    Ok(())
}

impl MeshTracer {
    /// The actual particle carrier [east velocity, north velocity, depth] at
    /// explicit barycentric coordinates. The triangle is explicit so audits
    /// can inspect both traces at an edge without a nearest-cell ambiguity.
    #[must_use]
    pub fn velocity_in_triangle(
        &self,
        triangle: usize,
        weights: [f64; 3],
        time: f64,
        view: View,
    ) -> Option<[f64; 3]> {
        if triangle >= self.topo.tri.len()
            || weights
                .iter()
                .any(|v| !v.is_finite() || *v < 0.0 || *v > 1.0)
            || (weights.iter().sum::<f64>() - 1.0).abs() > 1e-10
        {
            return None;
        }
        let now = self.conditions_for(time, view)?;
        let sample = self.sample_at(&now, triangle, weights);
        Some([sample.u, sample.v, sample.h])
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use fdmr_format::Field;
    use fdmr_math::fate::Weathering;

    fn topology(sloped: bool) -> MeshTopology {
        MeshTopology {
            x: vec![0.0, 1000.0, 1000.0, 0.0],
            y: vec![0.0, 0.0, 100.0, 100.0],
            depth: if sloped {
                vec![2.0, 3.0, 3.0, 2.0]
            } else {
                vec![2.0; 4]
            },
            tri: vec![[0, 1, 2], [0, 2, 3]],
            open: vec![(1, 2)],
            handoff: vec![],
        }
    }

    fn file(psi: [[f64; 4]; 2], bubble: [f64; 4], levels: [f32; 2]) -> FieldFile {
        let field = |name: &str, unit: &str, values: Vec<f32>| Field {
            name: name.into(),
            unit: unit.into(),
            encoding: Encoding::F32,
            values,
        };
        let mut fields = vec![
            field("u", "m/s", vec![0.0; 8]),
            field("v", "m/s", vec![0.0; 8]),
            field(
                "level",
                "m",
                levels.into_iter().flat_map(|v| [v; 4]).collect(),
            ),
        ];
        for (base, values) in [
            ("transport_psi", psi.concat()),
            ("transport_bubble", [bubble, [0.0; 4]].concat()),
        ] {
            let hi: Vec<f32> = values.iter().map(|v| *v as f32).collect();
            let lo = values
                .iter()
                .zip(&hi)
                .map(|(v, h)| (v - f64::from(*h)) as f32)
                .collect();
            fields.push(field(&format!("{base}_hi"), "m3/s", hi));
            fields.push(field(&format!("{base}_lo"), "m3/s", lo));
        }
        FieldFile {
            reach: "test".into(),
            dims: 2,
            elements: 4,
            layers: 1,
            steps: 2,
            t0: 0,
            step_s: 3600,
            fields,
        }
    }

    fn bytes(f: &FieldFile) -> Vec<u8> {
        let mut out = Vec::new();
        f.write_to(&mut out).unwrap();
        out
    }

    #[test]
    fn quadratic_transport_matches_time_varying_depth_and_velocity() {
        // H=2+2a and target u=1+2a, so Q=2+6a+4a², not a linear
        // interpolation of endpoint transports. The interval bubble is -y.
        let f = file(
            [[0.0, 0.0, 200.0, 200.0], [0.0, 0.0, 1200.0, 1200.0]],
            [0.0, 0.0, -100.0, -100.0],
            [0.0, 2.0],
        );
        let mut engine = MeshTracer::new(topology(false), 0.0, 1, 0.0);
        engine.load_day(&bytes(&f)).unwrap();
        for a in [0.0, 0.25, 0.5, 0.75, 1.0] {
            for tri in 0..2 {
                let [u, v, h] = engine
                    .velocity_in_triangle(tri, [0.2, 0.3, 0.5], a * 3600.0, View::Mean)
                    .unwrap();
                assert!((u - (1.0 + 2.0 * a)).abs() < 1e-12);
                assert!(v.abs() < 1e-12);
                assert!((h - (2.0 + 2.0 * a)).abs() < 1e-12);
            }
        }
        assert!(engine
            .velocity_in_triangle(0, [1.0, 0.0, 0.0], 3600.1, View::Mean)
            .is_none());
    }

    #[test]
    fn compensated_streamfunction_retains_small_transport_and_normal_continuity() {
        let psi = [1e9, 1e9, 1e9 + 0.3, 1e9 + 0.3];
        let f = file([psi, psi], [0.0; 4], [0.0; 2]);
        let mut engine = MeshTracer::new(topology(true), 0.0, 1, 0.0);
        engine.load_day(&bytes(&f)).unwrap();
        // At the shared diagonal, each triangle must give the same normal
        // depth transport even though depth varies along the edge.
        for a in [0.0, 0.25, 0.5, 0.75, 1.0] {
            let left = engine
                .velocity_in_triangle(0, [1.0 - a, 0.0, a], 1800.0, View::Mean)
                .unwrap();
            let right = engine
                .velocity_in_triangle(1, [1.0 - a, a, 0.0], 1800.0, View::Mean)
                .unwrap();
            assert!((left[0] * left[2] - 0.003).abs() < 2e-9);
            assert!((left[0] * left[2] - right[0] * right[2]).abs() < 1e-12);
            assert!(left[1].abs() < 1e-12 && right[1].abs() < 1e-12);
        }
    }

    #[test]
    fn variable_depth_particle_motion_converges_without_mass_loss() {
        let mut errors = Vec::new();
        for dt in [60.0, 30.0, 15.0, 7.5] {
            let mut engine = MeshTracer::new(topology(true), 0.0, 1, 0.0);
            engine
                .load_day(&bytes(&file(
                    [[0.0, 0.0, 200.0, 200.0]; 2],
                    [0.0; 4],
                    [0.0; 2],
                )))
                .unwrap();
            assert!(engine.take_parcel(100.0, 37.0, 1.0, 0.0, Weathering::default()));
            let mut t: f64 = 0.0;
            while t < 600.0 {
                t = (t + dt).min(600.0);
                engine.step_to(t);
            }
            let (x, y, state, _) = engine.parcel_states()[0];
            // Integral H(x) dx = Q dt; H=2+x/1000, Q=2.
            let exact = ((4.0_f64 + 0.002 * 1405.0).sqrt() - 2.0) / 0.001;
            errors.push((x - exact).abs());
            assert_eq!(state, -1);
            assert!((y - 37.0).abs() < 1e-10);
            assert!((engine.balance().in_water - 1.0).abs() < 1e-12);
        }
        assert!(errors[3] < 0.002, "{errors:?}");
        assert!(
            errors.windows(2).all(|pair| pair[1] < pair[0] / 3.0),
            "{errors:?}"
        );
    }

    #[test]
    fn malformed_or_missing_transport_is_rejected_without_replacing_loaded_fields() {
        let f = file([[0.0, 0.0, 200.0, 200.0]; 2], [0.0; 4], [0.0; 2]);
        let mut engine = MeshTracer::new(topology(false), 0.0, 1, 0.0);
        engine.load_day(&bytes(&f)).unwrap();
        let mut bad = f.clone();
        bad.fields.pop();
        assert!(bad.write_to(&mut Vec::new()).is_err());
        let mut missing = f.clone();
        missing.fields.truncate(3);
        assert!(engine.load_day(&bytes(&missing)).is_err());
        let mut dry = f.clone();
        dry.fields[2].values.fill(-2.0);
        assert!(engine.load_day(&bytes(&dry)).is_err());
        let mut quantized = f.clone();
        quantized.fields[3].encoding = Encoding::QuantisedI16;
        assert!(quantized.write_to(&mut Vec::new()).is_err());
        assert_eq!(
            engine
                .velocity_in_triangle(0, [0.2, 0.3, 0.5], 0.0, View::Mean)
                .unwrap()[0],
            1.0
        );
    }

    #[test]
    fn correction_does_not_bridge_an_unpublished_time_gap() {
        let f = file([[0.0, 0.0, 200.0, 200.0]; 2], [0.0; 4], [0.0; 2]);
        let mut engine = MeshTracer::new(topology(false), 0.0, 1, 0.0);
        engine.load_day(&bytes(&f)).unwrap();
        let mut later = f;
        later.t0 = 10800;
        engine.load_day(&bytes(&later)).unwrap();
        for t in [3600.1, 5400.0, 7200.0, 10799.0] {
            assert!(engine
                .velocity_in_triangle(0, [0.2, 0.3, 0.5], t, View::Mean)
                .is_none());
        }
        assert!(engine
            .velocity_in_triangle(0, [0.2, 0.3, 0.5], 10800.0, View::Mean)
            .is_some());
    }

    #[test]
    fn corrected_advection_retraces_in_backward_mode() {
        let mut engine = MeshTracer::new(topology(false), 0.0, 1, 0.0);
        engine
            .load_day(&bytes(&file(
                [[0.0, 0.0, 200.0, 200.0]; 2],
                [0.0; 4],
                [0.0; 2],
            )))
            .unwrap();
        assert!(engine.take_parcel(100.0, 37.0, 1.0, 0.0, Weathering::default()));
        engine.step_to(600.0);
        assert!((engine.parcel_states()[0].0 - 700.0).abs() < 1e-9);
        engine.step_back_to(0.0);
        let (x, y, state, _) = engine.parcel_states()[0];
        assert_eq!(state, -1);
        assert!((x - 100.0).abs() < 1e-9 && (y - 37.0).abs() < 1e-9);
    }

    #[test]
    fn adjacent_days_keep_the_left_bubble_in_either_load_order() {
        let first = file([[0.0; 4], [0.0, 0.0, 200.0, 200.0]], [0.0; 4], [0.0; 2]);
        let mut first = first;
        // At the cross-day midpoint the transport is zero, although its two
        // endpoint values are 2 and 6 m²/s: bubble=-4 m²/s times y.
        first.fields[5].values[4..].copy_from_slice(&[0.0, 0.0, -400.0, -400.0]);
        let mut second = file([[0.0, 0.0, 600.0, 600.0]; 2], [0.0; 4], [0.0; 2]);
        second.t0 = 7200;
        for reverse in [false, true] {
            let mut engine = MeshTracer::new(topology(false), 0.0, 1, 0.0);
            for day in if reverse {
                [&second, &first]
            } else {
                [&first, &second]
            } {
                engine.load_day(&bytes(day)).unwrap();
            }
            assert!(
                engine
                    .velocity_in_triangle(0, [0.2, 0.3, 0.5], 5400.0, View::Mean)
                    .unwrap()[0]
                    .abs()
                    < 1e-12
            );
            assert!(
                (engine
                    .velocity_in_triangle(0, [0.2, 0.3, 0.5], 7200.0, View::Mean)
                    .unwrap()[0]
                    - 3.0)
                    .abs()
                    < 1e-12
            );
            assert!(engine.load_day(&bytes(&first)).is_err());
            let mut overlap = second.clone();
            overlap.t0 = 3600;
            assert!(engine.load_day(&bytes(&overlap)).is_err());
        }
    }
}
