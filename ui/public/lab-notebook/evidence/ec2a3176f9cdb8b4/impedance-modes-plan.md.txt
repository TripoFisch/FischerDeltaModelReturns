# Can the Bay pressure field move in a much smaller space?

Can a small set of instantaneous hydraulic responses carry quarter-hour flow while the tide changes the pressure operator?

## Design

Use the same original grid and first 24-hour forcing. Construct the mean-depth finite-element stiffness matrix once. Compute a response at each physical wet join edge. Compute a separate scalar potential equal to one at all free nodes and zero on the fixed sea boundary. Include this conservation constraint in the trial space. Discard only numerically redundant columns by pivoted QR with relative tolerance 10⁻¹¹. Evaluate the Galerkin pressure on these columns at each changing tide step with the true instantaneous right-hand side.

For a deliberately high-risk alternative, augment the trial space first by the analytical change of each response with respect to each sine and cosine depth mode, then by applying the same operator again to the first derivatives. Precompute reduced matrices and nodal velocity responses. Constrain the normal boundary velocities with the existing trace recovery using the computed ocean reaction. Compare degree zero, one and two, in that order, without tuning from their errors. Check the real free-node residual after reconstruction. Include assembly, storage, setup and end-to-end timings.

Compare with a conventional solve by preconditioned conjugate gradients on the full system. Use a single sparse factorization at mean depth, relative residual target 10⁻¹¹, at most 60 iterations and no previous-sample guess on the primary run. Failure or changed wet mask requires the original solver. Count every fallback separately. Keep the direct solution and its own precision exceptions.

## Evidence and decision

Use all original speed, discharge and storage gates, plus the free-node relative norm threshold of 0.001 for approximate modes and 0.0000001 for the iterative method. Require exact zero fallback on supported fully wet steps for a numerical gain. Compare runtime including setup for a 603-step replay, indicating which timings are extrapolated. Select the lowest degree passing all original-grid screens for transfer. If none passes, keep the highest degree as an explicitly rejected contrast. No speed-only acceptance.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

A reduced pressure solution can preserve integrated volume but still change local velocity direction or the trajectory of a particle. This study tests fidelity to the existing operator rather than a field reference.
