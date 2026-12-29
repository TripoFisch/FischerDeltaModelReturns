# Is a turning salt front different from a steady offset?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-test-turn-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A turning-front rule won all 21 development comparisons over both five and fourteen days. The Collinsville margin was sensitive to a modest gauge change.

## Question

A short fit to the issue time won the five-day Collinsville comparison in October but hurt the earlier October launch. Can a disagreement between the past day and past week distinguish those cases?

## Method

Freeze the earlier nonlinear tide response. Detect a direction change when the difference of the last two 25-hour means and the prelaunch seven-day astronomical residual trend have different signs, and the latest excursion would shrink the closing level offset. Use only prelaunch information for this decision. At a turning front apply the bounded estimate of the level at the launch instant instead of the closing-cycle mean difference. Keep the original adjustment everywhere else.

Challenge this mechanism with a stricter change rule requiring the latest difference and one week of fitted movement to exceed 3% of the recent mean or 5 µS/cm. Compare using two adjacent 50-hour windows, requiring simultaneous 25- and 50-hour support, requiring opposite decisions on each clock and using the wrong-direction complement as a negative control. Also test the 25-hour change rule at the stations between two measured end members only.

Assess coverage, all earlier regional and competitor comparisons, the individual launches, exact support, and CSE error under ±3% input perturbations. Compare the apparent result to the stronger product tide alone. Record rejected alternatives and retain independent support as a future gate. No transfer target may enter this study.

## Measured

Before any transfer assessment, require gains across all three prior Collinsville launches and all comparison groups, report separate large station losses and ensure there is a noise test. The test was motivated by only three dates, so preserve all outcomes as exploratory.

## Results

The five-day Collinsville errors were 1,340, 1,216 and 867 µS/cm, compared with 1,348, 1,410 and 880 under the earlier estimator. At the middle start the latest change was +216 while the fitted weekly slope implied −452 per 25 h. Reducing training readings by 3% raised the new error to 1,245, just above 1,242 for QUAL. Raising them by 3% gave 1,191.

On the 122 supported cases the average fell from 293 to 285 over five days and from 343 to 334 over the whole window. The strict five-site comparisons won 15 of 15 at each horizon. Across the network 73 of 122 beat the held reading over fourteen days.

Four full-window cases were over 5% worse, including Middle River at Undine Road and Old River near Tracy. The 50-hour alternative still missed Collinsville. Updating sites in the opposite regime caused 14 large losses. The regional second week was slightly worse than the simpler product tide, 365.7 versus 365.5.

## Physics

An offset from two adjacent tides may become stale when the direction of change reverses. A three-percent scale test can also erase the smallest gain.

## Prediction

This is a hypothesis derived after inspecting three starts. Repeated wins do not establish performance on independent events.

## Decision

Retain the direction change as exploratory. Prefer a separate blind comparison of the product tide and the turning rule. Neither was applied to transfer observations.

## Limitations

The turning criterion is a post hoc physical hypothesis derived from development behavior. A sign change may represent sensor noise, spring-neap modulation or an episodic freshwater input. It does not identify any causal pressure or inflow.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the direction change as exploratory. Prefer a separate blind comparison of the product tide and the turning rule. Neither was applied to transfer observations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-test-turn-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-test-turn-20261229.json)
