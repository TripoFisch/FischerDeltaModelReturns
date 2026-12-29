# Can a new boundary solve rescue a cheap interior calculation?

Does restoring the correct instantaneous normal velocities repair a stale interior pressure field as the banks flood or drain?

## Design

Use only the same original grid and first tide scenario. Form the instantaneous section residual and split it across faces in proportion to current wet area. Keep the potential response at the original water depth, one unit load per physical face. Preserve the fixed-depth ocean reaction at its actual nodes. Recompute the constrained minimum-change boundary trace at the current areas, including all land and sea cells. Do not carry out a new interior potential solve.

Compare that projection with an interior correction scaled by the ratio of the old to current depth at each wet node and an otherwise identical boundary recovery. Keep signs and units fixed. Check both site and total error. Test each independently against the exact variable-depth calculation. Evaluate the divergence of the retained potential against the instantaneous stiffness matrix, including error away from boundaries.

## Evidence and decision

Include the same speed, crossing, precision and conservation gates as the moving-Bay plan. Add the requirement that free-node potential-equation residual norm be at most 0.001 times the right-hand side norm. A small face error cannot excuse an unphysical interior. A depth-rescaled velocity without a corresponding potential remains a diagnostic.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

No water observations are implied. Whether a pressure adjustment can recover target parcels in the network remains a distinct question.
