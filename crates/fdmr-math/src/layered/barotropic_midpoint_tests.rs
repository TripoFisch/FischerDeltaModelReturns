//! Analytic, independent dense-reference, sign and refusal contracts.
use super::*;

fn near(actual: f64, expected: f64, tolerance: f64) {
    assert!(actual.is_finite() && expected.is_finite());
    assert!(
        (actual - expected).abs() <= tolerance,
        "actual {actual:.17e}, expected {expected:.17e}, tolerance {tolerance:.3e}"
    );
}

fn two_cells() -> Graph {
    Graph::new(Coefficients {
        storage: vec![2.0, 3.0],
        area: vec![4.0],
        distance: vec![5.0],
        depth: vec![40.0, 40.0],
        edges: vec![[0, 1]],
        external_nodes: 0,
        gravity: 9.81,
    })
    .unwrap()
}

#[test]
fn closed_two_owner_matches_independent_analytic_inverse() {
    let graph = two_cells();
    let state = State {
        eta: vec![0.001, -0.001],
        velocity: vec![0.002],
    };
    let saved = state.clone();
    let h = 1.9;
    let k = h * h * 9.81 * 4.0 / (4.0 * 5.0);
    let rhs = [
        2.0 * state.eta[0] - 0.5 * h * 4.0 * state.velocity[0],
        3.0 * state.eta[1] + 0.5 * h * 4.0 * state.velocity[0],
    ];
    let determinant = 6.0 + 5.0 * k;
    let middle = [
        (rhs[0] * (3.0 + k) + k * rhs[1]) / determinant,
        (rhs[1] * (2.0 + k) + k * rhs[0]) / determinant,
    ];
    let trial = graph
        .midpoint(&state, h, &[], &[0.0, 0.0], SolverOptions::default())
        .unwrap();
    for (i, expected) in middle.iter().enumerate() {
        near(trial.midpoint_eta[i], *expected, 1e-15);
        near(trial.state.eta[i], 2.0 * expected - state.eta[i], 2e-15);
    }
    near(trial.energy_after, trial.energy_before, 2e-16);
    near(
        2.0 * (trial.state.eta[0] - state.eta[0]),
        -trial.face_amount[0],
        2e-15,
    );
    near(
        3.0 * (trial.state.eta[1] - state.eta[1]),
        trial.face_amount[0],
        2e-15,
    );
    assert!(trial.backward_error <= 1e-13 && trial.water_residual < 3e-15);
    assert_eq!(state, saved);
}

#[test]
fn prescribed_head_source_and_external_owner_work_have_declared_signs() {
    let graph = Graph::new(Coefficients {
        storage: vec![7.0],
        area: vec![3.0],
        distance: vec![2.0],
        depth: vec![40.0],
        edges: vec![[1, 0]],
        external_nodes: 1,
        gravity: 9.81,
    })
    .unwrap();
    let state = State {
        eta: vec![0.001],
        velocity: vec![0.002],
    };
    let (h, head, source) = (5.0, 0.003, 0.0004);
    let k = h * h * 9.81 * 3.0 / (4.0 * 2.0);
    let middle =
        (7.0 * state.eta[0] + h * 0.5 * (3.0 * state.velocity[0] + source) + k * head) / (7.0 + k);
    let trial = graph
        .midpoint(&state, h, &[head], &[source], SolverOptions::default())
        .unwrap();
    near(trial.midpoint_eta[0], middle, 1e-16);
    near(trial.state.eta[0], 2.0 * middle - state.eta[0], 1e-16);
    near(trial.external_amount[0], -trial.face_amount[0], 0.0);
    near(
        trial.boundary_work,
        9.81 * head * trial.face_amount[0],
        1e-16,
    );
    near(trial.source_work, 9.81 * middle * h * source, 1e-16);
    near(
        trial.energy_after - trial.energy_before,
        trial.boundary_work + trial.source_work,
        2e-15,
    );
    near(
        7.0 * (trial.state.eta[0] - state.eta[0]),
        trial.face_amount[0] + h * source,
        2e-15,
    );
}

