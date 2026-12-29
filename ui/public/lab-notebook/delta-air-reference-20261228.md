# Would a slower weather reference prevent an overreaction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-reference-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Averaging the starting air anomaly over several days improved averages without preserving all safety checks.

## Question

A single-day reference can accidentally turn a brief temperature spike into a long apparent reversal.

## Method

At the same scheduled origins as delta-forecast-air-change, take three and seven complete prior GEFS daily proxies including day zero. Use the recent mean air anomaly against the fitted seasonal air normal as a reference. Apply forecast daily anomalies minus that reference to the fixed first-order response, with either five days followed by free decay or all fourteen days. Keep the September event separate. Leave unsupported stations and incomplete inputs unchanged and report their counts.

## Measured

Apply the original delta-forecast-air-change requirements. Denominators must agree. No fishing or operational change.

## Results

Three prior days gave average RMSE gains of 9.68% with five weather days and 7.59% with fourteen. Four and two groups passed, respectively.

Seven prior days gave 9.89% and 10.38% average gains. Only four groups passed the short forcing and one passed the long forcing.

## Physics

A smoother starting reference reduces the effect of a short air spike but cannot determine water response.

## Prediction

All four methods missed some part of the group review.

## Decision

Do not adopt either historical reference as a standalone response.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Do not adopt either historical reference as a standalone response.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-reference-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-reference-20261228.json)
