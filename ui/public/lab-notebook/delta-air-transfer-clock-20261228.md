# Do we have an equally supported second set of weather starts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-transfer-clock-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

All thirty interleaved weather forecasts were available by archive time.

## Question

The first 33 scheduled weather snapshots do not describe every possible pattern.

## Method

Stage the interleaving dates only, July 8 then every 14 days through November 11, ten per period in 2023, 2024 and 2026. Use the identical 20-hour offset and three UTC phases, exact 45 control messages and six earlier proxy days. Keep these raw records separate. Check all timestamps, digests, GRIB metadata and availability. Do not evaluate water results until the primary comparison is fixed.

## Measured

Keep only complete, on-time 45-field forecasts. Require eight complete dates per year to interpret that year's score. No substitution or change to the seasonal lock. Describe the overlap in target water observations and lack of actual delivery times.

## Results

The ten starts per season supplied all 1,350 requested forecast fields.

The 180 earlier daily proxy records were also complete. Each new control cycle differed from the original selection calendar.

## Physics

Neighboring forecasts see much of the same weather. A different model initialization does not guarantee an independent event.

## Prediction

These files establish support for a paired evaluation only.

## Decision

Retain the second calendar with its own source records.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the second calendar with its own source records.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-transfer-clock-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-transfer-clock-20261228.json)
