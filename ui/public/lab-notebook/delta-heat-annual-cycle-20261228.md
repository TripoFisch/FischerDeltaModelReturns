# Is a simpler annual heating curve less sensitive to weather from prior years?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-annual-cycle-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Simplifying the seasonal curve did not resolve the difficult months.

## Question

Can a seasonal shape with less short-period structure avoid amplifying anomalous conditions?

## Method

Fit one annual harmonic alone instead of annual plus semiannual. Alternatively use the same two harmonics on the median of independently fitted yearly responses. As a third choice remove per-year offsets before fitting both harmonics, then restore the median prior intercept. Use the same empirical one-day memory rule for each. Do not select by location.

## Measured

Apply climate checks. Require agreement with the locked holdout protocol, including historical data availability and the guard fallback.

## Results

Median yearly curves and removing annual offsets passed in 2024, then failed the 2026 requirements.

A single annual harmonic failed the combined 2024 tests. The same temperatures and fallback stations entered each comparison.

## Physics

More regular seasonal shape alone does not account for a persistently different year.

## Prediction

No alternate cycle passed the two-year selection.

## Decision

Reject these curve substitutions.

## Limitations

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject these curve substitutions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-annual-cycle-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-annual-cycle-20261228.json)
