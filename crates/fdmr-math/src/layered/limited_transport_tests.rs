//! Invariants through the shared production transport and advance paths.
#![allow(clippy::float_cmp)]

use super::*;

fn close(a: f64, b: f64) {
    assert!(
        (a - b).abs() <= 2e-10 * a.abs().max(b.abs()).max(1.0),
        "{a} != {b}"
    );
}

fn ring(lengths: &[f64], layers: usize) -> Block {
    let nc = lengths.len();
    let cells = lengths
        .iter()
        .map(|&length| Cell {
            section: Section::rectangular(-(layers as f64), 1.0, 10.0),
            length,
        })
        .collect();
    let faces = (0..nc)
        .map(|c| Face {
            from: End::Cell(c),
            to: End::Cell((c + 1) % nc),
            dx: 1.0,
            azimuth: 90.0,
            prev: None,
            next: None,
        })
        .collect();
    let mut b = Block::new(
        Params {
            layers,
            manning: 0.0,
            interfacial: 0.0,
            ..Params::default()
        },
        cells,
        faces,
        0,
    )
    .unwrap();
    let interfaces = (1..layers).map(|k| -(k as f64)).collect::<Vec<_>>();
    b.set_still(0.0, &interfaces, &vec![2.0; layers]).unwrap();
    b
}

fn imposed(
    b: &mut Block,
    h: f64,
    q: Vec<Vec<f64>>,
    bounds: &[Boundary],
    dye: &[Vec<f64>],
) -> Report {
    let cols = (0..b.cells.len())
        .map(|c| b.cell_column(c))
        .collect::<Vec<_>>();
    let pcols = bounds
        .iter()
        .enumerate()
        .map(|(p, bound)| {
            let f = &b.faces[b.port_face[p]];
            let ((End::Cell(c), _) | (_, End::Cell(c))) = (f.from, f.to) else {
                unreachable!()
            };
            b.port_column(bound, &b.cells[c].section)
        })
        .collect::<Vec<_>>();
    let mut report = Report {
        ports: vec![Totals::default(); b.ports],
        port_layers: vec![vec![Totals::default(); b.params.layers]; b.ports],
        ..Report::default()
    };
    b.transport(h, bounds, dye, &cols, &pcols, q, &mut report);
    report
}

fn inventories(b: &Block) -> [f64; 3] {
    [b.volume(), b.salt(), b.tracer.iter().flatten().sum()]
}

fn closure(b: &Block, initial: [f64; 3], report: &Report) {
    let net = [
        report
            .ports
            .iter()
            .map(|p| p.volume_in - p.volume_out)
            .sum::<f64>(),
        report
            .ports
            .iter()
            .map(|p| p.salt_in - p.salt_out)
            .sum::<f64>(),
        report
            .ports
            .iter()
            .map(|p| p.tracer_in - p.tracer_out)
            .sum::<f64>(),
    ];
    for ((now, before), crossing) in inventories(b).into_iter().zip(initial).zip(net) {
        close(now - before, crossing);
    }
    assert!(b
        .salt
        .iter()
        .chain(&b.tracer)
        .flatten()
        .all(|v| v.is_finite() && *v >= 0.0));
}

fn bits(a: &[Vec<f64>], b: &[Vec<f64>]) {
    assert_eq!(a.len(), b.len());
    for (aa, bb) in a.iter().zip(b) {
        assert_eq!(aa.len(), bb.len());
        for (x, y) in aa.iter().zip(bb) {
            assert_eq!(x.to_bits(), y.to_bits());
        }
    }
}

fn state_bits(a: &Block, b: &Block, dye: bool) {
    bits(&a.area, &b.area);
    bits(&a.salt, &b.salt);
    bits(&a.u, &b.u);
    bits(&a.q, &b.q);
    bits(&a.guess, &b.guess);
    if dye {
        bits(&a.tracer, &b.tracer);
    }
}

