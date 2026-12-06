use super::*;

fn close(a: f64, b: f64) {
    assert!(
        (a - b).abs() <= 2e-10 * a.abs().max(b.abs()).max(1.0),
        "{a} != {b}"
    );
}

fn scalar_total(b: &Block) -> f64 {
    b.tracer_mass().iter().flatten().sum()
}

fn ledger(b: &Block, initial: (f64, f64, f64), rep: &Report) {
    close(
        b.volume() - initial.0,
        rep.ports.iter().map(|p| p.volume_in - p.volume_out).sum(),
    );
    close(
        b.salt() - initial.1,
        rep.ports.iter().map(|p| p.salt_in - p.salt_out).sum(),
    );
    close(
        scalar_total(b) - initial.2,
        rep.ports.iter().map(|p| p.tracer_in - p.tracer_out).sum(),
    );
    for (port, layers) in rep.ports.iter().zip(&rep.port_layers) {
        close(port.volume_in, layers.iter().map(|p| p.volume_in).sum());
        close(port.volume_out, layers.iter().map(|p| p.volume_out).sum());
        close(port.salt_in, layers.iter().map(|p| p.salt_in).sum());
        close(port.salt_out, layers.iter().map(|p| p.salt_out).sum());
        close(port.tracer_in, layers.iter().map(|p| p.tracer_in).sum());
        close(port.tracer_out, layers.iter().map(|p| p.tracer_out).sum());
    }
    assert!(b
        .salt_mass()
        .iter()
        .chain(b.tracer_mass())
        .flatten()
        .all(|v| v.is_finite() && *v >= 0.0));
}

fn draining(ports: usize, dispersion: f64) -> Block {
    let params = Params {
        layers: 1,
        manning: 0.0,
        interfacial: 0.0,
        dispersion,
        ..Params::default()
    };
    let cells = vec![Cell {
        section: Section::trapezoidal(-10.0, 10.0, 0.0, 20.0),
        length: 1.0,
    }];
    let faces = (0..ports)
        .map(|p| Face {
            from: End::Cell(0),
            to: End::Port(p),
            dx: 1.0,
            azimuth: 90.0,
            prev: None,
            next: None,
        })
        .collect();
    let mut b = Block::new(params, cells, faces, ports).unwrap();
    b.set_still(0.0, &[], &[1.0]).unwrap();
    b.set_tracer(&[vec![0.25]]).unwrap();
    b
}

#[test]
fn combined_donor_budget_repairs_full_drain_and_multi_face_salt_creation() {
    for (ports, q, dispersion, old_export, water) in [
        (1, -100_000.0, 1.0, 125.0, 0.0),
        (4, -1000.0, 100.0, 140.0, 60.0),
    ] {
        let mut b = draining(ports, dispersion);
        let mut legacy = b.clone();
        let bounds = vec![Boundary::Flow { q, salinity: 0.0 }; ports];
        let tracer = vec![vec![0.0]; ports];
        let rep = b
            .advance_transport(
                0.01,
                &bounds,
                &bounds,
                (0.0, 0.0),
                (0.0, 0.0),
                &tracer,
                &tracer,
            )
            .unwrap();
        let old_api = legacy.advance(0.01, &bounds, &bounds, (0.0, 0.0), (0.0, 0.0));
        assert_eq!(rep, old_api); // both APIs use exactly one corrected path
        close(b.volume(), water);
        close(b.salt(), 0.0);
        close(scalar_total(&b), 0.0);
        close(rep.ports.iter().map(|p| p.salt_out).sum(), 100.0);
        close(rep.ports.iter().map(|p| p.tracer_out).sum(), 25.0);
        ledger(&b, (100.0, 100.0, 25.0), &rep);
        // Historical floor: initial100 - old_export is clipped to0. Its
        // ledger therefore creates25 (drain) or40 (aggregate fan-out).
        let old_final = (100.0_f64 - old_export).max(0.0);
        close(
            old_final + old_export - 100.0,
            if ports == 1 { 25.0 } else { 40.0 },
        );
    }
}

