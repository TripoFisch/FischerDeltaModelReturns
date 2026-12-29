# Does heat arrive in water that was warmed days earlier?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-queue-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The delayed heating term was almost absent in the earlier training data.

## Question

The first blend assumes that one air value can explain a daily change throughout the Delta. Upstream water may still be arriving after the air cools.

## Method

Use the supported 2021 and 2022 daily rows only, adding the mean regional air anomaly of the preceding three complete days as a delayed heat input. Estimate the least squares fit with nonnegative gains summing to at most one including the prior water gain. Fit the original equation again on the exact same rows. Forecast with the prior two air values and day zero, then the frozen GEFS control through day five. Later weather anomalies are zero and the queue continues to empty. Retain the original equal blend with the seasonal method. Verify a delayed pulse, nonnegative weights, and reduction to the no-delay equation. Require 150 fit days.

## Measured

Apply all delta-forecast-air-change checks on both calendars, and require lower pooled RMSE than the same-row control in each year and group. No inference of measured transit times.

## Results

Only Rio Vista had a positive fitted delayed weight, about 0.00175. The other nine supported stations assigned zero to the delayed proxy.

Mean relative gains were 8.96% and 8.95% for the queued and same-row control variants. Both passed ten of twelve checks, with two failures in 2026. A synthetic pulse contributed on days two through four exactly.

## Physics

A delayed copy of regional air is a weak proxy for upstream water. A near-zero gain cannot rule out heat transport.

## Prediction

It did not beat the matched control throughout the region.

## Decision

Reject this proxy. Measure upstream water and transit directly before inferring an advected contribution.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject this proxy. Measure upstream water and transit directly before inferring an advected contribution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-queue-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-queue-20261228.json)
