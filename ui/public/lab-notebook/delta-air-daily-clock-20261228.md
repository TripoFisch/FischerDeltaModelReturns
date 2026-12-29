# Can we recover the first five weather days every morning?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-daily-clock-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

All 362 additional issue dates had the required five days of weather.

## Question

Scheduled dates could miss the transitions where weather forecasts change most.

## Method

Freeze the decay response chosen from the two existing calendars and its file digests. Stage only the same GEFS control fields at hours 6, 12 and 18 plus 24 times days zero to five inclusive for the remaining July 1 to November 19 starts each season. Apply delta-air-availability times, identity and hash rules. Retain incomplete and late counts. Exclude all 63 dates already scored plus the September event from the new-start test.

## Measured

Show availability, require 90 percent of the new starts per season for interpretation and keep gaps visible. Do not fetch or score any 2025 dates.

## Results

There were 121 extra mornings in 2023, 120 in 2024 and 121 in 2026. A fixed choice and file digests preceded retrieval.

The eighteen archive fields required per date include the three starting phases. All were complete and dated by the cutoff.

## Physics

The inputs are archived weather forecasts with a common origin. Delivery times at a water forecast office are unavailable.

## Prediction

The extra calendar supports a retrospective comparison only.

## Decision

Use all 362 additional starts and retain the original 64 in a separate check.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Use all 362 additional starts and retain the original 64 in a separate check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-daily-clock-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-daily-clock-20261228.json)
