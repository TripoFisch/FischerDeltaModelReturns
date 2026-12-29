# Can the Bay pressure field move in a much smaller space?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-modes-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Including second derivatives of the tide response passed the mild scenario. A full iterative solve was more accurate.

## Question

Can a small set of instantaneous hydraulic responses carry quarter-hour flow while the tide changes the pressure operator?

## Method

Use the same original grid and first 24-hour forcing. Construct the mean-depth finite-element stiffness matrix once. Compute a response at each physical wet join edge. Compute a separate scalar potential equal to one at all free nodes and zero on the fixed sea boundary. Include this conservation constraint in the trial space. Discard only numerically redundant columns by pivoted QR with relative tolerance 10⁻¹¹. Evaluate the Galerkin pressure on these columns at each changing tide step with the true instantaneous right-hand side.

For a deliberately high-risk alternative, augment the trial space first by the analytical change of each response with respect to each sine and cosine depth mode, then by applying the same operator again to the first derivatives. Precompute reduced matrices and nodal velocity responses. Constrain the normal boundary velocities with the existing trace recovery using the computed ocean reaction. Compare degree zero, one and two, in that order, without tuning from their errors. Check the real free-node residual after reconstruction. Include assembly, storage, setup and end-to-end timings.

Compare with a conventional solve by preconditioned conjugate gradients on the full system. Use a single sparse factorization at mean depth, relative residual target 10⁻¹¹, at most 60 iterations and no previous-sample guess on the primary run. Failure or changed wet mask requires the original solver. Count every fallback separately. Keep the direct solution and its own precision exceptions.

## Measured

Use all original speed, discharge and storage gates, plus the free-node relative norm threshold of 0.001 for approximate modes and 0.0000001 for the iterative method. Require exact zero fallback on supported fully wet steps for a numerical gain. Compare runtime including setup for a 603-step replay, indicating which timings are extrapolated. Select the lowest degree passing all original-grid screens for transfer. If none passes, keep the highest degree as an explicitly rejected contrast. No speed-only acceptance.

## Results

With stationary response vectors, adding first derivatives and then second derivatives lowered the worst relative equation error from 0.0960 through 0.00470 to 0.000409. Only the last met the 0.001 limit.

The retained space used 191 independent directions from 253 columns. Its maximum velocity difference was 0.000154 m/s.

The preconditioned full system needed at most 11 iterations. Its largest residual was below 10⁻¹¹ and maximum difference below 8 × 10⁻⁹ m/s.

## Physics

The tide alters the pressure operator, so a sequence of linearized responses is more flexible than a fixed bank of flow corrections.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Carry the second-order space and full iterative solve into the mixed forcing test.

## Limitations

A reduced pressure solution can preserve integrated volume but still change local velocity direction or the trajectory of a particle. This study tests fidelity to the existing operator rather than a field reference.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry the second-order space and full iterative solve into the mixed forcing test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-modes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-modes-20261229.json)
