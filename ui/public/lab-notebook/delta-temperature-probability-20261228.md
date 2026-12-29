# Could probabilities be more useful than a temperature cutoff?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-probability-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Temperature probabilities improved many classifications but missed the most conservative requirement.

## Question

The most accurate temperature did not reliably classify every thermal range. Can we estimate uncertainty about the range itself?

## Method

Use the same past residuals, cohorts and common support as delta-temperature-intervals. Report the empirical fraction of forecasts plus residuals (truth minus prediction) within each stored temperature range, separately for the local, group and equal-weight predictions. Score squared probability error against the measured temperature classification, also excluding measurements within 0.3°C of either edge. Compare against deterministic and similarly calibrated guarded solar estimates.

## Measured

Require a lower probability error than both deterministic estimates and the paired probabilistic baseline across all supported group, year, range and margin combinations, at least 20 observations on each side. Report paired support and reliability bins. This cannot justify changing fish guidance or predicting fish presence.

## Results

The local version beat both deterministic cutoffs and the corresponding probabilistic solar forecast in 20 of 24 comparisons. Both pooling methods did so in 21 of 24.

For interior stations in 2023, excluding temperatures near the white sturgeon limits, the mixed probability error was 0.01831 versus 0.01793 for the seasonal cutoff. Low event counts and serial dependence matter.

## Physics

These probabilities refer only to a measured thermal range. A fish may be present outside it or absent inside it.

## Prediction

Other cases improved, but the gain did not transfer to every group and margin.

## Decision

Keep fish guidance unchanged. Preserve reliability bins and measured event counts.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the uncertainty checks in reproduce.md with the locked temperature estimator and exact stored weather inputs.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep fish guidance unchanged. Preserve reliability bins and measured event counts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-probability-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-probability-20261228.json)