#[test]
fn inactive_limiter_agrees_with_the_original_face_formula() {
    let mut b = draining(1, 1.0);
    let bounds = [Boundary::Flow {
        q: -100.0,
        salinity: 0.0,
    }];
    let rep = b.advance(0.01, &bounds, &bounds, (0.0, 0.0), (0.0, 0.0));
    // Old arithmetic: advected1 + dispersed1 at initial concentration1.
    close(b.volume(), 99.0);
    close(b.salt(), 98.0);
    close(rep.ports[0].salt_out, 2.0);
    ledger(&b, (100.0, 100.0, 25.0), &rep);
}

#[test]
fn constant_dye_is_preserved_with_active_aggregate_dispersion_limiter() {
    let mut b = draining(4, 100.0);
    b.set_tracer(&[vec![2.0]]).unwrap();
    let bounds = vec![
        Boundary::Flow {
            q: -1000.0,
            salinity: 1.0
        };
        4
    ];
    let dye = vec![vec![2.0]; 4];
    let rep = b
        .advance_transport(0.01, &bounds, &bounds, (0.0, 0.0), (0.0, 0.0), &dye, &dye)
        .unwrap();
    close(b.salinities()[0][0], 1.0);
    close(b.tracer()[0][0], 2.0);
    ledger(&b, (100.0, 100.0, 200.0), &rep);
}

#[test]
fn layer_port_ledgers_keep_counterflows_and_their_reversal() {
    let params = Params {
        layers: 2,
        manning: 0.0,
        interfacial: 0.0,
        ..Params::default()
    };
    let mut b = channel(
        params,
        vec![Section::trapezoidal(-10.0, 10.0, 0.0, 20.0)],
        100.0,
        90.0,
    );
    b.set_still(0.0, &[-5.0], &[1.0, 1.0]).unwrap();
    b.set_tracer(&[vec![0.25, 0.75]]).unwrap();
    let bounds = vec![
        Boundary::Level {
            level: 0.0,
            interfaces: vec![-5.0],
            salinity: vec![1.0, 1.0]
        };
        2
    ];
    let dye = vec![vec![0.25, 0.75]; 2];
    for direction in [1.0, -1.0] {
        b.u.fill(vec![direction, -direction]);
        let initial = (b.volume(), b.salt(), scalar_total(&b));
        let rep = b
            .advance_transport(0.1, &bounds, &bounds, (0.0, 0.0), (0.0, 0.0), &dye, &dye)
            .unwrap();
        let p = &rep.port_layers[0];
        if direction > 0.0 {
            assert!(p[0].volume_in > 0.0 && p[1].volume_out > 0.0);
        } else {
            assert!(p[0].volume_out > 0.0 && p[1].volume_in > 0.0);
        }
        assert!(rep.ports[0].volume_in > 0.0 && rep.ports[0].volume_out > 0.0);
        ledger(&b, initial, &rep);
    }
}

#[test]
fn dye_shares_vertical_exchanges_without_affecting_hydraulics_and_clone_restarts() {
    let params = Params {
        layers: 3,
        entrainment: 0.01,
        exchange: 0.01,
        instability_exchange: 0.02,
        dispersion: 10.0,
        ..Params::default()
    };
    let mut b = channel(
        params,
        vec![Section::trapezoidal(-12.0, 10.0, 0.0, 20.0); 3],
        100.0,
        90.0,
    );
    b.set_still(0.0, &[-3.0, -7.0], &[1.0, 10.0, 30.0]).unwrap();
    b.u.fill(vec![0.5, -0.2, 0.1]);
    b.set_tracer(&vec![vec![0.25, 2.5, 7.5]; 3]).unwrap();
    let saved = b.clone();
    let mut no_dye = b.clone();
    no_dye.set_tracer(&vec![vec![0.0; 3]; 3]).unwrap();
    let closed = vec![Boundary::Closed; 2];
    let zero = vec![vec![0.0; 3]; 2];
    let initial = (b.volume(), b.salt(), scalar_total(&b));
    let rep = b
        .advance_transport(10.0, &closed, &closed, (3.0, 1.0), (3.0, 1.0), &zero, &zero)
        .unwrap();
    no_dye.advance(10.0, &closed, &closed, (3.0, 1.0), (3.0, 1.0));
    assert_eq!(b.areas(), no_dye.areas());
    assert_eq!(b.salt_mass(), no_dye.salt_mass());
    assert_eq!(b.velocities(), no_dye.velocities());
    for (s, d) in b
        .salt_mass()
        .iter()
        .flatten()
        .zip(b.tracer_mass().iter().flatten())
    {
        close(*s * 0.25, *d);
    }
    assert_ne!(b.areas(), saved.areas());
    ledger(&b, initial, &rep);
    let mut restored = saved;
    let replay = restored
        .advance_transport(10.0, &closed, &closed, (3.0, 1.0), (3.0, 1.0), &zero, &zero)
        .unwrap();
    assert_eq!(rep, replay);
    assert_eq!(b.tracer_mass(), restored.tracer_mass());
    assert_eq!(b.salt_mass(), restored.salt_mass());
    assert_eq!(b.velocities(), restored.velocities());
}

