# Can one shared velocity field repair the opening without a shear jump?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-rings-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The continuous patch stopped the jumps but changed earlier midpoint flows or made velocity gradients too steep.

## Question

Can local edge bubbles carry a correction continuously through the bank triangles while preserving their original water budgets?

## Method

A change confined to a single triangle can leave a jump parallel to its neighboring edges even when the normal component agrees. Before using the new profile results, freeze a separate compatible representation. Move the endpoint velocities of each opened face onto the target mean normal velocity using the smallest nodal adjustment. Keep the original tangential component. For a node shared by two mouths impose both normals together, checking consistency. Cover every triangle incident on these nodes. The field outside this union is unchanged.

First add one shared quadratic velocity correction normal to each adjacent non-target edge with shape s(1−s). Choose its coefficient so the integrated depth-weighted change along that edge is zero. Its extension in both neighboring triangles uses the product of the same two barycentric coordinates. Then challenge it with an extra symmetric quartic edge function s(1−s)(2s−1)² to require both exact integrated flow and the original midpoint velocity. Keep the old physical discharge on other faces. On the six mouths require the specified section discharge and constant normal velocity. Track the precise change in divergence integral attributable to the original product-of-means discrepancy there.

Compare continuous movement, land, old and new flow error, peak speed, gradient and local volume diagnostics on the same original-grid day, then freeze any viable approach before testing the previously reserved tide scenario. Use high-order quadrature on edge profiles and verify analytic gradients. Keep the previous travel-limited and original launch points fixed. Reject any unsupported topology. Report the number of modified nodes, edges and triangles.

## Measured

Require all old midpoint and exact edge flows retained to within 0.000001 m³/s of their respective originals, new discharge tolerance as in the moving-Bay plan, no lateral velocity or depth transport jumps above 0.000001 in SI units, maximum speed within 10% and peak gradient at most twice the original maximum on the affected patch. Require correct opening and launch sign. No new runtime carrier or release code.

## Results

Across 12 nodes, 26 triangles and 57 touched edges, the quadratic shape kept integrated flux and changed 5,141 tested midpoint readings. Its gradient ratio reached 2.12.

The quartic shape passed every old and new flow test. Maximum velocity jump parallel to shared edges stayed below 2 × 10⁻¹⁶ m/s. Its gradient ratio reached 3.57 against a limit of two.

## Physics

A shared polynomial can match the old midpoint and integral. Its interior slope remains unconstrained by both quantities.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Reject both first patch shapes. Keep the continuity and integral conditions for alternatives.

## Limitations

Continuity at shared edges does not guarantee low interior strain. Exact edge-integrated discharge is insufficient to establish credible field velocity, exchange or particle motion.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject both first patch shapes. Keep the continuity and integral conditions for alternatives.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-rings-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-rings-20261229.json)
