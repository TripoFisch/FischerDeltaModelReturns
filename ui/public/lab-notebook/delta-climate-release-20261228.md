# Does a warm or cold spell relax toward the seasonal temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-climate-release-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Allowing unusual temperatures to relax toward a historical curve gave large gains and two monthly failures.

## Question

The current starting temperature supplies a fixed offset for two weeks. Does thermal exchange instead erase a fraction of unusual heat?

## Method

Fit the daily background on the earlier years. Estimate lag-one memory by regressing tomorrow's anomaly on today's anomaly, only on adjacent available days. Bound memory by zero and one. Predict the decay of the most recent daily anomaly and carry the baseline forward. Preserve short cycles. Compare restoring the anomaly alone on the existing solar background with replacing the seasonal change as well. Skip missing starts and abrupt flatlines.

## Measured

Apply the common tests. Exclude impossible or weak histories and leave the guard unchanged there. Record failure by site, issue month and horizon.

## Results

Following that curve and relaxing the anomaly improved 2024 river RMSE from 1.231 to 1.034°C and interior RMSE from 1.119 to 0.977°C. In 2026 errors fell from 1.097 to 0.920°C and 0.909 to 0.790°C.

River error rose 9.71% in September 2026 and interior error rose 7.03% that August. Restoring only the anomaly also missed monthly limits.

## Physics

Temperature deviations can decay over several days. Historic year-to-year variability makes the fitted normal uncertain.

## Prediction

The monthly limit stops adoption even though both season means improved.

## Decision

Reject using the full historic correction. Test weighting by historical uncertainty.

## Limitations

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject using the full historic correction. Test weighting by historical uncertainty.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-climate-release-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-climate-release-20261228.json)
