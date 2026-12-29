# Is the vertical motion credible across scales?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-vertical-grid-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A finer grid removes an accidental agreement with the Rome front speeds at a frictionless wall.

## Question

A 2D nose can arrive at a detector on time by overmixing.

## Method

Run three or more vertical and horizontal resolutions at fixed aspect ratio, advection limits and transport coefficients. Compare the leading 1% signal and 10% and vertical average to the original Rome detector. Test molecular viscosity with an explicit stable scalar diffusivity and a second, dissipative bound, two limiter choices and free versus no slip. Record quality and convergence, including all excluded runs. Keep the first working grid as the named primary.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

With free slip, mean absolute error at 24, 48 and 96 cells through the water rose from 0.00335 to 0.00468 and 0.00713 m/s. Including wall friction reversed the trend, from 0.01679 to 0.00744 and 0.00474 m/s.

At 96 cells the free-slip result ranged from 0.00711 to 0.00713 m/s over the depth mean, near bed, leading and tenth thresholds. A stronger limiter gave 0.00619, the more dissipative coefficients 0.00674 and twice the horizontal spacing 0.00648.

The maximum Courant number in all 45 configurations stayed below 0.357. A release with an internal density step can start above one in the normalized concentration. Its initial maximum is the relevant bound.

## Physics

The influence of the wall changes as the viscosity becomes resolved. Detection threshold alone cannot reconcile the grids.

## Prediction

No converged high-accuracy speed estimate. The two boundary choices approach the data from different sides.

## Decision

Retain the full resolution envelope. Do not select the most favorable mesh as a fitted roughness.

## Limitations

These errors concern laboratory reconstructions. Uncertain gate kinematics, two-dimensional flow and the simplifying density approximation limit transfer.

The Dutch figures and the Rome and Taiwan tables were read before specifying this experiment. No laboratory value is a modern Bay station. Fixed idealized conditions, two spatial dimensions and no field coefficients fitted. Validate transfer in an independent facility before relying on a result.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-vertical-grid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-vertical-grid-20261229.json)
