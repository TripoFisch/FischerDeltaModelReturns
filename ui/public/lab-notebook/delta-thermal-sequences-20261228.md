# Does preserving a week of related errors matter for thermal exposure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-sequences-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Preserving strings of warm or cold days helped excursion probabilities and hurt the average count.

## Question

Draws that treat every day independently can break up a single warm episode and change the predicted chance of a week entirely within range.

## Method

At each issue use complete seven-day trajectories of the retained weather model errors from the same water group and same lead week, over the preceding 56 possible start dates whose entire target week ended strictly before issue. Require 20 at-site and 60 pooled verified trajectories. Reflect signs at the whole-trajectory level and add to the new seven-day forecast. Compare with independent daily draws using the exact product of the same marginal probabilities and with the deterministic forecast. Use Brier score for at least one day outside the temperature range and absolute error of expected days in range.

## Measured

Require lower probability score against both comparators in every supported group and year by week and indicator. Require count error no worse than deterministic. No classification or policy change. Only past measurements by time, no delivery claim.

## Results

Prior support was sufficient for 6,873 station-weeks. The Brier score averaged 0.0548 with intact weekly errors and 0.0849 with independent draws of the same daily values. Lower is better. The intact week improved 22 of 24 comparisons against independence.

It also beat deterministic weather in 20 of 24 comparisons. The expected count missed by 0.539 days versus 0.436 for the deterministic estimate. The two probabilistic methods have identical daily means.

## Physics

Related errors can persist for a week. Drawing each day independently changes how often one or more excursions occur.

## Prediction

The sign of the result depends on the quantity being forecast.

## Decision

Retain the dependence diagnostic and reject replacing both estimates with a single rule.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the dependence diagnostic and reject replacing both estimates with a single rule.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-sequences-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-sequences-20261228.json)
