# How much of the Gridley temperature error is inherited upstream?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-transit-20261229.html) · Feather River outlet temperatures · 2026-12-29 · completed

A large part of Gridley error coincided with error just below the Afterbay junction.

## Question

Does a better below-junction estimate remain useful at the downstream gauges?

## Method

Compare the original forecasts, propagation of the predicted outlet difference, partial influence and uptake toward local equilibrium at FOW and Gridley. Separately give a diagnostic using later measured FTA temperature at concurrent and delayed arrival times. Do not select an operational option from the later measurement.

## Measured

Preserve every trial and denominator. Require lower hourly and daily temperature RMSE and mean absolute error in both development and transfer at matched locations and on day 14. Require no extra joint or separate warm misses or false alarms, no loss on clean observations or at the other downstream sites, and a causal cutoff check. Empty support remains unknown. A date-matched independent issued water-temperature forecast is required to claim a competitor result.

## Results

Replacing the FTA forecast with the later measurement lowered the apparent Gridley RMSE from 0.823 to 0.314°C in 2024 and from 0.791 to 0.150°C in 2026. Using the previous day gave 0.478 and 0.357°C on smaller paired samples.

The selected half-transfer correction instead raised Gridley error to 0.924°C and 0.814°C. Full transfer and delayed uptake also worsened that gauge in both years.

## Physics

Concurrent errors can share forcing and model structure. A large diagnostic gain does not establish a travel time.

## Prediction

Later upstream observations are unavailable to an issue-time forecast. The issue-time correction regressed at Gridley.

## Decision

Reject the correction and prioritize direct evidence about the mixed outlet.

## Limitations

Historical Feather River investigation. Dates ending June 16–17, 2024 and June 15–17, 2026 were known failures and are explicit diagnostics. The broader 39 starts per year in May, June and July were studied previously. Use no 2025 observations. Only documented station matches and issue-eligible predictors may support forecasts. Measured future inputs diagnose the process only. Temperature screens are water conditions and cannot establish fish exposure or operational cause. No production change.

The later measurements were already known for the downstream stations. The new branch records were locked separately. Reconstructed issue-hour inputs cannot establish original reporting delays.

## Reproduction

Follow the isolated offline replay with matching Feather River archives and run python -B verify_outlets.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-transit-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-outlets-transit-20261229.json)