#[test]
fn invalid_transport_inputs_are_refused_without_mutation_and_zero_step_is_noop() {
    let b = draining(1, 1.0);
    let bounds = [Boundary::Flow {
        q: -1.0,
        salinity: 0.0,
    }];
    for bad in [
        vec![],
        vec![vec![]],
        vec![vec![-1.0]],
        vec![vec![f64::NAN]],
        vec![vec![f64::INFINITY]],
    ] {
        let mut trial = b.clone();
        assert!(trial
            .advance_transport(
                1.0,
                &bounds,
                &bounds,
                (0.0, 0.0),
                (0.0, 0.0),
                &bad,
                &[vec![0.0]]
            )
            .is_err());
        assert_eq!(trial.areas(), b.areas());
        assert_eq!(trial.tracer_mass(), b.tracer_mass());
        assert_eq!(trial.velocities(), b.velocities());
        assert!(trial.set_tracer(&bad).is_err());
        assert_eq!(trial.tracer_mass(), b.tracer_mass());
    }
    for dt in [-1.0, f64::NAN, f64::INFINITY] {
        assert!(b
            .clone()
            .try_advance(dt, &bounds, &bounds, (0.0, 0.0), (0.0, 0.0))
            .is_err());
    }
    assert!(b
        .clone()
        .try_advance(1.0, &[], &[], (0.0, 0.0), (0.0, 0.0))
        .is_err());
    let mut trial = b.clone();
    let rep = trial
        .try_advance(0.0, &bounds, &bounds, (0.0, 0.0), (0.0, 0.0))
        .unwrap();
    assert_eq!(rep.substeps, 0);
    assert_eq!(trial.tracer_mass(), b.tracer_mass());
    assert_eq!(trial.areas(), b.areas());
}

#[test]
fn constructor_and_profile_validation_reject_nonfinite_and_unordered_values() {
    let b = draining(1, 0.0);
    for courant in [0.0, -1.0, 1.01, f64::NAN, f64::INFINITY] {
        let p = Params {
            courant,
            ..b.params.clone()
        };
        assert!(Block::new(p, b.cells.clone(), b.faces.clone(), 1).is_err());
    }
    let mut cells = b.cells.clone();
    cells[0].length = f64::INFINITY;
    assert!(Block::new(b.params.clone(), cells, b.faces.clone(), 1).is_err());
    let mut faces = b.faces.clone();
    faces[0].dx = f64::INFINITY;
    assert!(Block::new(b.params.clone(), b.cells.clone(), faces, 1).is_err());
    let mut trial = b.clone();
    assert!(trial.set_still(f64::NAN, &[], &[1.0]).is_err());
    assert!(trial.set_cell(0, &[1.0], &[-1.0]).is_err());
    assert_eq!(trial.areas(), b.areas());
    assert!(!valid_stack(0.0, &[-5.0, -1.0], &[1.0, 2.0, 3.0], 3));
}

