# How many distinct weather events support an error bar?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-effective-days-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Counting days instead of readings enlarged the range enough to overshoot elsewhere.

## Question

Nearby instruments share weather, so a day of observations at six stations may contain less independent evidence than six unrelated measurements.

## Method

Repeat the reflected residual interval on all 426 scheduled forecasts using the same 56 elapsed days, six-site pool, matching leads and support. Apply the finite rank correction to distinct available dates rather than the pooled number of station readings. Use equal mass per valid date and equal weights within each date. Compare this with keeping equal weights per reading but the same available-date rank correction. Reflect the residual distribution for the two temperature probabilities. Do not assume independent days.

## Measured

For each method compare with the previous seasonal interval. Require 75 to 85 percent coverage, narrower mean width and lower interval score in each of 12 groups. Also require at least as many temperature probability wins as for the weather-only method. Show the worst fortnight.

## Results

Weighting every valid date equally gave coverage of 76.43% to 85.27%. Correcting the rank alone gave 76.22% to 85.22%.

Each met nine of twelve joint range checks and improved 22 of 24 temperature probability comparisons relative to the seasonal model.

## Physics

One weather event can affect many sensors. Equal weights per date reduce the effect of exceptionally well observed mornings, but cannot restore independent samples.

## Prediction

The wider range improved lower coverage and exceeded the upper bound. Several widths also failed to shrink.

## Decision

Reject these replacements. Preserve the original interval benchmark.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject these replacements. Preserve the original interval benchmark.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-effective-days-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-effective-days-20261228.json)
