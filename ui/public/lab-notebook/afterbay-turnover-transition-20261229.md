# Does the day of a cooling front matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-transition-20261229.html) · Temperature and turnover in two Feather seasons · 2026-12-29 · completed

Holding the largest forecast cooling reached so far improved both daily and final-day error in all three later periods.

## Question

Would a rolling three-day air signal or piecewise seasonal tendency better preserve gradual cooling and recovery?

## Method

Keep the air-only reservoir calculation. Compare a trailing three-day projected mean relative to initial air, a smooth response to that departure and a separate reservoir trajectory that accepts only cooling departures. Include a recovery variant that stops accepting added heat after a warm interval while retaining the modeled lag. These rules may use the complete air product at issue.

## Measured

Require the primary forecast to improve both daily and final-day error at FTA and across all three receiving stations in all six combinations. No overall worsening at other gauges or over 0.05°C damage at any station. No additional missed or false thermal events in either seasonal definition. Keep paired coverage, issue timing, perturbations and block uncertainty. No deployment from exploratory dates.

## Results

The later day-14 errors changed from 1.276 to 1.223°C, 0.872 to 0.851°C and 1.017 to 0.988°C. A rolling three-day response and a graded decline each passed the temperature tests in three of six periods.

In the earlier 2024 season the coldest-departure treatment raised daily error from 0.809 to 0.826°C and confirmed warm misses from 70 to 90.

## Physics

This limiting scenario makes the modeled reservoir retain an earlier cooling signal. Different rates of heating and cooling could contribute, but permanent suppression of reheating is unverified.

## Prediction

The later result does not transfer across the seasonal and thermal checks.

## Decision

Reject permanent cooling memory. Investigate finite recovery times and source changes separately.

## Limitations

Six historical transfer combinations in 2023, 2024 and 2026 across the earlier May–July and August–November forecasts. Forecast starts and all outcomes were reviewed in prior studies. Test a mechanism without claiming new verification dates. No satellite values, future discharge, date-specific switches, held-back windows or fitted station offsets enter a predictor. These experiments will not change production.

These launch periods have appeared in previous studies. Sensor delivery times, temperature at withdrawal and heat fluxes are not resolved. No operating change.

## Reproduction

Use python -B verify_final.py public to verify the evidence and follow reproduce.md to restore the seasonal archives and exact-copy replay.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-transition-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-turnover-transition-20261229.json)