#[test]
fn nearly_dry_layers_expose_and_conservatively_export_their_raw_inventories() {
    let mut b = draining(1, 0.0);
    b.set_cell(0, &[1e-12], &[100.0]).unwrap();
    b.set_tracer(&[vec![20.0]]).unwrap();
    assert!(b.salt_mass()[0][0] > 0.0 && b.tracer_mass()[0][0] > 0.0);
    let bounds = [Boundary::Flow {
        q: -1.0,
        salinity: 0.0,
    }];
    let rep = b.advance(0.01, &bounds, &bounds, (0.0, 0.0), (0.0, 0.0));
    assert_eq!(b.salt_mass()[0][0], 0.0);
    assert_eq!(b.tracer_mass()[0][0], 0.0);
    assert!((rep.ports[0].salt_out - 1e-10).abs() < 1e-24);
    assert!((rep.ports[0].tracer_out - 2e-11).abs() < 1e-24);
}

/// A straight channel of `n` cells of `dx` from a port at its start (port 0,
/// upstream) to a port at its end (port 1), along `azimuth`.
fn channel(params: Params, sections: Vec<Section>, dx: f64, azimuth: f64) -> Block {
    let n = sections.len();
    let cells = sections
        .into_iter()
        .map(|section| Cell {
            section,
            length: dx,
        })
        .collect();
    let mut faces = Vec::with_capacity(n + 1);
    for i in 0..=n {
        let from = if i == 0 {
            End::Port(0)
        } else {
            End::Cell(i - 1)
        };
        let to = if i == n { End::Port(1) } else { End::Cell(i) };
        faces.push(Face {
            from,
            to,
            dx: if i == 0 || i == n { 0.5 * dx } else { dx },
            azimuth,
            prev: i.checked_sub(1),
            next: if i < n { Some(i + 1) } else { None },
        });
    }
    Block::new(params, cells, faces, 2).expect("a valid channel")
}

#[test]
fn density_gives_the_equations_check_values() {
    assert!((density(0.0, 5.0) - 999.966_75).abs() < 1e-4);
    assert!((density(35.0, 5.0) - 1_027.675_47).abs() < 1e-4);
    assert!((density(35.0, 25.0) - 1_023.343_06).abs() < 1e-4);
}

#[test]
fn still_layers_over_an_uneven_bed_stay_still() {
    // Three layers over a bed rising from 12 m to 3 m below the surface: the
    // lowest layer is dry where the bed is above its interface.
    let params = Params {
        layers: 3,
        ..Params::default()
    };
    let n = 30;
    let sections = (0..n)
        .map(|i| Section::trapezoidal(-12.0 + 9.0 * i as f64 / (n - 1) as f64, 50.0, 2.0, 20.0))
        .collect();
    let mut b = channel(params, sections, 200.0, 0.0);
    b.set_still(0.0, &[-2.0, -6.0], &[1.0, 15.0, 30.0]).unwrap();
    let (v0, s0) = (b.volume(), b.salt());
    let closed = vec![Boundary::Closed, Boundary::Closed];
    b.advance(86_400.0, &closed, &closed, (0.0, 0.0), (0.0, 0.0));
    let umax = b
        .velocities()
        .iter()
        .flatten()
        .fold(0.0_f64, |a, v| a.max(v.abs()));
    assert!(umax < 1e-9, "the water moved: {umax} m/s");
    assert!((b.volume() - v0).abs() < 1e-6 * v0 && (b.salt() - s0).abs() < 1e-6 * s0);
    // The lowest layer holds no water where the bed is above its interface.
    assert!(b.areas()[n - 1][2] < 1e-9 && b.areas()[0][2] > 0.0);
}

/// The wedge's toe, m from the mouth: the farthest cell centre from the end
/// (`n` cells of `dx`) whose lower layer is thicker than `h`.
fn toe(b: &Block, dx: f64, width: f64, h: f64) -> f64 {
    let n = b.areas().len();
    (0..n)
        .filter(|&i| b.areas()[i][1] / width > h)
        .map(|i| (n - i) as f64 * dx - 0.5 * dx)
        .fold(0.0, f64::max)
}