#[test]
fn rational_nonuniform_two_outgoing_strips_and_exhaustion_use_accepted_water() {
    // Independent review oracle: volumes(2,10,18), C(0,2,5), b=3/14.
    for (left, right, scale, expected) in [
        (3.0, 6.0, 1.0, [15.0 / 4.0, 102.0 / 7.0, 47.0 / 28.0]),
        (4.0, 6.0, 1.0, [38.0 / 7.0, 102.0 / 7.0, 0.0]),
        (4.0, 6.0, 10.0, [38.0 / 7.0, 102.0 / 7.0, 0.0]),
    ] {
        for reversed in [false, true] {
            let mut b = ring(&[2.0, 10.0, 18.0], 1);
            for (c, salinity) in [0.0, 2.0, 5.0].into_iter().enumerate() {
                b.set_cell(c, &[1.0], &[salinity]).unwrap();
            }
            b.set_tracer(&[vec![0.0], vec![0.5], vec![1.25]]).unwrap();
            b.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
            let mut q = vec![vec![-left * scale], vec![right * scale], vec![0.0]];
            if reversed {
                for (f, flow) in b.faces.iter_mut().zip(&mut q) {
                    std::mem::swap(&mut f.from, &mut f.to);
                    f.azimuth += 180.0;
                    flow[0] = -flow[0];
                }
            }
            let initial = inventories(&b);
            let report = imposed(&mut b, 1.0, q, &[], &[]);
            close(b.salt[0][0], expected[0]);
            close(b.salt[2][0] - 90.0, expected[1]);
            close(b.salt[1][0], expected[2]);
            for c in 0..3 {
                close(b.tracer[c][0], 0.25 * b.salt[c][0]);
            }
            close(b.area[1][0] * 10.0, 10.0 - left - right);
            assert_eq!(report.transport.salt.reconstructed, 1);
            assert_eq!(report.transport.tracer.reconstructed, 1);
            closure(&b, initial, &report);
        }
    }
}

#[test]
fn constant_concentration_tracks_divergent_and_convergent_nonuniform_water() {
    let mut b = ring(&[2.0, 3.0, 5.0, 7.0, 11.0], 2);
    b.set_tracer(&vec![vec![7.0; 2]; 5]).unwrap();
    b.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
    let initial = inventories(&b);
    let initial_area = b.area.clone();
    for step in 0..12 {
        let sign = if step < 6 { 1.0 } else { -1.0 };
        let q = [0.2, -0.3, 0.4, -0.1, 0.1]
            .map(|v| vec![sign * v, -sign * v])
            .to_vec();
        let mut donor = b.clone();
        donor.set_transport_scheme(TransportScheme::DonorCell);
        let r = imposed(&mut b, 0.25, q.clone(), &[], &[]);
        imposed(&mut donor, 0.25, q, &[], &[]);
        bits(&b.area, &donor.area);
        for c in 0..5 {
            for k in 0..2 {
                let volume = b.area[c][k] * b.cells[c].length;
                close(b.salt[c][k], 2.0 * volume);
                close(b.tracer[c][k], 7.0 * volume);
            }
        }
        if step == 0 {
            assert_ne!(b.area, initial_area);
            let audit = &r.transport.salt;
            assert_eq!(audit.zero_slope, 6);
            assert_eq!(audit.no_outflow, 4);
            assert_eq!(
                audit.reconstructed + audit.zero_slope + audit.no_outflow,
                10
            );
        }
        closure(&b, initial, &r);
    }
}

#[test]
fn exhaustion_roundoff_refuses_whole_partition_without_changing_water() {
    // Independent IEEE754 fixture: (0.1+0.7)*0.3 < 0.1*0.3+0.7*0.3.
    // The pre-existing limiter sums q before multiplying h. Reconstruction
    // must inspect the actual per-face accepted q*h strips, not that request.
    let held = (0.1 + 0.7) * 0.3;
    assert!(0.1 * 0.3 + 0.7 * 0.3 > held);
    let mut donor = ring(&[0.1, held, 1.0], 1);
    for (c, salinity) in [0.0, 1.0, 3.0].into_iter().enumerate() {
        donor.set_cell(c, &[1.0], &[salinity]).unwrap();
    }
    donor
        .set_tracer(&[vec![0.0], vec![0.25], vec![0.75]])
        .unwrap();
    let mut candidate = donor.clone();
    candidate.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
    let q = vec![vec![-0.1], vec![0.7], vec![0.0]];
    imposed(&mut donor, 0.3, q.clone(), &[], &[]);
    let report = imposed(&mut candidate, 0.3, q, &[], &[]);
    assert_eq!(report.transport.salt.donor_budget_fallback, 1);
    assert_eq!(report.transport.tracer.donor_budget_fallback, 1);
    state_bits(&candidate, &donor, true);
}

