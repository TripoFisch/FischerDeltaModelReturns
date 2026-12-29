# Can earlier misses give a useful temperature range?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-intervals-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Past errors improved interval scores but gave narrow ranges during some warm spells.

## Question

A two-week point estimate conceals uncertainty. Can we give a range using completed forecasts alone?

## Method

Evaluate the fixed guarded solar and seasonal estimates on the same 24-hour target means and supported days. Use only errors from earlier starts whose full target day ended strictly before issue. Construct central 80% ranges using signed residual percentiles by station and lead, by six-station group and lead or a half-weight mixture. Use the most recent 56 elapsed starts of the same year, at least 20 site and 60 group records. Apply one mask to all alternatives. Compare interval width, measured coverage and the mean width plus ten times the error outside it.

## Measured

Require the paired seasonal method to lower the interval score over the corresponding baseline in every year and group overall and in week two. Overall coverage for any recommendation must be 75 to 85 percent in every group and year. Print day 14 and spaced starts too. No cross-year training, live or independent coverage claim.

## Results

All three methods improved the paired score in 12 of 12 group and year comparisons across the full horizon and week two. They used 52,575 supported daily forecasts. The point estimates and histories were fixed.

Nominal 80% coverage ranged from 67.0% to 80.6% using each gauge, 72.1% to 81.8% using its group, and 70.0% to 82.0% using both. None passed every coverage requirement.

## Physics

Past signed misses are correlated across nearby starts. A quiet training window can leave a forecast poorly protected.

## Prediction

Better interval scores did not ensure that the ranges contained enough measurements.

## Decision

Reject the three signed-error ranges for general use.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the uncertainty checks in reproduce.md with the locked temperature estimator and exact stored weather inputs.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the three signed-error ranges for general use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-intervals-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-intervals-20261228.json)
