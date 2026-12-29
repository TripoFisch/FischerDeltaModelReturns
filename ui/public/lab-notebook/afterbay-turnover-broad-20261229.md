# Are the gains resilient to forecast overlap and timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-broad-20261229.html) · Temperature and turnover in two Feather seasons · 2026-12-29 · completed

Results remain season-dependent after accounting for overlap and uncertain timestamps.

## Question

Do the temperature results depend on input timing, simulated flow or the choice of launch dates?

## Method

Compare each site's full-period, week-two and final-day score. Omit consecutive launch blocks, use equal target date weights and leave unsupported predictions at the reference. Repeat primary input checks under one-hour embargo, alternate summer time and uncertain release share. Preserve separate 2023, 2024 and 2026 outcome tables.

## Measured

Require the primary forecast to improve both daily and final-day error at FTA and across all three receiving stations in all six combinations. No overall worsening at other gauges or over 0.05°C damage at any station. No additional missed or false thermal events in either seasonal definition. Keep paired coverage, issue timing, perturbations and block uncertainty. No deployment from exploratory dates.

## Results

Equal date weights gave primary lower Feather improvements of 0.0192, 0.0011 and 0.0086°C in the later seasons, against a spring 2023 loss of 0.0061°C.

In the later 2023 record all eight block omissions favored the primary change. In early 2023 all seven omissions favored the prior method. An extra reporting hour gave similar opposite effects.

## Physics

Issue windows share observations. A small aggregate gain can be associated with a limited number of weather fronts or release schedules.

## Prediction

The change fails transfer even after accounting for repeated targets and clock alternatives.

## Decision

Retain the seasonal stress results. Do not promote the forecast.

## Limitations

Six historical transfer combinations in 2023, 2024 and 2026 across the earlier May–July and August–November forecasts. Forecast starts and all outcomes were reviewed in prior studies. Test a mechanism without claiming new verification dates. No satellite values, future discharge, date-specific switches, held-back windows or fitted station offsets enter a predictor. These experiments will not change production.

These launch periods have appeared in previous studies. Sensor delivery times, temperature at withdrawal and heat fluxes are not resolved. No operating change.

## Reproduction

Use python -B verify_final.py public to verify the evidence and follow reproduce.md to restore the seasonal archives and exact-copy replay.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-broad-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-turnover-broad-20261229.json)
