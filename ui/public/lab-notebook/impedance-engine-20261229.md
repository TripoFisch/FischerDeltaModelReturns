# Would the whole changing-tide correction run faster with the same inputs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-engine-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The whole crossing correction ran 24.34% faster. Both versions missed the same two strict budgets.

## Question

Does the iterative result remain accurate and faster when the complete production correction handles real dry intervals and arbitrary fields?

## Method

The first pressure experiment’s cost projection assumes fallback steps cost the mean direct step. Here run the complete unmodified match_crossings workflow twice, changing only its potential solve in memory. Use a temporary subclass in the experiment process with no file edits. Both calls receive the identical arrays, native wet-edge normalization, old and new segment assignment, sea reaction, boundary recovery and float32 output. The alternative may use only current depth and static bathymetry. Do not assume it can access the harmonic decomposition.

Reuse one mean-depth stiffness factorization for conjugate gradients at each step. Assemble a pressure matrix from the real instantaneous depths. Use cold starts at tolerance 10⁻¹¹, up to 60 iterations. Preserve the unmodified direct solve for any node below 0.1 m, a non-draining active graph or numerical failure. Record fallback reasons and solve counts. Compare direct and candidate times including every construction and fallback. Exclude only generation of identical forcing input and checks after the returned results.

Require the unmodified native repeat to match the first direct archive’s output. Run three paired passes over the 506 original-grid stronger forcing steps in alternating order AB, BA, AB where A is the direct solver. Include the 97 milder development steps and both independent grid tests at least once. Include the same velocity correction for a control pair of surface and bed views on a small subset. Check that unsupported dry flow raises the same exception in both paths.

## Measured

Require all published water budgets, matched errors no worse than the moving-tide plan, no maximum velocity difference above 0.000001 m/s or incremental integrated section error above 0.001 m³/s, identical support, no new strong direction failures and a lower median whole-batch time on the 506-step period. Preserve any differences between projected and actual runtimes. This test uses already inspected forcing.

## Results

Three paired 506-step runs, in AB, BA and AB order, gave medians of 17.582 and 13.303 seconds. They included 163 direct fallbacks and 343 accelerated solves. Both versions missed two strict tolerances.

Single pairs on the mild, shoreline-refined and full meshes took 2.996 versus 1.326, 7.434 versus 6.481 and 10.874 versus 10.245 seconds. The maximum velocity difference across all comparisons remained below 6 × 10⁻⁸ m/s.

The extra surface and bed views agreed within 2.3 × 10⁻¹³ m/s. A dry crossing with nonzero discharge raised the same error on both paths.

## Physics

Using the mean-depth factorization to precondition a fresh pressure solution preserves the instantaneous stiffness matrix. The whole-call result includes startup and fallback.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Preserve the failed gate and investigate the identical section misses. Keep this in-memory candidate outside the released solver.

## Limitations

The transport operator here uses model fields. Runtime on the shared compute guest is approximate. The code cannot establish a gain in true flow, coast stage or water quality.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the failed gate and investigate the identical section misses. Keep this in-memory candidate outside the released solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-engine-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-engine-20261229.json)
