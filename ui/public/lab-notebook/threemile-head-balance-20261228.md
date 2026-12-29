# Does the solver preserve a steady energy profile through changes in area?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-head-balance-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The two alternate momentum formulas exactly balanced a synthetic steady water surface at constant total head.

## Question

The hydraulic equations average wetted area at multiple sections. Can that average leave a force at a constant total head?

## Method

Derive a gradient based on mean velocity times discharge difference plus averaged storage area times the change in kinetic head. Compare original momentum flux on synthetic converging and widening sections at equal discharge and equal total head. Check soundness with reversed orientation, constant area and finite differences of both endpoint Jacobians. Include both slow and fast solver implementations.

## Measured

Require zero steady residual in the inviscid idealized case to roundoff, agreement on constant section, and relative Jacobian error below 1e-6 on smooth wet samples. Keep as a separate smooth-flow approximation because it trades flux conservation for better variable-section balance.

## Results

For unequal endpoint areas, using storage-weighted hydrostatic force with the native momentum flux left a residual even at constant discharge and total head. Both alternatives removed it to roundoff.

Both reversed orientations and constant-area identities passed. Independent finite differences verified the four endpoint derivatives. All 146 isolated pressure-build tests passed.

## Physics

One method changes advection and the other the pressure quadrature. The identity applies to wet, smooth, inviscid flow.

## Prediction

Analytic balance alone cannot establish accuracy on real tides.

## Decision

Retain the two checks for comparative experiments only.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the two checks for comparative experiments only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-head-balance-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-head-balance-20261228.json)
