# Why is the largest rejected iteration at node 197?

Registered 29 December 2026 UTC after preliminary observations from the
[adaptive-step control](adaptive-step-plan.md). On the October 3, 2026
historical full network, the first private build recovered all baseline
fields exactly. Both undivided rejections had their largest remaining
change at internal node 202, corresponding to source ID 197, a connector
between 237 and 238 (37.92131 N, 121.58960 W). Neither the earlier split
477 nor Tom Paine Slough is on this node. No 237/238 gate rule appeared
in the previous station tables. These details motivate, but cannot prove,
that the nonlinear obstruction is here.

## Physical and implementation audit

Preserve all six [existing development](gate-replay-plan.md) inputs,
conditions, 2.1.3 solver sources and reporting locations. No private
reserve, new field targets, calibration or operational edits. Inspect
channel IDs and the actual native sections at and next to this node.
Trace links, every hydraulic element (including gates, submerged
banks and openings), terminal conditions and topology to the
operational constructor. Compare to the original DWR historical
geometry, a dated public orthophoto and, where available, a dated
Sentinel scene. Resolve alternate names, tributary junctions,
channel changes and any obvious ponds or constrictions. Check
whether shapes or structures are real features. Aerial characteristics
alone cannot verify elevations, roughness or operational settings.

Create a separate copy of the solver in private scratch. Retain
reproducible patches, build settings and digests. Log rejected iteration
history and active geometry. At the original host time step record
progress in both level and normalized flow increments, channel or node
index, worst control surface and proximity to nonlinear thresholds such
as piecewise widths, friction reversals, flow limits orifice submergence
and wet/dry fronts. Identify any persistent two-cycle and its constituents.
Trace individual member equations if necessary. Require exact no-edit
agreement with previously captured traces before using diagnostics.
If the origin is elsewhere, follow the equation evidence. Do not
change bathymetry to make a numerical problem disappear.

## Nonlinear hypotheses

Keep governing equations, step, forcing, time centering, iteration
budget, branch order and acceptance tolerances fixed. Use original
final increments for acceptance checks and never admit a damped
iteration. Test two fallback rules independent of region and forecast
score on the historical October 3 equivalent pair.

- After 8 full unconverged iterations allow underrelaxation of 0.5
  while raw updates exceed the ordinary tolerance. Revert to a full
  step before accepting. Test 0.25 as a stronger fallback control if
  halving leaves retries, and check a later trigger of 16 iterations.
- Test a dynamic factor based on update history. Starting after at
  least two raw corrections, measure the largest signed level component.
  If the predicted largest correction alternates at the same component,
  attempt the vector Aitken factor, clipped to [0.1, 1], returning to
  full Newton when changes shrink or the tolerance is reached. Apply
  one factor to the whole state. Never force acceptance after a failure.
  If evaluation of every ordinate adds significant cost, enter only
  after the first 8 iterations. Measure CPU and wall time.

A further independent alternative where possible is a temporary
smaller step used only as a predictor for the same nonlinear equation
at the original physical step. Exact final control, previous state,
element memory, water and mass accounting are mandatory. Register
new equation-level approaches before testing. Do not treat the
old time division as physically correct merely because it is finite.

## Criteria

Preserve the [numerical identity tests](chadbourne-identify-plan.md).
Check original and parallel branches. Require complete execution,
numerical water and mass closure under 1 ppm, nonnegative states,
original hydraulic forcings, pre-issue rules, no grid or channel edits
and no new failures. Require at most 0.1 µS/cm at every station,
0.0001 ft in water level and 0.01% relative flow error across the two
geometries. Report 0.00001 µS/cm reproducibility separately. Inspect
iterations, median and worst slow spots, cost and rejected-step count.
Check August 19 and November 2 before inferring portability, and all
remaining development dates if a remedy survives. Compare performance
against the unchanged control and at tighter tolerances independently
of station scores. Reject changes that merely relocate the perturbation,
cannot meet acceptance tolerance, introduce an unsafe condition or
select another large unstable branch. New successful numerical controls
still need independent physical and broad forecast tests. No promotion.
