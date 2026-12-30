# What interrupts the tighter weir solve during initial overtopping?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-precision-transition-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Tight numerical solves failed when the pool and river reached almost exactly the same level, away from the crests of the weirs. The installed tolerance completed all three step sizes.

## Question

The default Sturgeon run succeeded but two tighter tolerances stopped near the same step. Is this a timing issue, a new gate opening or a failure to conserve water?

## Method

Reproduce the isolated three-node case with the original time series. Run the default tolerance, both failures and an intermediate value on 300, 150 and 75 second steps. Use native exchanges and record the first reported failure, neighboring input samples, prior successful state, three node flows and opening crests. Check if interruptions coincide with any opening elevation. Do not force a solution or change the operating tolerance.

As a diagnostic for a discontinuity at opening rather than a regional calibration, test three distinct gates one at a time by repeating the same forcing with that gate disabled, only when the full set fails. Keep the same basin. Compare error timing and conditional behavior without using these counterfactuals for production.

Check sensitivity to output sampling at the satellite pass and maximum cumulative water error on successful runs. Reject a claim of harmless convergence based on a single successful coarser run. Keep prior failures in the report.

## Measured

First failed time, crest proximity, solver errors, water budget, success count, time-step sensitivity, condition at each gate.

## Results

The 300, 150 and 75 second steps all completed at the existing 0.0001 tolerance and at 0.00002. All six unmodified gate trials failed at tolerances of 0.000001 or 0.00000001. At 300 seconds these interruptions fell at 14:45 and 14:35 UTC on February 9. With smaller steps the first failures moved to February 7.

Across the original tests and the 18 one-gate closures, every one of 20 failures occurred on a flat stretch of the prescribed water level. The last pool surface was within 0.00000000005 m of the river, while the nearest crest was at least 0.183 m away. The test did not support a crest crossing as the immediate cause.

At 300 seconds, disabling either of the two lower connections prevented the failure. Closing the highest one changed neither failure time. At the two shorter steps, removing one of the lower connections delayed the failure until February 16. The result depends on the combination of open connections.

At the installed tolerance, cumulative imbalance stayed below 0.002 m³ on 150 and 300 second steps. The 75 second test reached 1.181 m³. Successful full-pool levels at the image time differed by under 0.000001 m. The full diagnostic repeated exactly.

## Physics

The same stage at all bank connections creates prolonged near-equilibrium. The numerical problem can be studied near zero head difference without changing a surveyed crest. This setup alone does not prove a defect in a specific equation.

## Prediction

This is an isolated numerical stress test. Neither the plateau nor an artificial closure establishes a failed real forecast.

## Decision

Keep the operating tolerance. Reject adjusting a crest or suppressing a physical gate. Examine how the flow law and nonlinear solve handle equal heads and reversals.

## Limitations

A disabled gate changes basin storage and therefore the timing of the other flows. Its behavior is diagnostic only. No operating change from the test.

## Reproduction

Add tools/validation/mccormack_live_pool_20261230 to that study's Python search path and run python tools/validation/pool_precision_transition_20261230/precision.py ARCHIVE SUPPORT twice. Compare with precision.json. Closed nodes are counterfactuals. Null means all openings are available.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Stored failed states alongside successes. No changes to real gate settings or numerical tolerances.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-precision-transition-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-precision-transition-20261230.json)