#[test]
fn nonzero_dispersion_and_zero_slopes_preserve_original_arithmetic_bitwise() {
    for dispersion in [0.0, 0.7] {
        let mut baseline = ring(&[2.0, 3.0, 5.0, 7.0, 11.0], 2);
        baseline.params.dispersion = dispersion;
        if dispersion > 0.0 {
            for c in 0..5 {
                baseline
                    .set_cell(c, &[1.0, 1.0], &[c as f64, 7.0 - c as f64])
                    .unwrap();
            }
        }
        baseline.set_tracer(&vec![vec![0.25, 0.5]; 5]).unwrap();
        let mut explicit = baseline.clone();
        explicit.set_transport_scheme(TransportScheme::DonorCell);
        let mut candidate = baseline.clone();
        candidate.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
        for _ in 0..8 {
            let q = vec![vec![0.1, -0.2]; 5];
            let old = imposed(&mut baseline, 0.1, q.clone(), &[], &[]);
            let selected = imposed(&mut explicit, 0.1, q.clone(), &[], &[]);
            let mut new = imposed(&mut candidate, 0.1, q, &[], &[]);
            assert_eq!(old, selected);
            state_bits(&baseline, &explicit, true);
            if dispersion > 0.0 {
                assert_eq!(new.transport.salt.dispersion_fallback, 10);
            } else {
                assert_eq!(new.transport.salt.zero_slope, 10);
            }
            new.transport = TransportAudit::default();
            assert_eq!(old, new);
            state_bits(&baseline, &candidate, true);
        }
    }
}

