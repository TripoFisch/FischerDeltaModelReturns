//! Admission, exact accepted-water bridge and native transaction contracts.
use super::barotropic_midpoint::{Graph, SolverOptions, State};
use super::*;

fn channel(widths: &[f64]) -> Block {
    let cells: Vec<_> = widths
        .iter()
        .enumerate()
        .map(|(i, &w)| Cell {
            section: Section::rectangular(-10.0, w, 12.0),
            length: 2.0 + i as f64,
        })
        .collect();
    let mut faces = vec![Face {
        from: End::Port(0),
        to: End::Cell(0),
        dx: 1.0,
        azimuth: 0.0,
        prev: None,
        next: None,
    }];
    for c in 1..cells.len() {
        faces.push(Face {
            from: End::Cell(c - 1),
            to: End::Cell(c),
            dx: 2.5,
            azimuth: 0.0,
            prev: None,
            next: None,
        });
    }
    faces.push(Face {
        from: End::Cell(cells.len() - 1),
        to: End::Port(1),
        dx: 1.5,
        azimuth: 0.0,
        prev: None,
        next: None,
    });
    let mut b = Block::new(
        Params {
            layers: 1,
            manning: 0.0,
            interfacial: 0.0,
            ..Params::default()
        },
        cells,
        faces,
        2,
    )
    .unwrap();
    b.set_still(0.0, &[], &[7.0]).unwrap();
    b
}

fn config() -> MidpointConfig {
    MidpointConfig {
        reference_level_m: 0.0,
        horizon_s: 10.0,
        relative_tolerance: 0.02,
        absolute_tolerance: 1e-12,
        initial_step_s: 0.05,
        minimum_step_s: 1e-10,
        max_trials: 100_000,
        norm_reference_level_m: Some(0.01),
        solver: SolverOptions::default(),
    }
}

fn levels(left: f64, right: f64) -> Vec<Boundary> {
    [left, right]
        .into_iter()
        .map(|level| Boundary::Level {
            level,
            interfaces: vec![],
            salinity: vec![7.0],
        })
        .collect()
}

fn step(b: &mut Block, dt: f64, a: &[Boundary], z: &[Boundary]) -> Result<Report, BlockError> {
    b.advance_midpoint_transport(
        dt,
        a,
        z,
        (0.0, 0.0),
        (0.0, 0.0),
        &[vec![1.5], vec![1.5]],
        &[vec![1.5], vec![1.5]],
    )
}

fn unchanged(a: &Block, b: &Block) {
    assert_eq!(format!("{a:?}"), format!("{b:?}"));
}
fn close(a: f64, b: f64) {
    assert!(
        (a - b).abs() <= 1e-10 + 1e-10 * a.abs().max(b.abs()),
        "{a} != {b}"
    );
}

#[test]
fn closed_single_cell_null_mode_retains_water_and_dye() {
    let mut b = channel(&[2.0]);
    b.set_tracer(&[vec![1.5]]).unwrap();
    let closed = vec![Boundary::Closed; 2];
    b.configure_midpoint(config(), &closed).unwrap();
    let before = (b.area.clone(), b.salt.clone(), b.tracer.clone());
    let r = step(&mut b, 0.3, &closed, &closed).unwrap();
    assert_eq!(before, (b.area.clone(), b.salt.clone(), b.tracer.clone()));
    assert_eq!(r.ports, vec![Totals::default(); 2]);
    assert!(r.substeps > 0);
    assert_eq!(b.midpoint_config().unwrap().elapsed_s, 0.3);
}

#[test]
fn actual_half_midpoints_and_shared_operator_amounts_match() {
    let mut b = channel(&[2.0]);
    let mut c = config();
    c.initial_step_s = 0.02;
    c.relative_tolerance = 100.0;
    let a = levels(0.0, 0.0);
    let z = levels(0.002, 0.0);
    b.configure_midpoint(c, &a).unwrap();
    let g = Graph::new(b.midpoint_config().unwrap().coefficients).unwrap();
    let first = g
        .midpoint(
            &State {
                eta: vec![0.0],
                velocity: vec![0.0; 2],
            },
            0.01,
            &[0.0005, 0.0],
            &[0.0],
            SolverOptions::default(),
        )
        .unwrap();
    let second = g
        .midpoint(
            &first.state,
            0.01,
            &[0.0015, 0.0],
            &[0.0],
            SolverOptions::default(),
        )
        .unwrap();
    let r = step(&mut b, 0.02, &a, &z).unwrap();
    assert_eq!(r.substeps, 2);
    let audit = b.midpoint_audit().unwrap();
    assert_eq!(audit.last_midpoint_head_m, vec![Some(0.0015), Some(0.0)]);
    for f in 0..2 {
        close(b.u[f][0], second.state.velocity[f]);
        close(
            audit.face_amount_m3[f],
            first.face_amount[f] + second.face_amount[f],
        );
    }
    close(b.levels()[0][0], second.state.eta[0]);
    close(audit.work, first.boundary_work + second.boundary_work);
}

