# How do late summer and autumn temperatures affect the existing thermal windows?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-habitat-20261229.html) · Thermal pulse season transfer · 2026-12-29 · completed

Lower daily errors can still miss additional thermal excursions or create false calls.

## Question

Do improvements in daily error preserve observed exposure and duration?

## Method

Use the established 9–24°C and 11.9–21.9°C inclusive daily temperature windows with matched predictions. Keep the two excursion directions separate, counts of misses, false calls, distinct dates, first and second weeks of complete readings, event count error and apparent event frequency. Repeat after removing a 0.5°C band around the two boundaries. Preserve empty classes.

## Measured

Neither thermal window may add misses or false alarms versus the original estimate or either persistence control. Require lower weekly exposure count error in both weeks with actual observed events. No claim about where fish were or what water conditions are safe.

## Results

For temperatures outside 11.9–21.9°C, Feather misses fall from 108 to 91 in 2026 while false alarms increase from 59 to 69. On the Sacramento misses rise from 121 to 123 and false calls decline from 150 to 138.

The wider 9–24°C range has only four measured excursion dates, all Sacramento in 2023. The primary pulse, baseline and both persistence controls miss all 40 overlapping forecasts for them.

## Physics

Thermal excursion counts depend on which side of a boundary a daily average falls. They do not identify whether fish were present.

## Prediction

Errors stay too uneven across rivers and thresholds for a warning change.

## Decision

Retain the daily improvements separately. Require measured event discrimination before adopting alerts.

## Limitations

Earlier spring and July findings motivated this transfer. Fall and late summer were previously used to test other models in the upper watershed. The pulse forecasts for August 1 through November 19 have not been scored in this study. Fit only on 2021 and 2022 temperature records, then apply unchanged to 2023, 2024 and 2026. Strictly no 2025, later data collection, withheld USGS, forecasts or production changes. The regional weather is archived forecast forcing. Gauge publication times remain unknown.

Overlapping day and issue counts are larger than the number of distinct events. Gauge delivery times are unknown. The baseline seasonal model has already been assessed on these calendars.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-habitat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pulse-seasons-habitat-20261229.json)
