# Could treating the thin bed boundary and the surface separately produce the missing salt layer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-profile-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Twelve vertical cells improved the salinity difference and both turns, while increasing velocity error.

## Question

The Bay Point conductivity instruments stand about 7.9 m apart. Does a vertically resolved water column develop a materially different shear and salt response?

## Method

Use a one-dimensional stack of equal-volume layers on a column, forced by the measured mean current, lower horizontal gradient and local median pressure depth. Compare two and twelve cells, then check twenty-four. Impose bed stress at the bottom face only and zero surface stress. Apply a linear hydrostatic pressure drive of zero vertical mean. Solve the vertical momentum diffusion equation implicitly with a uniform head adjusted to recover the measured mean exactly. Use quadratic bed friction at the sampled layer speed, then a log-law reference variant with the submerged cell-center roughness determined from the same Chézy relation.

Test ordinary parabolic eddy viscosity and Richardson-limited viscosity and scalar diffusivity following the same 1981 dependence. Advect concentration anomalies according to each layer departure times the adjacent salt gradient. Treat overturn by mass-conserving adjacent pooling. Test 300 and 60 second internal steps. Resolve the Bay Point 4 ft and 30 ft instrument heights independently of the current profiler. Sample velocities at the released fixed bin heights. Compare against the two-layer local control, both reversals and full physical sensor difference. Keep the other sites as current-only or partial controls.

Verify zero forcing, no gradient, reversed axis and layer-sum conservation. Report any positivity limiter. Keep the pressure depth fixed by campaign to avoid selecting cells from the changing tide.

## Measured

Retain an alternative only if velocity and vertical contrast errors improve while preserving reversal timing, conserving the simulated column salt anomaly and remaining reasonable as the mesh changes. Disclose if a result depends on assumed boundary heights or sampled mean placement.

## Results

With logarithmic drag at 60 seconds, the Richardson profile lowered Bay Point salt error to 2,262 µS/cm and flood error to 6.38 minutes. It found 56 of 144 opposing intervals with four false alarms.

Velocity error rose from 5.70 to 7.62 cm/s. Limiting only scalar diffusion gave 6.15 cm/s and found no opposing intervals. Mesh and timestep checks, zero motion, uniform tracer and signed reversal are retained.

## Physics

The resolved concentration structure is informative, but using the same local viscosity to determine the entire momentum profile creates too much shear.

## Prediction

The direct profile fails the joint velocity and chemistry criterion.

## Decision

Keep the vertical salt calculation and test a shared momentum constraint.

## Limitations

This is a column forced by observations, not a horizontally resolved channel. The vertical bed reference and placement of the upper sensor remain uncertain. Increasing mesh count alone does not guarantee accuracy.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the vertical salt calculation and test a shared momentum constraint.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-profile-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-profile-20261229.json)