#[test]
fn unequal_storage_constant_concentrations_and_port_ledgers_close() {
    let mut b = channel(&[2.0, 3.0]);
    b.set_tracer(&[vec![1.5], vec![1.5]]).unwrap();
    let a = levels(0.002, -0.001);
    b.configure_midpoint(config(), &a).unwrap();
    let before = [b.volume(), b.salt(), b.tracer_mass().iter().flatten().sum()];
    let r = step(&mut b, 0.1, &a, &a).unwrap();
    for c in 0..2 {
        let v = b.area[c][0] * b.cells[c].length;
        close(b.salt[c][0] / v, 7.0);
        close(b.tracer[c][0] / v, 1.5);
    }
    let after = [b.volume(), b.salt(), b.tracer_mass().iter().flatten().sum()];
    let net = r.ports.iter().fold([0.0; 3], |mut x, p| {
        x[0] += p.volume_in - p.volume_out;
        x[1] += p.salt_in - p.salt_out;
        x[2] += p.tracer_in - p.tracer_out;
        x
    });
    for k in 0..3 {
        close(after[k] - before[k], net[k]);
    }
}

#[test]
fn passive_dye_does_not_change_hydraulics_or_adaptive_clock() {
    let mut a = channel(&[2.0, 3.0]);
    let bounds = levels(0.002, -0.001);
    a.configure_midpoint(config(), &bounds).unwrap();
    let mut b = a.clone();
    b.set_tracer(&[vec![0.1], vec![2.0]]).unwrap();
    for _ in 0..4 {
        let ra = step(&mut a, 0.1, &bounds, &bounds).unwrap();
        let rb = step(&mut b, 0.1, &bounds, &bounds).unwrap();
        assert_eq!(a.area, b.area);
        assert_eq!(a.u, b.u);
        assert_eq!(a.q, b.q);
        assert_eq!(a.salt, b.salt);
        assert_eq!(ra.substeps, rb.substeps);
        assert_eq!(a.midpoint_audit(), b.midpoint_audit());
    }
}

#[test]
fn configuration_refuses_full_knot_nonrectangular_and_unsupported_physics() {
    let mut b = channel(&[2.0]);
    b.cells[0].section = Section::new(
        vec![-10.0, -5.0, 0.0],
        vec![2.0, 3.0, 2.0],
        vec![2.0, 12.0, 22.0],
    )
    .unwrap();
    let before = b.clone();
    assert!(b.configure_midpoint(config(), &levels(0.0, 0.0)).is_err());
    unchanged(&b, &before);
    for kind in 0..4 {
        let mut b = channel(&[2.0]);
        match kind {
            0 => b.params.dispersion = 1.0,
            1 => b.params.manning = 0.01,
            2 => b.params.layers = 2,
            _ => b.set_transport_scheme(TransportScheme::LimitedLinearMinmod),
        }
        let before = b.clone();
        assert!(b.configure_midpoint(config(), &levels(0.0, 0.0)).is_err());
        unchanged(&b, &before);
    }
}

#[test]
fn public_layer_count_cannot_relabel_multilayer_arrays() {
    let seed = channel(&[2.0]);
    let mut b = Block::new(
        Params {
            layers: 2,
            ..seed.params.clone()
        },
        seed.cells.clone(),
        seed.faces.clone(),
        2,
    )
    .unwrap();
    b.set_still(0.0, &[-5.0], &[7.0, 7.0]).unwrap();
    b.params.layers = 1;
    let before = b.clone();
    assert!(b.configure_midpoint(config(), &levels(0.0, 0.0)).is_err());
    unchanged(&b, &before);
    assert!(b.set_midpoint_velocities(&[0.0, 0.0]).is_err());
    unchanged(&b, &before);
}

#[test]
fn invalid_boundaries_params_wind_and_horizon_are_transactional() {
    let mut b = channel(&[2.0]);
    let a = levels(0.0, 0.0);
    b.configure_midpoint(config(), &a).unwrap();
    let flow = vec![
        Boundary::Flow {
            q: 1.0,
            salinity: 7.0,
        },
        Boundary::Closed,
    ];
    let closed = vec![Boundary::Closed; 2];
    for z in [&flow, &closed] {
        let before = b.clone();
        assert!(step(&mut b, 0.1, &a, z).is_err());
        unchanged(&b, &before);
    }
    let before = b.clone();
    assert!(step(&mut b, 11.0, &a, &a).is_err());
    unchanged(&b, &before);
    assert!(b
        .advance_midpoint_transport(
            0.1,
            &a,
            &a,
            (1.0, 0.0),
            (0.0, 0.0),
            &[vec![0.0], vec![0.0]],
            &[vec![0.0], vec![0.0]]
        )
        .is_err());
    unchanged(&b, &before);
    b.params.courant = 0.5;
    let before = b.clone();
    assert!(step(&mut b, 0.1, &a, &a).is_err());
    unchanged(&b, &before);
}

