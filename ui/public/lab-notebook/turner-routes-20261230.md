# Can the channel layout explain the part of the flow error that shear misses?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turner-routes-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Both changes in how channels fill left the current going the wrong way on 145 of 278 rising readings at Turner. The largest pressure responses occurred away from the gauges.

## Question

Does resolving the position of water held along each reach or the motion of that stored water improve reversal timing across the Delta?

## Method

Use precisely the seven development windows, unchanged discharge and stage clocks, five-minute baseline water, source identities, quarter-hour supports, hold references, and passage and neighbor thresholds in turner-shear-20261230. Report both positive and negative outcomes. No closed observations or parameter fitting.

First alternative. Use linear water-level interpolation along each subcritical channel. Integrate the two end basis functions against the level rate rather than assigning each half of the surface to one node. Apply the consistent storage difference to the simulated end stages and the correction, with zero total inventory change. Check a uniform level ramp and sign-reversed gradient. Compare with and without the prior shear law.

Second alternative. Account for the kinetic energy of a linear variation of discharge between the ends. A volume rate S implies Q(x) = Qmean + (1/2 - x) S. Relative to plug flow the squared discharge integral increases by S squared over twelve. Couple the additional vertical water motion through equal pressures at the two adjacent nodes. Solve with nonnegative dissipation and report any numerical instability. Require zero correction in the uniform steady test and no spurious creation of water.

Require improved flow RMSE and MAE, lower absolute timing error, improvement on five starts or more, no station flow or centered stage RMSE more than 1% worse, October rise and retreat direction at least 90% correct and both gross passage ratios within 0.8 to 1.2. A linearized response is only a diagnostic.

## Measured

Local, neighboring and early versus late errors, sign conflicts, continuity residuals and limiting tests.

## Results

Using the location of stored water reduced Turner root mean square flow error from 43.328 to 43.307 cubic metres per second. Including the inertia of water filling the reach reached 43.294. The latter improved all seven starts. Neither corrected the 86-minute lead.

Adding the earlier shear response gave 42.399 and 42.383 respectively. Shear alone scored 42.421. All four combinations failed the rising-pulse direction and gross passage tests.

Free-node and total boundary water balance errors remained below 1e-7 cubic metres per second. All twenty tests passed after separately checking that three slowly decaying responses continued to damp. Both seven-run tables repeated exactly.

## Physics

The distributed storage operator conserves total capacity and the filling law has nonnegative added dissipation. Their largest head corrections reached 1.309 and 0.244 m, too large to treat as small perturbations without locating the cause.

## Prediction

These are development replays with historical inputs. The test does not establish a new forecast or competitor score.

## Decision

Reject both unrestricted applications. Check the high pressure locations before interpreting the small station gains.

## Limitations

A network discretization experiment is not a calibrated new rating. Prescribed hydraulic states and historical inputs contain hindsight. These experiments do not test a new issued forecast.

## Reproduction

Use the derivation and repeat commands under tools/validation/turner_routes_20261230/README.md. The standard-library reviewer can recreate the table from the saved summaries.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · The first 300-step transient did not meet the asymptotic tolerance in three cases. Kept the decay check there and verified the original tolerance at twice the duration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turner-routes-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turner-routes-20261230.json)