fn nonuniform() -> (Graph, State, Vec<f64>, Vec<f64>) {
    let graph = Graph::new(Coefficients {
        storage: vec![2.0, 3.0, 7.0, 11.0, 13.0],
        area: vec![1.2, 0.7, 2.3, 3.1, 1.7, 0.9, 0.4],
        distance: vec![1.0, 4.0, 2.0, 6.0, 3.0, 2.5, 1.5],
        depth: vec![5.0, 4.0, 7.0, 2.0, 3.0],
        edges: vec![[5, 0], [0, 1], [2, 1], [1, 3], [3, 4], [4, 6], [0, 1]],
        external_nodes: 2,
        gravity: 9.81,
    })
    .unwrap();
    let state = State {
        eta: vec![0.01, -0.003, 0.002, 0.004, -0.001],
        velocity: vec![0.002, 0.001, -0.003, 0.0004, 0.007, -0.002, 0.0001],
    };
    (
        graph,
        state,
        vec![0.002, -0.001],
        vec![0.0004, -0.0001, 0.0, 0.0003, 0.0],
    )
}

/// Independent dense assembly and pivoted elimination, not production apply/CG.
fn dense_reference(
    c: &Coefficients,
    old: &State,
    h: f64,
    boundary: &[f64],
    source: &[f64],
) -> Vec<f64> {
    let n = c.storage.len();
    let mut a = vec![vec![0.0; n]; n];
    let mut b = vec![0.0; n];
    for i in 0..n {
        a[i][i] = c.storage[i];
        b[i] = c.storage[i] * old.eta[i] + h * source[i] / 2.0;
    }
    for (face, &[tail, head]) in c.edges.iter().enumerate() {
        let k = h * h * c.gravity / 4.0 * c.area[face] / c.distance[face];
        let external = if head >= n { boundary[head - n] } else { 0.0 }
            - if tail >= n { boundary[tail - n] } else { 0.0 };
        for (i, si) in [(tail, -1.0), (head, 1.0)] {
            if i >= n {
                continue;
            }
            b[i] += si * (h * c.area[face] * old.velocity[face] / 2.0 - k * external);
            for (j, sj) in [(tail, -1.0), (head, 1.0)] {
                if j < n {
                    a[i][j] += k * si * sj;
                }
            }
        }
    }
    for i in 0..n {
        let pivot = (i..n)
            .max_by(|&j, &k| a[j][i].abs().total_cmp(&a[k][i].abs()))
            .unwrap();
        a.swap(i, pivot);
        b.swap(i, pivot);
        for j in i + 1..n {
            let ratio = a[j][i] / a[i][i];
            for k in i..n {
                a[j][k] -= ratio * a[i][k];
            }
            b[j] -= ratio * b[i];
        }
    }
    let mut x = vec![0.0; n];
    for i in (0..n).rev() {
        x[i] = (b[i] - (i + 1..n).map(|j| a[i][j] * x[j]).sum::<f64>()) / a[i][i];
    }
    x
}

#[test]
fn nonuniform_junction_parallel_faces_match_dense_reference_and_work() {
    let (graph, state, head, source) = nonuniform();
    for h in [0.001, 0.7, 1.9, 13.0] {
        let trial = graph
            .midpoint(&state, h, &head, &source, SolverOptions::default())
            .unwrap();
        let reference = dense_reference(graph.coefficients(), &state, h, &head, &source);
        for (actual, expected) in trial.midpoint_eta.iter().zip(reference) {
            near(*actual, expected, 3e-13);
        }
        near(
            trial.energy_after - trial.energy_before,
            trial.boundary_work + trial.source_work,
            2e-12,
        );
        assert!(trial.water_residual < 1e-11 && trial.momentum_residual < 1e-13);
        assert!(trial.backward_error <= 1e-13);
    }
}

