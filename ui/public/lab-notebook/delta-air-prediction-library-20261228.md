# Can the water-weather method run without the study files?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-prediction-library-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The independent local method reproduced all 4,841 station forecasts.

## Question

The additional calendar showed broad gains. A portable implementation must respect point-in-time data and station fallbacks.

## Method

Implement a separate opt-in numerical method that accepts the independently fitted seasonal model, retained air and water coefficients, an issue time, recent accepted water, guarded baseline inputs and a time-stamped forecast. Refit the constrained daily coefficients and two-harmonic air curve from 2021 and 2022 using the same 150-day minimum. Expose explicit replay mode for missing measurement arrival clocks. Verify the calculation hour by hour at every supported issue and station for 426 starts. Check for future inputs, stale forecasts, missing fields, corrupt clocks, changed calibration, suspect water and insufficient support.

## Measured

Require agreement within 1e-9°C with the independent evaluation, no use of future observations or unreceived cycles, and unchanged fallbacks. Retain only as an optional local research method. No online ingestion, default or fish change.

## Results

The weather term affected 4,075 forecasts. Across 1,626,576 hourly predictions the largest absolute difference from the evaluation was below 6.1 × 10⁻¹³°C.

Recalibration used the earlier seasons with measurement-time replay enabled. Removing future observations from the input did not change predictions. Unit checks cover late and stale weather, missing support, a synthetic impulse and incompatible coefficients.

## Physics

A passive response adds heat in the first five days and carries a decreasing share onward. The module takes already available air forecasts and guarded water inputs.

## Prediction

Numerical equivalence confirms implementation, without certifying delivery-time performance.

## Decision

Retain the optional local weather predictor. Keep the default pipeline unchanged.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the optional local weather predictor. Keep the default pipeline unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-prediction-library-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-prediction-library-20261228.json)
