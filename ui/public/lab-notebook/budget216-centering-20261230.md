# Can a projected tide give a less stale 25-hour inlet mean?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-centering-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

Filling a half-window with estimated tide cut short-window Freeport error. Keeping that displacement for two weeks made the result worse.

## Question

Does estimating the unsupported half of a centered mean improve the Freeport Delta fallback over actual future 25-hour averages?

## Method

Reproduce the earlier offline no-provider fallback on the same seven development origins and six imposed reporting delays. Use only the measured prefix at each cutoff for the phase estimate.

Evaluate a half-window update, a quarter-weight update and an update decaying over 25 hours. Include the earlier fixed arrival route as a comparator, with all measured target windows unchanged.

## Measured

Evaluate earlier first-day centers and all fully measured centered targets through day 14, including absolute error and issue-wise gains. Quantify the inferred volume change and observation sensitivity.

## Results

The full displacement improved only two of seven 14-day comparisons. The earlier fixed-arrival method improved six and scored 63.42 m³/s.

Without the influential November 19 start, the first-day hold scored 11.13 and the phase replacement 11.44 m³/s. Every start remains in the main result.

At 24 hours of reporting delay all three phase alternatives worsened the short-period error.

## Physics

Adding projected point values recenters the estimate but can create a large, unexplained sustained freshwater difference. On November 19 the implied extra volume over scored centers was 66.85 million m³.

## Prediction

The full update lowered first-day RMSE from 43.23 to 22.23 m³/s yet raised full-period error from 65.54 to 65.62. A quarter update and a 25-hour decay missed safeguards too.

## Decision

Retain the held fallback. Test a conservative timing redistribution on the separate fixed-arrival calculation.

## Limitations

The new half window is predicted rather than observed. This is a fallback sensitivity, not an issued forecast or a substitution for provider forecasts.

Complete first-day comparisons cover only 11.5 center-hours per issue. Timing scenarios are retrospective sensitivities.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:58 UTC.
- 2026-12-30 · Closed at 19:00 UTC. Retain the held fallback. Test a conservative timing redistribution on the separate fixed-arrival calculation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-centering-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-centering-20261230.json)