#[test]
fn reversing_every_face_changes_only_signed_face_vectors() {
    let (graph, state, head, source) = nonuniform();
    let mut c = graph.coefficients().clone();
    for edge in &mut c.edges {
        edge.swap(0, 1);
    }
    let reversed = Graph::new(c).unwrap();
    let reverse_state = State {
        eta: state.eta.clone(),
        velocity: state.velocity.iter().map(|u| -u).collect(),
    };
    let a = graph
        .midpoint(&state, 1.9, &head, &source, SolverOptions::default())
        .unwrap();
    let b = reversed
        .midpoint(
            &reverse_state,
            1.9,
            &head,
            &source,
            SolverOptions::default(),
        )
        .unwrap();
    for (x, y) in a.state.eta.iter().zip(&b.state.eta) {
        near(*x, *y, 2e-15);
    }
    for (x, y) in a.face_amount.iter().zip(&b.face_amount) {
        near(*x, -*y, 2e-15);
    }
    for (x, y) in a.state.velocity.iter().zip(&b.state.velocity) {
        near(*x, -*y, 2e-15);
    }
    for (x, y) in a.external_amount.iter().zip(&b.external_amount) {
        near(*x, *y, 2e-15);
    }
    near(a.boundary_work, b.boundary_work, 2e-15);
    near(a.source_work, b.source_work, 2e-15);
}

#[test]
fn closed_null_mode_and_disconnected_storage_do_not_need_pressure_pinning() {
    let mut c = two_cells().coefficients().clone();
    c.storage.push(11.0);
    c.depth.push(3.0);
    let graph = Graph::new(c).unwrap();
    let state = State {
        eta: vec![0.001, 0.001, -0.002],
        velocity: vec![0.0],
    };
    let trial = graph
        .midpoint(&state, 117.0, &[], &[0.0; 3], SolverOptions::default())
        .unwrap();
    assert_eq!(trial.state, state);
    assert_eq!(trial.iterations, 0);
    assert_eq!(trial.face_amount, vec![0.0]);
    assert_eq!(trial.backward_error, 0.0);
}

#[test]
fn isolated_closed_owner_has_exact_source_water_and_midpoint_work() {
    let graph = Graph::new(Coefficients {
        storage: vec![7.0],
        area: vec![],
        distance: vec![],
        depth: vec![5.0],
        edges: vec![],
        external_nodes: 0,
        gravity: 9.81,
    })
    .unwrap();
    let state = State {
        eta: vec![0.1],
        velocity: vec![],
    };
    let resting = graph
        .midpoint(&state, 17.0, &[], &[0.0], SolverOptions::default())
        .unwrap();
    assert_eq!(resting.state, state);
    assert_eq!(resting.source_amount, vec![0.0]);
    assert_eq!(resting.boundary_work, 0.0);
    assert_eq!(resting.source_work, 0.0);
    let trial = graph
        .midpoint(&state, 2.0, &[], &[0.3], SolverOptions::default())
        .unwrap();
    near(trial.state.eta[0], 0.1 + 0.6 / 7.0, 1e-16);
    near(trial.source_amount[0], 0.6, 0.0);
    near(
        trial.energy_after - trial.energy_before,
        trial.source_work,
        1e-15,
    );
    assert!(trial.face_amount.is_empty() && trial.external_amount.is_empty());
}

#[test]
fn alternating_large_clocks_preserve_energy_not_exact_phase() {
    // Two equal stores have omega=sqrt(2*g*A/(M*D))=1 here.
    let graph = Graph::new(Coefficients {
        storage: vec![2.0, 2.0],
        area: vec![1.0],
        distance: vec![1.0],
        depth: vec![20.0, 20.0],
        edges: vec![[0, 1]],
        external_nodes: 0,
        gravity: 1.0,
    })
    .unwrap();
    let mut state = State {
        eta: vec![0.01, -0.01],
        velocity: vec![0.0],
    };
    let energy = graph.energy(&state).unwrap();
    for h in [1.0, 1.9].into_iter().cycle().take(200) {
        let trial = graph
            .midpoint(&state, h, &[], &[0.0; 2], SolverOptions::default())
            .unwrap();
        near(trial.energy_after, energy, 2e-16);
        state = trial.state;
    }
}

#[test]
fn negative_endpoint_refuses_without_changing_inputs_or_clipping() {
    let graph = two_cells();
    let state = State {
        eta: vec![0.0; 2],
        velocity: vec![0.0],
    };
    let saved = state.clone();
    assert!(matches!(
        graph.midpoint(&state, 0.001, &[], &[-1e8; 2], SolverOptions::default()),
        Err(Refusal::NonPositiveDepth { .. })
    ));
    assert_eq!(state, saved);
}

