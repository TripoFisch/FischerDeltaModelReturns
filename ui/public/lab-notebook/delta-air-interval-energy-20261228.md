# Does the past error of the two heat estimates tell us how uncertain to be?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-interval-energy-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Pooling two error histories came close to the target while missing one check.

## Question

A single sequence of weather predictions may understate the range of temperatures when a cold or warm period persists.

## Method

Use the same pooled earlier errors as delta-air-calibration-interval. Recenter an equal mixture of seasonal and weather residuals at the weather estimate. Separately use the root-mean-square of the two radii, an equal-power combination that does not presume cancellation. Use the equal mixture for both sets of temperature probabilities. No outcome-dependent weights or site-specific switches.

## Measured

Use all delta-air-effective-days rules on both alternatives with the same observations and dates.

## Results

The distribution mixture delivered 74.67% to 84.52% coverage. The equal-power radius gave 74.86% to 84.65%.

Both met 11 of 12 joint comparisons. Their common probability estimate improved 22 of 24 scores.

## Physics

The methods share temperature observations and many forecast components. Averaging their errors does not remove common shocks.

## Prediction

Minimum coverage remained below the registered 75% threshold.

## Decision

Do not round a near miss up to a pass. Keep both as diagnostics.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Do not round a near miss up to a pass. Keep both as diagnostics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-interval-energy-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-interval-energy-20261228.json)
