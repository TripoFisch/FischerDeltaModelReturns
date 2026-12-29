# Do different water bodies respond to different weather footprints?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-footprint-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Fitting a separate weather footprint barely changed the average.

## Question

The same point forecast may overstate warming in marine water and understate it inland. Fit only earlier meteorological exposure and water memory.

## Method

Fit a normal for each native air series from the accepted 2021 and 2022 proxies. Use active faces of constrained least squares to fit prior water anomaly plus the four contemporaneous air anomalies. Require nonnegative gains with sum at most one. Also test a simpler two-column coastal versus inland contrast by averaging north and south at each longitude. Apply the same five-day decay, guard and calendar as delta-air-daily-test. Preserve zero-gain and uncalibrated stations. The fitted weights are exposures, not sensor locations.

## Measured

Compare with the fixed single-point five-day forecast. Require the same strict whole-period, week two, day 14, tail and worst-site checks in each year and group. These are development comparisons. No live change.

## Results

Across six comparisons the four-corner fit reduced mean relative water RMSE about 0.0072%. The coastal and inland split increased it by 0.0943%.

The four-corner fit passed all checks in only one group and year. The two-column estimate passed none. Reproducing the original weights reproduced all baseline scores.

## Physics

Historical covariance can identify a useful exposure without identifying the actual origin of heat.

## Prediction

The extra spatial flexibility did not provide a reliable accuracy improvement.

## Decision

Keep the fixed regional weather estimate and reject both fitted alternatives.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the fixed regional weather estimate and reject both fitted alternatives.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-footprint-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-footprint-20261228.json)
