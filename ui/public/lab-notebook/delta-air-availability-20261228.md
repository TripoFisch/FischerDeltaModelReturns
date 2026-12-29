# Which archived NOAA air forecasts could have been known in time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-availability-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The earlier control cycle was complete on all 33 scheduled mornings and the warm-event date.

## Question

Are conventional weather forecasts available early enough to improve reconstructed two-week water predictions?

## Method

Use the NOAA GEFS control initialized at 12 UTC on the preceding day, 20 hours before each forecast. Take every 14th issue starting July 1 and ending November 18 in the 2023, 2024 and 2026 periods. Also collect September 26 2024 as a separate retrospective warm-event diagnostic. Request only indexed two-metre temperature at 6,12 and 18 hours plus the matching phases through day 14. Record URLs, index and field hashes, archive modification times and exact forecast leads. Evaluate the half-degree grid bilinearly at 38.05 N 121.6 W.

## Measured

Only use an intact c00 cycle with every required index and message dated at or before issue. Check GRIB identity, clocks and units. Exclude missing or later revisions, do not shift cycles or claim actual receipt times. Require at least eight complete scheduled cycles in a season to report a pooled result for that season.

## Results

Each start had 45 indexed forecast fields with the expected units, grid, control identity and times, including the three phases on day zero.

Timestamps and digests accompany the air values. The cycle began 20 hours before each water issue.

## Physics

The regional air estimate describes a half-degree forecast grid. Water can have very different local exposure.

## Prediction

Archive timing supports a reconstruction. The real delivery and revision history is unavailable.

## Decision

Retain the dated weather inputs for the air experiments.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the dated weather inputs for the air experiments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-availability-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-availability-20261228.json)