/// Schijf and Schönfeld's arrested wedge (1953, p. 324), the river's layer
/// `h = h1/H` as a fraction of the depth: the distance from the mouth,
/// `(H / (c F0²)) (f(h) − f(hc))` (the design's section 4).
fn wedge_x(depth: f64, ci: f64, f0: f64, h: f64) -> f64 {
    let f = |h: f64| h.powi(4) / 4.0 - h.powi(5) / 5.0 - f0 * f0 * h + f0 * f0 * h * h / 2.0;
    depth / (ci * f0 * f0) * (f(h) - f(f0.powf(2.0 / 3.0)))
}

#[test]
fn an_arrested_wedge_is_as_long_as_schijf_and_schonfeld_say() {
    // A flat, rectangular channel 16 m deep: a river over a still wedge of
    // sea water, no mixing, the river's layer at its critical thickness at
    // the mouth (Schijf and Schönfeld's condition there). The channel is wide,
    // so its banks hold the river's layer by nothing worth counting; the bed's
    // friction damps the wedge's settling and, the wedge being still once
    // settled, leaves its length alone. Schijf and Schönfeld's closed form
    // leaves the surface's own slope out: kept, with the depth held at the
    // mouth, the toe stands in deeper water and the wedge is longer, by 3.2%
    // for sea water of salinity 33 and 0.8% for 8 (integrating their two
    // equations, FDMR, 1 Dec 2026). So the check is at salinity 8.
    let (depth, width, dx, s_sea): (f64, f64, f64, f64) = (16.0, 5000.0, 100.0, 8.0);
    let params = Params {
        layers: 2,
        manning: 0.025,
        interfacial: 1e-3,
        ..Params::default()
    };
    let ci = params.interfacial;
    let eps = 1.0 - density(0.0, params.temperature) / density(s_sea, params.temperature);
    let f0: f64 = 0.2;
    let q = f0 * (eps * G * depth.powi(3)).sqrt() * width;
    let length = depth / (4.0 * ci)
        * (0.2 / (f0 * f0) - 2.0 + 3.0 * f0.powf(2.0 / 3.0) - 1.2 * f0.powf(4.0 / 3.0));
    assert!(
        (wedge_x(depth, ci, f0, 1.0) / length - 1.0).abs() < 1e-9,
        "the two forms of the length agree"
    );
    let n = (1.3 * length / dx) as usize;
    let sections = vec![Section::rectangular(-depth, width, 2.0 * depth); n];
    let mut b = channel(params, sections, dx, 90.0);
    // Start from their profile.
    let hc = depth * f0.powf(2.0 / 3.0);
    for i in 0..n {
        let x = (n - i) as f64 * dx - 0.5 * dx;
        let (mut lo, mut hi) = (f0.powf(2.0 / 3.0), 1.0);
        if x >= length {
            lo = 1.0;
        } else {
            for _ in 0..60 {
                let m = f64::midpoint(lo, hi);
                if wedge_x(depth, ci, f0, m) < x {
                    lo = m;
                } else {
                    hi = m;
                }
            }
        }
        let h2 = depth * (1.0 - lo);
        b.set_cell(i, &[(depth - h2) * width, h2 * width], &[0.0, s_sea])
            .unwrap();
    }
    let bounds = vec![
        Boundary::Flow { q, salinity: 0.0 },
        Boundary::Level {
            level: 0.0,
            interfaces: vec![-hc],
            salinity: vec![0.0, s_sea],
        },
    ];
    let mut last = f64::NAN;
    for day in 0..12 {
        b.advance(86_400.0, &bounds, &bounds, (0.0, 0.0), (0.0, 0.0));
        let now = toe(&b, dx, width, 0.01 * depth);
        if day >= 3 && (now - last).abs() < 0.5 * dx {
            break;
        }
        last = now;
    }
    // The toe (where the wedge is 1% of the depth: 19 m short of where it
    // ends) within 2%, and the interface where the wedge is a fifth of the
    // depth within 3%.
    let got = toe(&b, dx, width, 0.01 * depth);
    assert!(
        (got / length - 1.0).abs() < 0.02,
        "toe at {got:.0} m, Schijf and Schönfeld's {length:.0} m"
    );
    let fifth = toe(&b, dx, width, 0.2 * depth);
    let want = wedge_x(depth, ci, f0, 0.8);
    assert!(
        (fifth / want - 1.0).abs() < 0.03,
        "a fifth of the depth at {fifth:.0} m, theirs {want:.0} m"
    );
    // The river's layer at the mouth is near its critical thickness.
    let h1 = b.areas()[n - 1][0] / width;
    assert!(
        (h1 / hc - 1.0).abs() < 0.1,
        "upper layer at the mouth {h1:.2} m, critical {hc:.2} m"
    );
}

