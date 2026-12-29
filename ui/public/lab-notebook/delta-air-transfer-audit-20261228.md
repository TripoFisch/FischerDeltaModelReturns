# Did missing data or one warm event dominate the weather result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-transfer-audit-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

A few start dates accounted for a large share of the missed safeguards.

## Question

The first five-day response improved average errors but had two safety failures.

## Method

Using the locked half5 and each new weather prediction, tabulate the paired changes in squared error and count improved starts in each season, group and alternate schedule. Inspect each supported station and day without deleting influential samples. Evaluate the effect of omitting one whole start at a time and list the most influential starts for Old River at Highway 4 and the 2026 river day 14. Score the September 2024 event separately.

## Measured

No promotion by deleting a station or an extreme event. Require the full safety checks before considering a method for research. Treat measurement failure as unproven.

## Results

Removing the August 19 start would change the average day 14 river RMSE difference on the second 2026 calendar from a 0.015°C loss to a 0.011°C gain.

The Old River loss was largest on August 5. Leaving that start out still left a 0.009°C penalty. Its 14 scored days stayed in all primary results.

## Physics

Shared weather, a local water source or a sensor issue remain possible. These residuals alone cannot identify a gauge failure.

## Prediction

Outlier influence is substantial with only ten starts per season on this calendar.

## Decision

Preserve all readings and report the influence audit separately from the model decision.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Preserve all readings and report the influence audit separately from the model decision.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-transfer-audit-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-transfer-audit-20261228.json)
