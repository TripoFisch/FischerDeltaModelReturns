# Do earlier error ranges actually cover the later forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-interval-20261229.html) · Thermal pulse season transfer · 2026-12-29 · completed

Nominal 80% adaptive ranges cover about 80% at Sacramento gauges but 90–100% on the Feather.

## Question

Can a fixed historical uncertainty interval and an earlier-error-only interval stay calibrated into autumn?

## Method

Estimate empirical absolute error limits for the final day. Compare a fixed 80% limit trained on paired 2023 errors with an adaptive limit using only day-14 errors whose targets precede the current start by at least a day. Require 20 errors for each local estimate, preserve unsupported launches and compare station, month, coverage and mean interval width on exactly matched launches. Test warmer and cooler misses separately.

## Measured

Show observed coverage in each later year and region, including all-station day-14 support. Require 75–85% in both years without a wider mean range or higher interval score than the earlier model. These are empirical uncertainty checks with overlapping records, without formal coverage guarantees.

## Results

On 353 and 340 matched day-14 estimates in 2024 and 2026, the pulse ranges cover 79.9% and 80.3% on the Sacramento. Fixed 2023 limits cover 92.6% and 90.0%.

On 210 and 221 Feather estimates adaptive coverage reaches 90.5% and 100%. Average widths are 2.887 and 3.215°C. Using 2023 limits gives 93.3% and 95.9% coverage on identical support.

## Physics

Earlier errors can reflect a more variable season than the river currently experiences. Too much width needlessly reduces useful precision.

## Prediction

Intervals fail the cross-river coverage requirement. Only launches with 20 earlier verified results at the station are scored on the common comparison.

## Decision

Study seasonal calibration and earlier verified leads without changing the mean model.

## Limitations

Earlier spring and July findings motivated this transfer. Fall and late summer were previously used to test other models in the upper watershed. The pulse forecasts for August 1 through November 19 have not been scored in this study. Fit only on 2021 and 2022 temperature records, then apply unchanged to 2023, 2024 and 2026. Strictly no 2025, later data collection, withheld USGS, forecasts or production changes. The regional weather is archived forecast forcing. Gauge publication times remain unknown.

Overlapping day and issue counts are larger than the number of distinct events. Gauge delivery times are unknown. The baseline seasonal model has already been assessed on these calendars.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-interval-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pulse-seasons-interval-20261229.json)
