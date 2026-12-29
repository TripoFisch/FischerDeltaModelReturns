# How much do gaps in hourly measurements change the comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-station-support-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The result did not depend on restricting day means to the measured hours.

## Question

Weather forecasts always give a full 24 hours but a partial day can miss the daily high or low.

## Method

Compare daily RMSE changes separately on days with 18 to 23 readings and all 24 available. On partial days recalculate using the issued full-day forecast against the available readings and then paired hours only. Run the same comparison for every station and year, reporting missing cases. Include the two unsupported sites in all tables.

## Measured

Keep all primary scores. Treat any reversal of benefit as sensitivity to observation support. Require no new station degradation above 5% to generalize the result to incomplete days. Missing hours are not proven random or field failures.

## Results

Among 66,672 eligible daily means, 57,246 had all 24 hours and 9,426 had 18 to 23. All 36 station-year groups had partial observations.

On partial days no comparison reversed the direction of change between paired hours and full forecast days. Largest increases were 2.79% and 2.57% under the two definitions.

## Physics

This measures sensitivity to missing hours. It cannot establish what the water temperature was during them.

## Prediction

The partial-day results remained under the registered 5% station threshold.

## Decision

Keep all supported days and publish coverage separately.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep all supported days and publish coverage separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-station-support-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-station-support-20261228.json)
