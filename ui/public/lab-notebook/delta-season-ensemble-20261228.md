# Do previous years warn of seasonal extremes before recent errors grow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-season-ensemble-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Earlier seasons helped characterize extremes more reliably than adjacent leads.

## Question

Will adding earlier weather years or other lead times cover sudden changes more reliably?

## Method

Test two separate alternatives. For 2024 and 2026 blend the current group error distribution equally with residuals at the same lead from up to 28 start days either side of the current calendar position, using all previously scored years in chronological order. Use 2023 as history only for that comparison. Separately for all three years pool available earlier same-group residuals from neighboring leads within two days scaled by the square root of the lead ratio, respecting complete target-day cutoff separately at each lead. Only common eligible verification cases.

## Measured

Use the same criteria as delta-temperature-intervals and delta-temperature-probability over every available group, year and margin for each alternative. Report the missing year and minimum observed coverage. Separate range and classification decisions.

## Results

Using calendar history for 2024 and 2026 covered 75.59% to 79.58% and improved all eight interval scores. The 2023 season supplied history without a score. Nearby leads improved 12 of 12 scores, with coverage as low as 72.79%.

The temperature-range probability comparison passed 12 of 16 calendar cases and 21 of 24 neighboring-lead cases. Neither met its probability criterion.

## Physics

Neighboring leads share verification dates, while earlier years can supply a different range of weather.

## Prediction

The calendar alternative has only two evaluated seasons, so its support is weaker than the reflected method's.

## Decision

Keep calendar history as a research comparison. Reject the adjacent-lead range and both probability changes.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the uncertainty checks in reproduce.md with the locked temperature estimator and exact stored weather inputs.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep calendar history as a research comparison. Reject the adjacent-lead range and both probability changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-season-ensemble-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-season-ensemble-20261228.json)
