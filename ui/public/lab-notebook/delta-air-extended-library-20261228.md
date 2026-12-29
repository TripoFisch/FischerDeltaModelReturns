# Can the full two-week forcing be reproduced without changing the five-day function?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-extended-library-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The optional 45-field weather input reproduced all 4,841 station forecasts.

## Question

All five extended variants passed. The smallest average relative error came from smoothing the later air anomaly over three days.

## Method

Implement only the trailing-three-day variant as a second explicit input type in the opt-in temperature module. Require one 45-field control with the same issue and provenance safeguards. Recompute all supported 336-hour forecasts and compare with the independent reconstruction and each saved daily error. Verify exact original first five days, missing cycle fallback, constant forcing, no influence from later forecast hours and the shorter input behavior.

## Measured

Require maximum absolute error below 1e-9°C and unchanged short forecasts. Keep unsupported stations on the earlier reference. This is an optional research path. Do not wire it into production.

## Results

The maximum discrepancy across 1,626,576 hourly temperatures was below 6.1 × 10⁻¹³°C. All first 120 hours agreed exactly with the shorter library input.

Of these, 4,075 forecasts changed after day five. Missing calibration and flagged starting data keep the reference. The independent error series reproduced every daily value on the original masks.

## Physics

The additional forcing uses three consecutive air departures per day, in order, from a single prior cycle. Late weather keeps the seasonal estimate.

## Prediction

Reproduction and time-order tests establish implementation correctness. The spring and stress checks restrict how broadly the gain can be used.

## Decision

Keep the longer option explicit for local comparisons. Preserve the five-day behavior and the default pipeline.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the longer option explicit for local comparisons. Preserve the five-day behavior and the default pipeline.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-extended-library-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-extended-library-20261228.json)
