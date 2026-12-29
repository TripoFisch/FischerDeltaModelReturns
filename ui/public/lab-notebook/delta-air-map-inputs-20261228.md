# How much weather variation exists within the regional forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-map-inputs-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The four surrounding grid values reproduced the original regional air input.

## Question

A single interpolation point cannot distinguish inland heating from marine cooling. Can we reconstruct a coarse regional footprint without moving a thermometer?

## Method

Using the identical checksum-verified GEFS fields recover the native two-metre air values at the four corners of the original interpolation, latitudes 38 and 38.5 north and longitudes 122 and 121.5 west. Use the earlier training and all 426 five-day weather records. Match GRIB lead, control identifier, checksum and timestamps against each earlier receipt. Reproduce the original weighted mean to numerical tolerance before use. No new source or higher resolution claim.

## Measured

Require agreement within 1e-9°C on every accepted record, retaining unavailable dates. Preserve the earlier history and development windows.

## Results

The extraction checked 1,007 accepted fields for 2021 and 1,011 for 2022. It also checked 2,556 per evaluation season.

The weighted combination matched the earlier input within 1e-9°C for all 9,686 accepted messages. Day-level completeness stayed unchanged.

## Physics

All four values belong to the same forecast vintage and half-degree grid. This does not increase its resolution.

## Prediction

The comparison establishes reproducible sampling only.

## Decision

Use the four native air series to test local response differences.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Use the four native air series to test local response differences.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-map-inputs-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-map-inputs-20261228.json)
