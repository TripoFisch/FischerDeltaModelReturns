# Can we reconstruct the range without tomorrow's thermometer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-range-replay-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The optional local range calculation reproduced all 52,575 supported daily estimates.

## Question

The reflected group estimate passed its pooled coverage test. Its implementation should neither borrow unavailable days nor mix nearby leads.

## Method

Build an optional range helper for a caller-supplied six-site group. Use the exact lead, previous 56 fully elapsed starts and at least 20 local and 60 total errors. Choose the registered finite rank of absolute error. Require receipt timestamps for observations by default and an explicit reconstruction mode for historical archives. Verify every seasonal interval and missing case against the registered arrays. Test later arrivals, duplicate revisions and sparse cohorts.

## Measured

Require identical measured support and reproduction within 1e-9°C. Keep only for local investigation after regressions pass. Do not issue alerts, claim operational coverage or change the point forecast.

## Results

Every limit matched the reference implementation exactly across the 2023, 2024 and 2026 periods. Eligibility counts and stored means also matched.

Seven unit tests checked late and invalid timestamps, missing support, finite ranks, duplicate starts, explicit reconstruction and invalid leads. No caller enables these estimates automatically.

## Physics

The chosen history ends before the issue and uses only its own lead. Original receipt histories remain unavailable in the reconstructed cases.

## Prediction

Exact reproduction shows numerical agreement, with no independent evidence of operational coverage.

## Decision

Keep the helper for research only. Preserve the episode-level limitations.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the uncertainty checks in reproduce.md with the locked temperature estimator and exact stored weather inputs.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the helper for research only. Preserve the episode-level limitations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-range-replay-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-range-replay-20261228.json)
