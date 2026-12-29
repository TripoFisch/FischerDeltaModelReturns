# Could the apparent salt gain be numerical diffusion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-convergence-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The improved intrusion length survives grid refinement. A too-small or too-large swing can still be sensitive to numerical diffusion.

## Question

First-order and slope-limited estimates differ, and a subset of the depth-resolved runs did not meet the cycle tolerance.

## Method

Rerun the fixed reference and representative extrema under two refinements in space and time. Compare last-cycle change, three-cycle drift and longer means. If the velocity profile oscillates, bracket full settling and report the count. Keep failed runs in denominators. Inspect the impact of a single temporary transport direction reverse. Disallow promotion if the signal relies on loss of stability or high numerical diffusion.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

Eight-layer maximum error at 500, 250 and 125 m was 1.96, 1.94 and 1.94 km with limited advection. At 125 m with 16 layers it was 2.02 km. Minimum error was about 3.61 km in both fine runs.

At 500 m the lower-order transport improved apparent tidal swing error from 2.53 to 1.78 km while worsening the maximum from 1.96 to 2.16 km. The 125 m 16-layer swing error reached 3.04 km.

## Physics

Refinement does not remove the penetration benefit. Numerical smoothing changes the balance between advancing and retreating fronts. The complete matrix uses cycle stopping and a fixed hydraulic clock rather than a separate full three-cycle extrapolation.

## Prediction

The disappearance of a swing error at coarse resolution would be misleading.

## Decision

Keep the finer control and explicit swing check.

## Limitations

Laboratory and idealized field reconstructions, not forecast leads. All reported reach distances use full-scale units. Initial screening includes results at the cycle limit and identifies the separate settled counts.

Delft appendix located before registration. Do not use measured salt limits to choose physical parameters. A sensitivity test on a known flume is a development experiment. Preserve untouched field and operational records.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-convergence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-convergence-20261229.json)