#[test]
fn water_and_salt_crossing_the_ports_balance_what_the_block_holds() {
    // Three layers under a tide at one end and a river's node at the other,
    // with the wind, entrainment, exchange and dispersion on.
    let params = Params {
        layers: 3,
        entrainment: 1e-4,
        exchange: 1e-5,
        instability_exchange: 1e-3,
        dispersion: 300.0,
        ..Params::default()
    };
    let n = 40;
    let sections = (0..n)
        .map(|i| {
            Section::trapezoidal(
                -14.0 + 6.0 * f64::from(i) / f64::from(n - 1),
                200.0,
                3.0,
                20.0,
            )
        })
        .collect();
    let mut b = channel(params, sections, 250.0, 60.0);
    b.set_still(0.0, &[-3.0, -7.0], &[2.0, 12.0, 25.0]).unwrap();
    let (v0, s0) = (b.volume(), b.salt());
    let mut vin = 0.0;
    let mut sin = 0.0;
    let tide = |t: f64| 0.8 * (2.0 * std::f64::consts::PI * t / 44_712.0).sin();
    let sea = |t: f64| Boundary::Level {
        level: tide(t),
        interfaces: vec![tide(t) - 2.0, -8.0],
        salinity: vec![10.0, 25.0, 32.0],
    };
    let node = |t: f64| Boundary::Level {
        level: 0.3 * tide(t - 3600.0),
        interfaces: vec![-99.0, -99.0],
        salinity: vec![0.2, 0.2, 0.2],
    };
    for i in 0..48 {
        let (t0, t1) = (f64::from(i) * 1800.0, f64::from(i + 1) * 1800.0);
        let rep = b.advance(
            1800.0,
            &[node(t0), sea(t0)],
            &[node(t1), sea(t1)],
            (6.0, -3.0),
            (8.0, -2.0),
        );
        for p in &rep.ports {
            vin += p.volume_in - p.volume_out;
            sin += p.salt_in - p.salt_out;
        }
    }
    let dv = b.volume() - v0;
    let ds = b.salt() - s0;
    assert!(
        (dv - vin).abs() < 1e-9 * v0,
        "water: held {dv:.3}, crossed {vin:.3} m3"
    );
    assert!(
        (ds - sin).abs() < 1e-9 * s0,
        "salt: held {ds:.3}, crossed {sin:.3}"
    );
    assert!(vin.abs() > 0.0 && sin.abs() > 0.0, "something crossed");
}

/// The level difference along a closed channel under a steady wind, averaged
/// over its last day: (top layer's surface, the first interface).
fn set_up(layers: usize, interfaces: &[f64], salinity: &[f64], speed: f64) -> (f64, f64, Block) {
    let params = Params {
        layers,
        manning: 0.03,
        interfacial: 2e-3,
        ..Params::default()
    };
    let n = 25;
    let sections = vec![Section::rectangular(-6.0, 100.0, 12.0); n];
    let mut b = channel(params, sections, 200.0, 45.0);
    b.set_still(0.0, interfaces, salinity).unwrap();
    let closed = vec![Boundary::Closed, Boundary::Closed];
    // Blowing toward the north-east, along the channel; turned on over a day.
    let w = speed / 2f64.sqrt();
    b.advance(86_400.0, &closed, &closed, (0.0, 0.0), (w, w));
    for _ in 0..3 {
        b.advance(86_400.0, &closed, &closed, (w, w), (w, w));
    }
    let (mut ds, mut di) = (0.0, 0.0);
    let k = 48;
    for _ in 0..k {
        b.advance(1800.0, &closed, &closed, (w, w), (w, w));
        let lv = b.levels();
        ds += lv[n - 1][0] - lv[0][0];
        if layers > 1 {
            di += lv[n - 1][1] - lv[0][1];
        }
    }
    (ds / f64::from(k), di / f64::from(k), b)
}

