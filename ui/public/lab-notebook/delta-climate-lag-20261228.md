# Can thermal memory account for a different year or a persistent sensor offset?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-climate-lag-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Treating a recent offset as persistent gave uneven results.

## Question

If a year is persistently warmer than usual, when should we leave that offset in the water?

## Method

Compare anomalies about the prior 28 day local median anomaly with those relative to the prior seven day mean. Use a lag-one slope estimated from matched prior-year residuals alone or a 14-day direct lag slope interpolated exponentially in lead time. Restore these anomalies on the current solar background. Keep the observed station phase and clean anchor.

## Measured

Use the registered climate tests. No optimization of baseline duration or sensor rejection from the scored outcomes.

## Results

A 28-day median reduced 2026 interior daily error 7.18% and inflow error 2.78%. The largest river location lost 10.45%.

The seven-day and direct fortnight alternatives also missed the limits. Using the fortnight rate on the median-adjusted anomaly increased average river error 12.73%.

## Physics

A local offset can contain the event itself. Subtracting it changes the signal whose duration is being estimated.

## Prediction

No candidate passed all locations and seasons.

## Decision

Reject the moving-offset alternatives.

## Limitations

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the moving-offset alternatives.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-climate-lag-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-climate-lag-20261228.json)
