# Can a new boundary solve rescue a cheap interior calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-projection-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Recomputing the moving boundary fixed its flows but left a large imbalance inside the Bay.

## Question

Does restoring the correct instantaneous normal velocities repair a stale interior pressure field as the banks flood or drain?

## Method

Use only the same original grid and first tide scenario. Form the instantaneous section residual and split it across faces in proportion to current wet area. Keep the potential response at the original water depth, one unit load per physical face. Preserve the fixed-depth ocean reaction at its actual nodes. Recompute the constrained minimum-change boundary trace at the current areas, including all land and sea cells. Do not carry out a new interior potential solve.

Compare that projection with an interior correction scaled by the ratio of the old to current depth at each wet node and an otherwise identical boundary recovery. Keep signs and units fixed. Check both site and total error. Test each independently against the exact variable-depth calculation. Evaluate the divergence of the retained potential against the instantaneous stiffness matrix, including error away from boundaries.

## Measured

Include the same speed, crossing, precision and conservation gates as the moving-Bay plan. Add the requirement that free-node potential-equation residual norm be at most 0.001 times the right-hand side norm. A small face error cannot excuse an unphysical interior. A depth-rescaled velocity without a corresponding potential remains a diagnostic.

## Results

Both reconstructions passed all opening budgets. Their relative potential residual reached 0.05676 against a 0.001 limit.

The largest interior velocity error reached 0.03047 m/s with only boundary projection and 0.07852 m/s after depth scaling.

## Physics

A correct boundary integral cannot determine a compatible interior velocity field.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Reject both partial corrections. Retain the full potential equation as an acceptance test.

## Limitations

No water observations are implied. Whether a pressure adjustment can recover target parcels in the network remains a distinct question.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject both partial corrections. Retain the full potential equation as an acceptance test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-projection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-projection-20261229.json)
