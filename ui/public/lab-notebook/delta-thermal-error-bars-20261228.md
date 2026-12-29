# How large can the temperature miss still be?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-error-bars-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

A two-week forecast still missed by about two degrees on difficult days.

## Question

What are typical and exceptional errors for each day of the selected temperature forecast?

## Method

Build an empirical distribution of absolute daily-mean errors by group and forecast day. Tabulate RMSE, bias, median and 90th percentile. Split out locations left unchanged. Repeat on every fourteenth start and report per-location gains against guard and holding, and uncertainty by dropping the single largest-contributing start in each group.

## Measured

Use historical spread only. Do not label these as calibrated forecast intervals or independent samples. No retuning. Mark unavailable support.

## Results

The 90th percentile of absolute day-14 daily-mean error in 2023 was 1.92°C at inflows and 1.70°C inside. In 2024 the corresponding values were 2.13°C and 2.18°C, and in 2026 they were 1.93°C and 1.62°C.

Dropping the largest contributing start in each group left a positive total reduction in squared error in all three seasons. The day-by-day tables also show spaced starts.

## Physics

These empirical error distributions apply to the evaluated seasons and stations.

## Prediction

They are descriptive historical spread. They do not establish future interval coverage.

## Decision

Report magnitude and tails with the promoted research forecast.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Report magnitude and tails with the promoted research forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-error-bars-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-error-bars-20261228.json)
