# Can we afford the actual pressure calculation where the tide exposes mud?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-shoals-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Explicit shoreline solves removed all 77 stalled iterations on shallow frames, but raised the time of the full pressure correction.

## Question

Can retaining every quarter-hour water level and discharge give the forward pressure solution faster, including the shallow steps the earlier acceleration returned to a direct solve?

## Method

Use the exact pressure equations of each retained and hidden quarter hour on the original grid. Compare full direct pressure, the earlier wet-only iteration, a restriction of the still-water inverse to the true set of wet connected unknowns, and two alternatives that solve for the heavily affected shoreline separately. Recompute the current wet areas, connected components, free and fixed nodes and sea reactions on every shallow step. No dry or isolated cell gets an unknown. Use the established wet-only iteration for all fully wet steps at least 0.10 m deep.

First compare three methods against the direct solve on all shallow steps. For the local corrections use a direct inverse of the patch of nodes with instantaneous depth below half the still-water depth or vertices of partly dry elements. Compare addition to a symmetric composition that projects out this patch before the restricted solve and again after. Keep every non-convergence and direct fallback visible. Stop iteration at 60 steps and return to the direct solve if the relative linear residual exceeds 10⁻⁷ or convergence fails.

Choose the fastest passing shallow treatment by median wall time over three alternating runs including initialization. Test on every original-grid frame against both direct and the earlier wet-only iteration in three rotating runs. Check a shoreline and a full-grid sample using the existing retained rows only if the repeated original-grid result qualifies. Time complete crossing calculations, including all safety fallbacks, separately from the rest of the forecast. Check failed dry forcing explicitly.

## Measured

Require unchanged unsupported-case rejection, all release tolerances, no additional strict section failures in either precision, maximum speed discrepancy within 10⁻⁶ m/s and relative linear residual at most 10⁻⁷ for the iterative solutions. Include unprocessed shallow controls. Require lower median seconds than direct and earlier wet-only mode, at least 5% better than the latter on the original grid with two of three paired runs faster, and no mesh transfer regression. Preserve adverse cases. This is a research-only optimisation.

## Results

The restricted still-water inverse stalled on 77 of 163 shallow rows. Adding a local inverse or composing it symmetrically eliminated all 77 stalls. Both retained the unsupported dry case.

The additive patch was faster by median time in the shallow-only comparison of the two patch variants. Across the full 497 frames, the earlier wet-only iteration took 12.95 seconds at the median, the patch took 15.35 and direct pressure took 16.83.

Maximum velocity difference from direct was 2.98 × 10⁻⁸ m/s. All 15,407 release checks passed. The same two native strict misses on each method disappeared in a second integration with double precision.

## Physics

The shore correction preserves the true wet and dry pressure equations. Solving the large patch at every shallow time outweighed the saving in iteration count.

## Prediction

This is a numerical timing trial of the crossing step alone. A time saving on a synthetic run cannot establish an accuracy gain.

## Decision

Reject the shore patch for acceleration. Preserve the earlier wet-only comparator and measure a direct solve with less matrix fill.

## Limitations

These are direct numerical replication and timing tests. Passing them would improve feasible temporal resolution, without showing the physical accuracy of the pressure equations in tidal mud. Shared compute timing is uncertain.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the shore patch for acceleration. Preserve the earlier wet-only comparator and measure a direct solve with less matrix fill.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-shoals-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-shoals-20261229.json)
