# Can an internal velocity correction reduce the last excess shear without touching any edge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-interior-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A fixed boundary trace left excessive gradients after two separate interior corrections.

## Question

Can operators over a triangle’s interior spread the remaining sixth-degree velocity gradients while keeping every agreed boundary and transfer location?

## Method

After eliminating the discontinuities, the endpoint-smoothed sixth-degree trial still reached 2.29 times the old maximum slope on the 24-hour sample. Keep its exact boundary values and all prior edge checks. Give each affected triangle a local vector field made of its three barycentric coordinates multiplied together and multiplied by any scalar polynomial through degree two, separately in each component. This shape vanishes on every edge and its gradient vanishes at the three vertices. A vertex already above the limit is therefore a precise impossibility for this method.

Measure the peak ratio at all vertices and on a separate triangular lattice of 40 subdivisions. Keep every original point, including the nonuniform edge quadrature. Compare the least-squared gradient correction with a minimax alternative that visits the worst violation, takes a minimum-norm projection step on that supporting half-plane, and repeats. Use the target of 1.90 times the earlier patch maximum to leave a margin, step factor 1.10 and at most 200 corrections per time and triangle. No smoothing across incompatible interfaces. Do not alter a different triangle because one failed.

Require the original gradient, launch, continuity and volume checks again with unchanged tests. Keep the prescribed native release and dynamic offset. Check all three derivatives against directional differences. Use a second independent lattice of 80 subdivisions for surviving alternatives and include every changed time in the later candidate transfer if feasible. Record any blocked portion explicitly.

## Measured

Reject any movement of the corrected edge, failure of the original velocity or sign tests, or within-patch peak-gradient factor over two on any checked control. A necessary vertex or boundary test can end an infeasible alternative early. Preserve the mathematical reason separately from numerical failure or iteration limits.

## Results

At the three vertices the largest ratio was 1.039. On a grid with 40 subdivisions it reached 2.431 before changing the interior.

The energy-based correction reached 2.564. The half-plane projection met its local objective in two trials and exhausted 200 steps in ten. Its final ratio reached 5.528.

Neither alternative qualified for the finer mesh sampling or mixed forcing.

## Physics

The corrector vanishes on every edge. It can change internal slopes and normal derivatives but cannot independently adjust the along-edge velocity.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Reject these two fixed-trace corrections. The iteration cap does not prove that all interior-only corrections are impossible.

## Limitations

A smooth field chosen by a minimax rule is a numerical representation. It cannot establish the actual shear at a physical opening. Dense lattice checks bound the samples, not the exact supremum.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject these two fixed-trace corrections. The iteration cap does not prove that all interior-only corrections are impossible.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-interior-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-interior-20261229.json)
