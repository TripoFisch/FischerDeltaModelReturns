# Can turning along the river mouth ease the strain in its surrounding water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-tangent-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Combining a turn parallel to the opening with an interior correction met all gradient checks, with one launch exception.

## Question

Do launch and continuity survive if velocities are allowed to turn parallel to the opening, preserving the full target normal speed?

## Method

At the same 12 endpoints keep the assigned normal component but add a free speed parallel to each mouth. Where more than one normal is assigned, freeze the endpoint. Recompute the same rounded sixth-degree edge shape at every touched triangle, which must preserve the old midpoint and integrated transport on every adjacent edge and the exact prescribed mouth normal. Independently check those properties.

Over the common time-specific triangular patch, repeatedly project the worst ratio above 1.90 onto its local linear supporting plane. Use both the original points and a 40-division triangular grid. Permit up to 200 projections per time and return the best iterate including zero. Cap each tangential change at the magnitude of that endpoint's original shift. Try a separate unrestricted projection if bounded movement is insufficient. Recheck survivors on an 80-division grid, all native launch points, the dynamic offset and the old closure and speed checks.

As a distinct alternative, jointly vary the same bounded tangent speeds and the interior-only bubbles from the previous study, minimizing the same peak and retaining the best iterate. All coefficients must be solved using the current time alone. Reserve the mixed forcing on three geometries as transfer for any complete solution.

## Measured

Use the unchanged gradient ratio ≤2 and 1.10 maximum speed test. Require the previous launch, closure and transport tests too. Reject any failure. A stopped projection without a feasible solution is inconclusive about other shapes.

## Results

Bounded and unrestricted turning on their own peaked at 2.123 times the old gradient. Joint turning with interior freedom passed at 1.951 on the independent 80-division grid in development.

The joint alternative passed all gates on the shoreline-refined and full grids. On the stronger original mesh it passed gradient on the 40-division lattice but failed launch direction once at channel 464, opening 27, row 148.

The independent 80-division grid was reserved for passing alternatives. It was not examined in that one failed case.

## Physics

Changing both shared and interior velocity components provides freedom to suppress a local gradient without changing through-flow.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Preserve the sign failure. Test the distance from the mapped axis to the launch independently of the chosen instantaneous velocity shape.

## Limitations

Changing the velocity parallel to an opening may affect later trajectories. This is a numerical test with no observed local velocity field and no bank-friction or turbulence closure.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the sign failure. Test the distance from the mapped axis to the launch independently of the chosen instantaneous velocity shape.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-tangent-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-tangent-20261229.json)
