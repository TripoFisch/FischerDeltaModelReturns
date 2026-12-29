# What water actually connects the two entrances to the interior sensor?

Registered 29 December 2026 UTC. The [2024 Sentinel-2 image](node-197-sentinel.png)
shows a branching system of western and eastern waterways terminating
in residential canals. A second interior response, beyond that
of the entrances, is plausible. The October one-body reconstruction
found that momentum can increase the interior tide. A simulated
western gradient gave opposite outcomes depending on how the earlier
openings were represented. Use that observation to ask two distinct
mechanism questions. Do not select a route, length, area or parameter
by its effect on stage error.

## Evidence before any simulation

Check the published 2022 USDA aerial at both the two entrances and
the DBD arm. Preserve an orthorectified small window spanning all
visible residential routes with bounds, date, source URL, projection
and digest. Use the existing Sentinel-2 chip for a second view. Locate
any crossings, isolated water bodies or barriers. Use the frozen
pool_water.json display samples only to estimate geographic distribution.
Credit the OpenStreetMap sources. Count their proximity to traced paths
and verify exclusions. An aerial view alone establishes no bed, pump
behavior or hydraulic restriction. Register path coordinates and
consequent compartment definitions *before* computing a distributed score.
Do not use any isolated lakes as evidence of connected area.

## Conventional independent mechanism

Retain the same [stage pair](discovery-measurement.md), original
hypsometry, directional losses and unilateral eastern constraint.
Test entrance inertia without replacing the one-way law. In a
backward Euler step the tentative drive includes the old momentum,
so the constraint applies to Q rather than to head alone. Close a
prohibited branch only when the unconstrained *new* Q would be
negative. Closure at Q = 0 does no work. Retain and report the
change in kinetic energy and numerical damping over sign changes.
Verify the semismooth unilateral condition analytically and by
repeated ramps, adverse heads, still water and time refinement.
Report violation of any flow rule and reject spurious energy.

Test the same moving areas C, 1.5C and 2C and same plug-length
alternatives as [the original study](discovery-inertia-plan.md).
Use the zero gradient, measured exterior plus unmodified model
difference as the primary comparison, all three alternative model
gradients and the previous ±5 and ±10 minute west-only wave bounds.
The latter shifts test sensitivity without shifting the measured
eastern signal or the target. Keep common datum offsets ±15 cm.
Check whether gains are due to the changed direction rule or to
inertia alone. Use all six development dates including October 3
and the same support cuts as the [western audit](discovery-west-plan.md).

## Higher-risk spatial alternative

Divide the original water body into a forward and interior storage
component. Keep each row of the original storage curve exactly in
sum. Connect the interior by a moving plug with passive losses. For
a distinct route control, retain every exterior coefficient and
constraint and compare a free-direction pair at the original
conserved totals. Require a nonnegative integral volume, no
unaccounted internal loss, no spurious work and a consistent
positive directional solution at each accepted step. Check
convergence against 15 s and conservation to 1 part per million
or better per compartment. Require a still-water test, a linear
inertial response control, an energy ledger and a resolution test
against the undivided case. Test a low-loss and a dissipative
interior, and challenge assumptions about lateral storage and the
interior moving area independently. If no continuous path is
supported, do not infer a two-body geometry from score.

## Thresholds and interpretation

Compare each to the archived opening and the corresponding static
and one-body configuration. Use the original full-window stage,
tidal constituent, RMSE, MAE, date count and 5% loss vetoes. Keep
the same criteria in first 24–144 h and second week tests as the
western audit. Require no increase in error under the hourly or
influence checks. Report sensitivity to uncertain pressure and area
without tuning a correction. A positive primary outcome on an
unmeasured gradient that reverses on another credible case remains
conditional. Short-term forecasts are not tested by forcing with a
measured future tide. No changes to published settings, protected
observations or holdouts.
