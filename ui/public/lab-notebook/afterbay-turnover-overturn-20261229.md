# Can surface cooling actually mix a warm upper layer into the release?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-overturn-20261229.html) · Temperature and turnover in two Feather seasons · 2026-12-29 · completed

Making colder surface water mix into the moving layer changed the simulated heat budget but did not improve the full comparison.

## Question

Does resolving vertical exchange and unstable layering improve the modeled thermal response?

## Method

Test coupled upper and moving lower layers in the two pools. When both layers are above 4°C, mix an upper layer colder than the lower layer while conserving heat. Compare no convection, partial mixing and complete homogenization after each step. Track inversion occurrences, fallback and maximum heat residual separately. Test a more conductive surface exchange during falling temperatures as an alternate model.

## Measured

Require the primary forecast to improve both daily and final-day error at FTA and across all three receiving stations in all six combinations. No overall worsening at other gauges or over 0.05°C damage at any station. No additional missed or false thermal events in either seasonal definition. Keep paired coverage, issue timing, perturbations and block uncertainty. No deployment from exploratory dates.

## Results

In the later 2024 period a daily forcing produced modeled inversions on 358 of 1,540 supported launch-days without active mixing. The isolated release adjustment reached 1.10°C.

The same calculation detected no such day in the spring 2026 window. Neither full nor half turnover alone met the temperature gates in any of the six comparisons.

## Physics

A cooler upper layer may sink in fresh water warmer than 4°C. Only observed profiles could establish whether this happened at the reservoir.

## Prediction

Modeled instability alone did not identify a portable improvement.

## Decision

Reject the assumed instantaneous and partial mixing corrections.

## Limitations

Six historical transfer combinations in 2023, 2024 and 2026 across the earlier May–July and August–November forecasts. Forecast starts and all outcomes were reviewed in prior studies. Test a mechanism without claiming new verification dates. No satellite values, future discharge, date-specific switches, held-back windows or fitted station offsets enter a predictor. These experiments will not change production.

These launch periods have appeared in previous studies. Sensor delivery times, temperature at withdrawal and heat fluxes are not resolved. No operating change.

## Reproduction

Use python -B verify_final.py public to verify the evidence and follow reproduce.md to restore the seasonal archives and exact-copy replay.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-overturn-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-turnover-overturn-20261229.json)