#[test]
fn rejected_estimator_trial_cap_restores_all_state_and_hints() {
    let mut b = channel(&[2.0, 3.0]);
    let a = levels(0.01, -0.01);
    let mut c = config();
    c.max_trials = 1;
    c.relative_tolerance = 0.0;
    c.absolute_tolerance = 1e-30;
    c.initial_step_s = 0.2;
    b.configure_midpoint(c, &a).unwrap();
    let before = b.clone();
    assert!(step(&mut b, 0.2, &a, &a).is_err());
    unchanged(&b, &before);
}

#[test]
fn gross_outgoing_cannot_spend_simultaneous_incoming_water() {
    let mut b = channel(&[2.0]);
    b.set_midpoint_velocities(&[100.0, 100.0]).unwrap();
    // Endpoint continuity can remain positive while the donor exports many
    // times its inventory; pre-admission must reject that gross transfer.
    b.faces[1].dx = 1.0;
    let a = levels(0.0, 0.0);
    let mut c = config();
    c.max_trials = 1;
    c.initial_step_s = 1.0;
    b.configure_midpoint(c, &a).unwrap();
    let before = b.clone();
    assert!(step(&mut b, 1.0, &a, &a).is_err());
    unchanged(&b, &before);
}

#[test]
fn cloned_continuation_retains_horizon_budget_and_configuration() {
    let mut b = channel(&[2.0, 3.0]);
    let a = levels(0.002, -0.001);
    b.configure_midpoint(config(), &a).unwrap();
    step(&mut b, 0.13, &a, &a).unwrap();
    let mut resumed = b.clone();
    let r = step(&mut b, 0.17, &a, &a).unwrap();
    let s = step(&mut resumed, 0.17, &a, &a).unwrap();
    assert_eq!(r, s);
    unchanged(&b, &resumed);
    let scale = b.midpoint_config().unwrap().norm_scale;
    step(&mut b, 0.09, &a, &a).unwrap();
    assert_eq!(b.midpoint_config().unwrap().norm_scale, scale);
}

#[test]
fn ordinary_advance_and_hydraulic_resets_invalidate_only_research_configuration() {
    let mut b = channel(&[2.0]);
    let a = levels(0.0, 0.0);
    b.configure_midpoint(config(), &a).unwrap();
    b.set_tracer(&[vec![2.0]]).unwrap();
    assert!(b.midpoint_config().is_some());
    b.try_advance(0.1, &a, &a, (0.0, 0.0), (0.0, 0.0)).unwrap();
    assert!(b.midpoint_config().is_none());
    b.configure_midpoint(config(), &a).unwrap();
    b.set_cell(0, &[20.0], &[7.0]).unwrap();
    assert!(b.midpoint_config().is_none());
}

#[test]
fn preaccepted_amount_avoids_rate_roundtrip_and_keeps_gross_reversal() {
    let mut b = channel(&[2.0]);
    let bounds = levels(0.0, 0.0);
    let h: f64 = 10.1;
    let amount: f64 = 0.1;
    assert_ne!((amount / h * h).to_bits(), amount.to_bits());
    let mut report = empty_report_for_test();
    for sign in [1.0, -1.0] {
        let cols = vec![b.cell_column(0)];
        let pcols = vec![
            b.port_column(&bounds[0], &b.cells[0].section),
            b.port_column(&bounds[1], &b.cells[0].section),
        ];
        let amounts = vec![vec![sign * amount], vec![0.0]];
        b.transport_amounts(
            h,
            &bounds,
            &[vec![0.0], vec![0.0]],
            &cols,
            &pcols,
            vec![vec![sign * amount / h], vec![0.0]],
            &mut report,
            Some(&amounts),
        );
    }
    assert_eq!(report.ports[0].volume_in.to_bits(), amount.to_bits());
    assert_eq!(report.ports[0].volume_out.to_bits(), amount.to_bits());
}

fn empty_report_for_test() -> Report {
    Report {
        ports: vec![Totals::default(); 2],
        port_layers: vec![vec![Totals::default(); 1]; 2],
        ..Report::default()
    }
}