#[test]
fn bounded_solver_exhaustion_refuses_and_clone_continuation_matches() {
    let (graph, state, head, source) = nonuniform();
    let refusal = graph.midpoint(
        &state,
        13.0,
        &head,
        &source,
        SolverOptions {
            max_iterations: 1,
            backward_tolerance: 1e-13,
        },
    );
    assert!(
        matches!(refusal, Err(Refusal::SolverDidNotConverge { iterations: 1, backward_error }) if backward_error > 1e-13)
    );
    let a = graph
        .midpoint(&state, 0.7, &head, &source, SolverOptions::default())
        .unwrap();
    let b = graph
        .clone()
        .midpoint(
            &state.clone(),
            0.7,
            &head,
            &source,
            SolverOptions::default(),
        )
        .unwrap();
    assert_eq!(a, b);
}

#[test]
fn bad_inputs_depth_and_arithmetic_are_named_refusals() {
    let graph = two_cells();
    let state = State {
        eta: vec![0.0; 2],
        velocity: vec![0.0],
    };
    for h in [0.0, -1.0, f64::NAN, f64::INFINITY] {
        assert!(matches!(
            graph.midpoint(&state, h, &[], &[0.0; 2], SolverOptions::default()),
            Err(Refusal::InvalidInput(_))
        ));
    }
    for options in [
        SolverOptions {
            max_iterations: 0,
            ..SolverOptions::default()
        },
        SolverOptions {
            max_iterations: MAX_SOLVER_ITERATIONS + 1,
            ..SolverOptions::default()
        },
        SolverOptions {
            backward_tolerance: f64::NAN,
            ..SolverOptions::default()
        },
        SolverOptions {
            backward_tolerance: 0.0,
            ..SolverOptions::default()
        },
    ] {
        assert!(matches!(
            graph.midpoint(&state, 1.0, &[], &[0.0; 2], options),
            Err(Refusal::InvalidInput(_))
        ));
    }
    assert!(matches!(
        graph.midpoint(&state, 1.0, &[], &[0.0], SolverOptions::default()),
        Err(Refusal::InvalidInput(_))
    ));
    assert!(matches!(
        graph.midpoint(&state, 1.0, &[], &[f64::NAN; 2], SolverOptions::default()),
        Err(Refusal::InvalidInput(_))
    ));
    assert!(matches!(
        graph.midpoint(&state, f64::MAX, &[], &[0.0; 2], SolverOptions::default()),
        Err(Refusal::NumericalBreakdown(_))
    ));
    let dry = State {
        eta: vec![-40.0, 0.0],
        velocity: vec![0.0],
    };
    assert!(matches!(
        graph.midpoint(&dry, 1.0, &[], &[0.0; 2], SolverOptions::default()),
        Err(Refusal::DryInitialState { cell: 0, .. })
    ));
    // Error states are deliberately accepted by the norm even if not physically wet.
    assert!(graph.norm(&dry).unwrap().is_finite());
}

#[test]
fn invalid_geometry_limits_and_unowned_faces_are_refused() {
    let base = two_cells().coefficients().clone();
    let mut cases = Vec::new();
    let mut c = base.clone();
    c.storage[0] = 0.0;
    cases.push(c);
    let mut c = base.clone();
    c.area[0] = f64::NAN;
    cases.push(c);
    let mut c = base.clone();
    c.distance[0] = -1.0;
    cases.push(c);
    let mut c = base.clone();
    c.depth.pop();
    cases.push(c);
    let mut c = base.clone();
    c.edges[0] = [0, 0];
    cases.push(c);
    let mut c = base.clone();
    c.edges[0] = [0, 9];
    cases.push(c);
    let mut c = base.clone();
    c.external_nodes = 2;
    c.edges[0] = [2, 3];
    cases.push(c);
    let mut c = base.clone();
    c.external_nodes = MAX_EXTERNAL_NODES + 1;
    cases.push(c);
    let mut c = base;
    c.area[0] = f64::MAX;
    c.distance[0] = f64::MAX;
    cases.push(c);
    for c in cases {
        assert!(matches!(
            Graph::new(c),
            Err(Refusal::InvalidCoefficients(_))
        ));
    }
}
