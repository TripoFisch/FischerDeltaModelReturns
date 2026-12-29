# Does the chosen weather method carry from summer back to late spring?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-spring-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Earlier spring targets confirmed a mean improvement and exposed a limit on river forecasts.

## Question

The geographical fit and all forecast comparisons so far used starts in July or later. Earlier weather and water events can differ.

## Method

Select the three-day smoothing rule without additional tuning, freeze inputs and method before recovering the earlier forecasts. Use 22 daily 08 UTC starts May 26 through June 16 of 2026 with 180 days of preceding water history. No target overlaps a July start. Repeat comparisons with the five-day pulse, seasonal forecast and hold using matching measurements at the 12 stations and the same complete weather vintage rules. Report missing support and leave the earlier July tests unchanged.

## Measured

Require 20 complete origins and the same day 14, tail, average gain and worst station checks versus both the short weather and seasonal methods in both groups. Failure limits applicability to earlier tested calendars. Do not touch protected dates or retrain.

## Results

All 22 forecasts from May 26 through June 16 had on-time archived weather. Full RMSE fell from 1.0625 to 1.0518°C on the rivers and 0.9591 to 0.9418°C inside the Delta against short weather. Both groups beat the earlier seasonal reference.

River day 14 RMSE rose from 1.3075 to 1.3114°C against the short method. The 90th percentile miss rose from 1.7537 to 1.7603°C. The interior met all the checks. The starts share events but their targets precede the July tests.

## Physics

A different time of year changes heat forcing and response. A short data span is insufficient to identify the specific cause.

## Prediction

The selected rule did not meet the spring transfer requirement on rivers.

## Decision

Do not recommend replacing the five-day estimate year round. Report the positive and adverse results together.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Do not recommend replacing the five-day estimate year round. Report the positive and adverse results together.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-spring-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-spring-20261228.json)
