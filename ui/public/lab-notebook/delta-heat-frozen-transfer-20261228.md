# Can a confidence-weighted thermal forecast work on an untouched year?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-frozen-transfer-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The locked temperature forecast passed its independent 2023 historical replay.

## Question

Only midpoint and historic confidence weights cleared two development seasons. Which forecast can we rely on?

## Method

Select confidence as the sole primary because its daily RMSE is lower than equal in both groups and both years. Weight the seasonal correction by residual variance divided by the sum of residual variance and variance across pre-2023 fitted year curves. Lock source and coefficients before reading 2023. Test the planned 2023 starts once. Keep midpoint secondary. Confirm the baseline clock, restore from clean prior day after a plateau, and recompute the candidate from scratch on representative dates. Carry failures forward.

## Measured

Use the same coverage, untouched site, nonoverlap, month and nine-error tests against both controls. No switching candidates after the test. No operational or fish outcome claim. If any test fails, retain as exploratory and record why.

## Results

Across 11,393 river station-days, daily-mean RMSE fell from 1.1507 to 1.0559°C. On 11,095 interior days it fell from 0.9788 to 0.8987°C. Holding the reading gave 1.3529 and 1.2292°C.

Day-14 errors fell from 1.3599 to 1.2076°C and 1.2435 to 1.1010°C. Every eligible one of 1,627 station starts passed independent recalculation. Both groups passed isolated starts, site, month, second-week and day-14 checks.

## Physics

The same pre-2023 coefficients and uncertainty weighting were used in all seasons. Two sites kept the guard.

## Prediction

This is a measurement-time historical comparison. No same-clock competitor or original feed receipts support a live forecast claim.

## Decision

Retain the confidence rule locally and verify the reusable implementation. Keep default operations unchanged.

## Limitations

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the confidence rule locally and verify the reusable implementation. Keep default operations unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-frozen-transfer-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-frozen-transfer-20261228.json)
