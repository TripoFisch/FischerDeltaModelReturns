# Can the same cubic tide correction work on a very narrow triangle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-conditioning-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Solving on a regular reference triangle removed the numerical failure. It did not remove the strongest current errors.

## Question

Do long and thin triangles explain the failed whole-grid continuity checks and high velocities?

## Method

Keep the original area, mean and zero choices as failed controls. Recompute the identical piecewise cubic in normalized coordinates on a fixed reference triangle. Transform every physical potential derivative by the affine Jacobian. Derive the complete physical gradient at each edge midpoint, including its normal transport from exact integrated flux, before taking the normal derivative in reference coordinates. Check against the original polynomial, including centroid velocities and rejected bounds. Use the complete original mesh subset and no second grid.

Locate the highest speed errors, narrowest cells and maximum trace residual. Report triangle numbers, aspect, depth, station adjacency and frame rather than smoothing them away. Control with a simultaneous translated and rotated manufactured element and compare the solution across near-singular and regular geometry. Test integration across the fixed shared edge orientation.

## Measured

Require the same flux, divergence and velocity gates, including the 0.001 m/s peak allowance. A roundoff improvement cannot excuse a physical speed spike or an unwanted local reversal.

## Results

Triangle 38 had a length-to-altitude ratio above 34,800. A rotated manufactured constant-transport test reached a maximum difference of 1.32 × 10⁻¹². On the grid the hourly tide-aware area-weighted flux bound improved from 0.0134 to 6.27 × 10⁻¹¹ m³/s.

The same case retained a 0.311 m/s peak discrepancy at row 219 in triangle 12737 with aspect ratio 7.6. At 508 of 15,624 active opening-edge comparisons, the midpoint of the extra flow opposed its signed edge mean.

## Physics

The numerical instability and the peak differences are distinct. Shared-edge transport can be continuous while local flow differs from the required section mean.

## Prediction

No claim is made about the sign of the total velocity at a real meter. The test concerns only the added field.

## Decision

Keep the reference-element calculation for numerical controls. Do not promote the local profile choices.

## Limitations

The finite element conditioning test addresses coordinate sensitivity, not whether the underlying redistribution models real channels.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the reference-element calculation for numerical controls. Do not promote the local profile choices.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-conditioning-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-conditioning-20261229.json)