#[test]
fn the_wind_sets_up_a_single_layer_as_its_stress_over_the_depth_says() {
    let speed: f64 = 10.0;
    let (ds, _, b) = set_up(1, &[], &[0.0], speed);
    let tau = 1.2 * (0.8 + 0.065 * speed) * 1e-3 * speed * speed;
    let rho = density(0.0, b.params.temperature);
    // Steady and still: g dη/dx = τ / (ρ h) over the channel's 24 faces between centres.
    let want = tau / (rho * G * 6.0) * 24.0 * 200.0;
    assert!(
        (ds / want - 1.0).abs() < 0.05,
        "set-up {ds:.4} m, wanted {want:.4} m"
    );
}

#[test]
fn the_wind_pushes_only_the_top_layer_and_tilts_the_interface_against_it() {
    // A fresh layer 2 m thick over salt water: the wind piles the top layer
    // downwind, and the interface sinks there, by r/eps times the surface.
    let speed: f64 = 5.0;
    let (ds, di, b) = set_up(2, &[-2.0], &[0.0, 30.0], speed);
    let tau = 1.2 * (0.8 + 0.065 * speed) * 1e-3 * speed * speed;
    let t = b.params.temperature;
    let (r1, r2) = (density(0.0, t), density(30.0, t));
    let want = tau / (r1 * G * 2.0) * 24.0 * 200.0;
    assert!(
        (ds / want - 1.0).abs() < 0.1,
        "surface set-up {ds:.5} m, wanted {want:.5} m"
    );
    let eps = 1.0 - r1 / r2;
    let want_i = -(1.0 - eps) / eps * want;
    assert!(
        (di / want_i - 1.0).abs() < 0.15,
        "interface {di:.4} m, wanted {want_i:.4} m"
    );
}

#[test]
fn no_salt_crosses_an_interface_unless_a_law_moves_it() {
    // Numerical mixing across the interfaces (Ralston et al. 2017,
    // ref:ralston2017mixing): with entrainment and exchange off, a tide
    // sloshing two layers to and fro over an uneven bed moves no salt between
    // them. Each layer keeps its own salinity to round-off; salt is carried
    // only along its layer.
    let params = Params {
        layers: 2,
        interfacial: 5e-4,
        ..Params::default()
    };
    let n = 30;
    let sections = (0..n)
        .map(|i| {
            Section::trapezoidal(
                -16.0 + 4.0 * f64::from(i) / f64::from(n - 1),
                300.0,
                2.0,
                25.0,
            )
        })
        .collect();
    let mut b = channel(params, sections, 300.0, 90.0);
    b.set_still(0.0, &[-6.0], &[0.5, 30.0]).unwrap();
    let tide = |t: f64| 0.9 * (2.0 * std::f64::consts::PI * t / 44_712.0).sin();
    let sea = |t: f64| Boundary::Level {
        level: tide(t),
        interfaces: vec![-6.0],
        salinity: vec![0.5, 30.0],
    };
    let river = Boundary::Flow {
        q: 300.0,
        salinity: 0.5,
    };
    for i in 0..48 {
        let (t0, t1) = (f64::from(i) * 1800.0, f64::from(i + 1) * 1800.0);
        b.advance(
            1800.0,
            &[river.clone(), sea(t0)],
            &[river.clone(), sea(t1)],
            (0.0, 0.0),
            (0.0, 0.0),
        );
    }
    for (c, s) in b.salinities().iter().enumerate() {
        let a = &b.areas()[c];
        assert!(
            (s[0] - 0.5).abs() < 1e-9,
            "cell {c}: upper layer at {}",
            s[0]
        );
        if a[1] > 1e-3 {
            assert!(
                (s[1] - 30.0).abs() < 1e-9,
                "cell {c}: lower layer at {}",
                s[1]
            );
        }
    }
}
