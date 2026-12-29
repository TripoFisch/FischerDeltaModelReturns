# Do the two daily sources survive later measured branch conditions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-chronology-20261229.html) · Feather River outlet temperatures · 2026-12-29 · completed

The selected outlet forecast missed two fewer joint events and raised eight more false alarms.

## Question

Can the selected forecast improve across the prior 39 launch dates in each year and withstand changes in clock or sensor level?

## Method

Lock code, development results and selection before collecting the 2026 branch observations. Compare daily, hourly and day 14 forecasts, the earliest and latest supported warnings and the five previously identified hot days. Remove all post-launch records during a causal check, perturb starting temperatures by 0.3°C and test an earlier observation cutoff.

## Measured

Preserve every trial and denominator. Require lower hourly and daily temperature RMSE and mean absolute error in both development and transfer at matched locations and on day 14. Require no extra joint or separate warm misses or false alarms, no loss on clean observations or at the other downstream sites, and a causal cutoff check. Empty support remains unknown. A date-matched independent issued water-temperature forecast is required to claim a competitor result.

## Results

Over 1,638 site and lead pairs in 2024, daily RMSE rose from 0.809 to 0.955°C. Over 1,424 in 2026 it rose from 0.781 to 0.828°C. Day 14 errors worsened from 0.800 to 1.007°C and 0.985 to 1.094°C.

All 117 input truncations passed. Across the two later summers the prior forecast missed 42 of 43 high-flow hot pairs with one false alert. The candidate missed 40 with nine false alerts. Its longest successful warning was two days.

## Physics

The results remain sensitive to the meter clock and temperature level. No perturbed case cleared the error and warning checks.

## Prediction

Raw temperature persistence was less accurate overall than both methods. There is no verified simultaneous external water-temperature competitor.

## Decision

Reject the forecast. Preserve the stronger earlier reference and its documented warning gaps.

## Limitations

Historical Feather River investigation. Dates ending June 16–17, 2024 and June 15–17, 2026 were known failures and are explicit diagnostics. The broader 39 starts per year in May, June and July were studied previously. Use no 2025 observations. Only documented station matches and issue-eligible predictors may support forecasts. Measured future inputs diagnose the process only. Temperature screens are water conditions and cannot establish fish exposure or operational cause. No production change.

The later measurements were already known for the downstream stations. The new branch records were locked separately. Reconstructed issue-hour inputs cannot establish original reporting delays.

## Reproduction

Follow the isolated offline replay with matching Feather River archives and run python -B verify_outlets.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-chronology-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-outlets-chronology-20261229.json)