#[test]
fn port_fanout_drain_and_reversal_keep_exact_gross_ledgers() {
    for ports in [1, 4] {
        let cells = vec![Cell {
            section: Section::rectangular(-10.0, 10.0, 20.0),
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
        let mut donor = Block::new(
            Params {
                layers: 1,
                manning: 0.0,
                interfacial: 0.0,
                ..Params::default()
            },
            cells,
            faces,
            ports,
        )
        .unwrap();
        donor.set_still(0.0, &[], &[1.0]).unwrap();
        donor.set_tracer(&[vec![0.25]]).unwrap();
        let mut candidate = donor.clone();
        candidate.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
        for q in [-100_000.0, 20.0, -10.0] {
            let boundary = vec![Boundary::Flow { q, salinity: 2.0 }; ports];
            let dye = vec![vec![0.5]; ports];
            let initial = inventories(&candidate);
            let old = donor
                .advance_transport(
                    0.01,
                    &boundary,
                    &boundary,
                    (0.0, 0.0),
                    (0.0, 0.0),
                    &dye,
                    &dye,
                )
                .unwrap();
            let mut new = candidate
                .advance_transport(
                    0.01,
                    &boundary,
                    &boundary,
                    (0.0, 0.0),
                    (0.0, 0.0),
                    &dye,
                    &dye,
                )
                .unwrap();
            assert!(new.transport.salt.port_fallback > 0);
            closure(&candidate, initial, &new);
            new.transport = TransportAudit::default();
            assert_eq!(old, new);
            state_bits(&donor, &candidate, true);
        }
    }
}

#[test]
fn dry_duplicate_self_loop_and_junction_buffer_stencils_are_explicit_fallbacks() {
    let mut dry = ring(&[2.0, 3.0, 5.0], 1);
    dry.set_cell(0, &[0.005], &[2.0]).unwrap();
    dry.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
    let rep = imposed(&mut dry, 0.1, vec![vec![0.01]; 3], &[], &[]);
    assert_eq!(rep.transport.salt.dry_fallback, 3);
    for nc in [1, 2] {
        let mut invalid = ring(&vec![1.0; nc], 1);
        invalid.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
        let rep = imposed(&mut invalid, 0.1, vec![vec![0.0]; nc], &[], &[]);
        assert_eq!(rep.transport.salt.topology_fallback, nc);
    }
    let mut b = ring(&[1.0; 5], 1);
    let pairs = [
        (End::Cell(0), End::Cell(1)),
        (End::Cell(0), End::Cell(2)),
        (End::Cell(0), End::Cell(3)),
        (End::Cell(1), End::Cell(4)),
        (End::Cell(4), End::Port(0)),
    ];
    let faces = pairs
        .into_iter()
        .map(|(from, to)| Face {
            from,
            to,
            dx: 1.0,
            azimuth: 0.0,
            prev: None,
            next: None,
        })
        .collect();
    b = Block::new(b.params, b.cells, faces, 1).unwrap();
    b.set_still(0.0, &[], &[2.0]).unwrap();
    b.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
    let rep = imposed(
        &mut b,
        0.1,
        vec![vec![0.0]; 5],
        &[Boundary::Closed],
        &[vec![0.0]],
    );
    assert_eq!(rep.transport.salt.topology_fallback, 3);
    assert_eq!(rep.transport.salt.junction_buffer_fallback, 1);
    assert_eq!(rep.transport.salt.port_fallback, 1);
}

#[test]
fn salt_and_dye_independence_vertical_exchange_and_clone_continuation() {
    let mut seed = ring(&[2.0, 3.0, 5.0, 7.0, 11.0], 2);
    seed.params.entrainment = 0.2;
    seed.params.exchange = 0.05;
    seed.params.instability_exchange = 0.03;
    for c in 0..5 {
        seed.set_cell(c, &[1.0, 1.0], &[2.0 + c as f64, 5.0 + c as f64])
            .unwrap();
    }
    seed.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
    seed.u.fill(vec![0.1, -0.05]);
    let dye = seed
        .salinities()
        .iter()
        .map(|r| r.iter().map(|v| 0.25 * v).collect())
        .collect::<Vec<Vec<_>>>();
    seed.set_tracer(&dye).unwrap();
    let initial = inventories(&seed);
    let mut zero = seed.clone();
    zero.set_tracer(&vec![vec![0.0; 2]; 5]).unwrap();
    let mut large = seed.clone();
    large.set_tracer(&vec![vec![1e60, 1e80]; 5]).unwrap();
    for _ in 0..6 {
        let q = vec![vec![0.04, -0.02]; 5];
        let report = imposed(&mut seed, 0.1, q.clone(), &[], &[]);
        imposed(&mut zero, 0.1, q.clone(), &[], &[]);
        imposed(&mut large, 0.1, q, &[], &[]);
        assert!(report.transport.salt.reconstructed > 0);
        for c in 0..5 {
            for k in 0..2 {
                close(seed.tracer[c][k], 0.25 * seed.salt[c][k]);
            }
        }
        state_bits(&seed, &zero, false);
        state_bits(&seed, &large, false);
        closure(&seed, initial, &report);
    }
    // Real dynamics uses the same selector; changed dye never selects salt
    // slopes, density, momentum, accepted water or native substep lengths.
    let mut resumed = seed.clone();
    assert_eq!(
        resumed.transport_scheme(),
        TransportScheme::LimitedLinearMinmod
    );
    for _ in 0..4 {
        let report = seed
            .advance_transport(0.2, &[], &[], (0.0, 0.0), (0.0, 0.0), &[], &[])
            .unwrap();
        let again = resumed
            .advance_transport(0.2, &[], &[], (0.0, 0.0), (0.0, 0.0), &[], &[])
            .unwrap();
        let zero_report = zero
            .advance_transport(0.2, &[], &[], (0.0, 0.0), (0.0, 0.0), &[], &[])
            .unwrap();
        large
            .advance_transport(0.2, &[], &[], (0.0, 0.0), (0.0, 0.0), &[], &[])
            .unwrap();
        assert_eq!(report, again);
        assert_eq!(report.substeps, zero_report.substeps);
        state_bits(&seed, &resumed, true);
        state_bits(&seed, &zero, false);
        state_bits(&seed, &large, false);
        closure(&seed, initial, &report);
    }
}

#[test]
fn invalid_scalar_slope_falls_back_independently_before_any_face_is_booked() {
    let mut b = ring(&[1e-308; 3], 1);
    for (c, salinity) in [0.0, 1.0, 2.0].into_iter().enumerate() {
        b.set_cell(c, &[1.0], &[salinity]).unwrap();
    }
    b.set_tracer(&[vec![0.0], vec![5e307], vec![1e308]])
        .unwrap();
    b.set_transport_scheme(TransportScheme::LimitedLinearMinmod);
    let mut zero = b.clone();
    zero.set_tracer(&vec![vec![0.0]; 3]).unwrap();
    let q = vec![vec![-1e-309], vec![2e-309], vec![0.0]];
    let report = imposed(&mut b, 1.0, q.clone(), &[], &[]);
    imposed(&mut zero, 1.0, q, &[], &[]);
    assert_eq!(report.transport.salt.reconstructed, 1);
    assert_eq!(report.transport.tracer.invalid_partition_fallback, 1);
    state_bits(&b, &zero, false);
    assert!(b
        .tracer
        .iter()
        .flatten()
        .all(|x| x.is_finite() && *x >= 0.0));
}

#[test]
#[allow(clippy::too_many_lines)]
fn observer_on_off_preserves_every_state_bit_and_actual_booked_ledgers() {
    for scheme in [
        TransportScheme::DonorCell,
        TransportScheme::LimitedLinearMinmod,
    ] {
        let mut off = ring(&[2.0, 3.0, 5.0, 7.0, 11.0], 2);
        off.params.exchange = 0.03;
        off.params.entrainment = 0.1;
        off.u.fill(vec![0.1, -0.05]);
        off.set_transport_scheme(scheme);
        for c in 0..5 {
            off.set_cell(c, &[1.0, 1.0], &[2.0 + c as f64, 5.0 + c as f64])
                .unwrap();
        }
        off.set_tracer(&(0..5).map(|c| vec![f64::from(c), 0.2]).collect::<Vec<_>>())
            .unwrap();
        let mut on = off.clone();
        on.record_transport_trace = true;
        for native in [false, true] {
            let advance = |b: &mut Block| {
                if native {
                    b.advance_transport(0.2, &[], &[], (0.0, 0.0), (0.0, 0.0), &[], &[])
                        .unwrap()
                } else {
                    imposed(b, 0.1, vec![vec![0.04, -0.02]; 5], &[], &[])
                }
            };
            let old = advance(&mut off);
            let mut observed = advance(&mut on);
            state_bits(&off, &on, true);
            assert_eq!(observed.transport_traces.len(), old.substeps.max(1));
            for trace in &observed.transport_traces {
                assert_eq!(trace.cells.len(), 10);
                assert_eq!(trace.faces.len(), 10);
                for c in &trace.cells {
                    close(c.horizontal[1], c.retained[0] + c.incoming[0]);
                    close(c.horizontal[2], c.retained[1] + c.incoming[1]);
                    assert!(c.retained.iter().chain(&c.incoming).all(|v| *v >= 0.0));
                }
            }
            let last = observed.transport_traces.last().unwrap();
            for c in &last.cells {
                assert_eq!(
                    c.final_inventory,
                    [
                        on.area[c.cell][c.layer] * on.cells[c.cell].length,
                        on.salt[c.cell][c.layer],
                        on.tracer[c.cell][c.layer]
                    ]
                );
            }
            observed.transport_traces.clear();
            assert_eq!(old, observed);
        }
        let cells = vec![Cell {
            section: Section::rectangular(-2.0, 1.0, 4.0),
            length: 1.0,
        }];
        let faces = vec![Face {
            from: End::Cell(0),
            to: End::Port(0),
            dx: 1.0,
            azimuth: 0.0,
            prev: None,
            next: None,
        }];
        let mut off = Block::new(
            Params {
                layers: 1,
                ..Params::default()
            },
            cells,
            faces,
            1,
        )
        .unwrap();
        off.set_still(0.0, &[], &[2.0]).unwrap();
        off.set_tracer(&[vec![0.25]]).unwrap();
        off.set_transport_scheme(scheme);
        let mut on = off.clone();
        on.record_transport_trace = true;
        for q in [-0.1, 0.1] {
            let boundary = [Boundary::Flow { q, salinity: 3.0 }];
            let dye = [vec![0.75]];
            let old = off
                .advance_transport(
                    0.1,
                    &boundary,
                    &boundary,
                    (0.0, 0.0),
                    (0.0, 0.0),
                    &dye,
                    &dye,
                )
                .unwrap();
            let mut observed = on
                .advance_transport(
                    0.1,
                    &boundary,
                    &boundary,
                    (0.0, 0.0),
                    (0.0, 0.0),
                    &dye,
                    &dye,
                )
                .unwrap();
            state_bits(&off, &on, true);
            let total = observed
                .transport_traces
                .iter()
                .flat_map(|t| &t.faces)
                .fold([0.0; 3], |mut a, f| {
                    a[0] += f.volume;
                    a[1] += f.salt;
                    a[2] += f.tracer;
                    a
                });
            close(total[0], old.ports[0].volume_out - old.ports[0].volume_in);
            close(total[1], old.ports[0].salt_out - old.ports[0].salt_in);
            close(total[2], old.ports[0].tracer_out - old.ports[0].tracer_in);
            observed.transport_traces.clear();
            assert_eq!(old, observed);
        }
    }
}

#[test]
#[allow(clippy::too_many_lines)]
fn port_split_minmod_stays_active_with_dispersion_and_outflow_ports_and_conserves() {
    let mut b = ring(&[10.0, 10.0, 10.0, 10.0, 10.0], 2);
    b.params.dispersion = 2.0;
    for c in 0..5 {
        b.set_cell(c, &[5.0, 5.0], &[1.0 + c as f64, 10.0 - c as f64])
            .unwrap();
    }
    b.set_tracer(&[
        vec![0.1, 1.0],
        vec![0.3, 0.8],
        vec![0.9, 0.4],
        vec![0.4, 0.2],
        vec![0.1, 0.1],
    ])
    .unwrap();
    b.set_transport_scheme(TransportScheme::PortSplitMinmod);
    let init = inventories(&b);
    let rep = imposed(&mut b, 0.2, vec![vec![5.0, -3.0]; 5], &[], &[]);
    assert!(rep.transport.salt.reconstructed > 0);
    assert_eq!(rep.transport.salt.dispersion_fallback, 0);
    closure(&b, init, &rep);

    // Outflow-port conservation & passive dye test on a 5-cell open-port channel
    let cells: Vec<Cell> = (0..5)
        .map(|_| Cell {
            section: Section::rectangular(-10.0, 10.0, 20.0),
            length: 100.0,
        })
        .collect();
    let mut faces = vec![Face {
        from: End::Port(0),
        to: End::Cell(0),
        dx: 50.0,
        azimuth: 90.0,
        prev: None,
        next: Some(1),
    }];
    for i in 1..5 {
        faces.push(Face {
            from: End::Cell(i - 1),
            to: End::Cell(i),
            dx: 100.0,
            azimuth: 90.0,
            prev: Some(i - 1),
            next: Some(i + 1),
        });
    }
    faces.push(Face {
        from: End::Cell(4),
        to: End::Port(1),
        dx: 50.0,
        azimuth: 90.0,
        prev: Some(4),
        next: None,
    });
    let mut ch = Block::new(
        Params {
            layers: 1,
            dispersion: 8.0,
            ..Params::default()
        },
        cells,
        faces,
        2,
    )
    .unwrap();
    ch.set_still(0.0, &[], &[30.0]).unwrap();
    ch.set_tracer(&[vec![1.0], vec![2.0], vec![5.0], vec![3.0], vec![1.0]])
        .unwrap();
    ch.set_transport_scheme(TransportScheme::PortSplitMinmod);
    let init_ch = inventories(&ch);
    let q_ch = vec![vec![200.0]; 6];
    let bounds = [
        Boundary::Flow {
            q: 200.0,
            salinity: 30.0,
        },
        Boundary::Level {
            level: 0.0,
            interfaces: vec![],
            salinity: vec![30.0],
        },
    ];
    let rep_ch = ch
        .step_prescribed_carrier(0.5, q_ch, &bounds, &[vec![0.0], vec![0.0]])
        .unwrap();
    assert!(rep_ch.transport.tracer.reconstructed >= 3);
    assert_eq!(rep_ch.transport.tracer.dispersion_fallback, 0);
    closure(&ch, init_ch, &rep_ch);

    // Constant concentration with active dispersion
    let mut cst = ch.clone();
    cst.set_still(0.0, &[], &[25.0]).unwrap();
    cst.set_tracer(&vec![vec![4.0]; 5]).unwrap();
    let b_cst = [
        Boundary::Flow {
            q: 200.0,
            salinity: 25.0,
        },
        Boundary::Level {
            level: 0.0,
            interfaces: vec![],
            salinity: vec![25.0],
        },
    ];
    let _ = cst
        .step_prescribed_carrier(0.5, vec![vec![200.0]; 6], &b_cst, &[vec![4.0], vec![4.0]])
        .unwrap();
    for c in 0..5 {
        let v = cst.area[c][0] * cst.cells[c].length;
        close(cst.salt[c][0], 25.0 * v);
        close(cst.tracer[c][0], 4.0 * v);
    }
}

#[test]
fn outflow_port_steep_front_has_zero_ulp_invalid_fallback() {
    let cells: Vec<Cell> = (0..5)
        .map(|_| Cell {
            section: Section::rectangular(-5.0, 500.0, 10.0),
            length: 500.0,
        })
        .collect();
    let mut faces = vec![Face {
        from: End::Port(0),
        to: End::Cell(0),
        dx: 250.0,
        azimuth: 90.0,
        prev: None,
        next: Some(1),
    }];
    for i in 1..5 {
        faces.push(Face {
            from: End::Cell(i - 1),
            to: End::Cell(i),
            dx: 500.0,
            azimuth: 90.0,
            prev: Some(i - 1),
            next: Some(i + 1),
        });
    }
    faces.push(Face {
        from: End::Cell(4),
        to: End::Port(1),
        dx: 250.0,
        azimuth: 90.0,
        prev: Some(4),
        next: None,
    });
    for disp in [0.0, 8.0, 25.0] {
        let mut ch = Block::new(
            Params {
                layers: 1,
                dispersion: disp,
                ..Params::default()
            },
            cells.clone(),
            faces.clone(),
            2,
        )
        .unwrap();
        ch.set_still(0.0, &[], &[30.0]).unwrap();
        ch.set_transport_scheme(TransportScheme::PortSplitMinmod);
        // Trigger ci << c1 < c2 across multiple ULP perturbations
        for scale in [1.0, 1.0 + 1e-12, 1.0 - 1e-12, 1.0 + 3e-11] {
            ch.set_tracer(&[
                vec![4.6e-7 * scale],
                vec![3.01e-6],
                vec![1.195e-5],
                vec![1.698e-5],
                vec![1.0e-5],
            ])
            .unwrap();
            let q = vec![vec![-182.0433]; 6];
            let bounds = [
                Boundary::Level {
                    level: 0.0,
                    interfaces: vec![],
                    salinity: vec![30.0],
                },
                Boundary::Level {
                    level: 0.0,
                    interfaces: vec![],
                    salinity: vec![30.0],
                },
            ];
            let rep = ch
                .step_prescribed_carrier(5.0, q, &bounds, &[vec![0.0], vec![0.0]])
                .unwrap();
            assert_eq!(rep.transport.tracer.invalid_partition_fallback, 0);
            assert!(rep.transport.tracer.reconstructed > 0);
        }
    }
}
