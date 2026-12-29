# Can the existing tracer represent an aperture profile by refining only the mouth edge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-split-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Refining the opening worked in development only when the endpoint strips were 1% of the face and both flux constraints were enforced.

## Question

Can two edge points reduce reversed flow in the original piecewise-linear tracer while retaining section flux and the three old triangle vertices?

## Method

Use the first 25 hourly samples only. Split each newly opened face at 2% and 98% of its width. Retain every original vertex, edge point, water depth and the opposite triangle vertex. Within the two small endpoint sections let the velocity transition linearly to a central profile. Preserve original tangential velocity. Compare uniform central velocity with a two-component slope chosen to match the exact depth-times-velocity integral and the summed product of means over all three sections. If no nonsingular solution exists use the uniform trace only and mark the second option unsupported.

Repeat with 1% and 5% endpoint fractions. Check the direction over the complete edge and at the launch one metre into the triangle using the actual barycentric location. Track the opposing linear-profile fraction, change to integrated flux, minimum triangle angles and the smallest subedge dimension. Require all three child midpoints to retain the existing contact. A solver that rebuilds its own crossing classifications would still require separate study.

## Measured

Use the prior signed current, midpoint and integral tolerance. Require at most 5% opposing length, no wrong launch sign and no increase over 10% in peak speed. Keep child triangle skew and substep risks explicit. A route passing only in an infinitely narrow endpoint layer fails this check.

## Results

A uniform centre missed at least one required test at every opening for all three transition widths.

Solving separately for the two interior velocities recovered all six openings on all three grids for the 1% strips. The 2% and 5% strips each left one failing opening per grid.

On the original layout the best passing width generated a triangle angle of only 0.204°. The full and shoreline-refined layouts had minima of 0.334°.

## Physics

The same linear interpolator can represent a narrow transition, but tiny triangles introduce a new crossing and time-step problem. A solved edge profile does not establish stable tracking.

## Prediction

There is no measured velocity profile here to justify a particular strip width.

## Decision

Carry the 1% solution unchanged as a challenge to the polynomial candidate. Do not adopt the sliver geometry.

## Limitations

The proposal redistributes a prescribed velocity over an existing face. It does not change the hydraulic cross section and it cannot recover a measured velocity profile.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry the 1% solution unchanged as a challenge to the polynomial candidate. Do not adopt the sliver geometry.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-split-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-split-20261229.json)
