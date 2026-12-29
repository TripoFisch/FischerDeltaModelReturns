# Can issued subdaily temperature changes capture additional mixing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-cycle-20261229.html) · Temperature and turnover in two Feather seasons · 2026-12-29 · completed

Resolving three forecast air intervals increased modeled instability without improving forecast transfer.

## Question

Can explicitly applying the three dated air forecast samples within each day unlock a convective response absent from the daily calculation?

## Method

Hold the same daily average effective air temperature and replace it with three equal-duration forecast intervals in chronological order. Compare daily and subdaily simulations with equal time steps, a reversed-order control and charge-free steady driving. Count negative thermal contrasts, compare alternate exchange and halve the timestep.

## Measured

Require the primary forecast to improve both daily and final-day error at FTA and across all three receiving stations in all six combinations. No overall worsening at other gauges or over 0.05°C damage at any station. No additional missed or false thermal events in either seasonal definition. Keep paired coverage, issue timing, perturbations and block uncertainty. No deployment from exploratory dates.

## Results

The later 2024 count of inversion days under passive exchange grew from 358 to 483 of 1,540. Complete adjustment gave 427 days containing an inversion, or 484 when interval order was reversed.

The adjusted three-interval forecast increased daily lower Feather error from 0.7906 to 0.7968°C that year. Halving the step still left an increase of 0.0073°C.

## Physics

The timing of a surface heat flux can matter even at equal daily mean forcing. Three forecast samples do not measure subdaily radiation and wind.

## Prediction

The explicit subdaily overturn adjustment failed all six temperature gates.

## Decision

Reject this three-interval rule. Keep the forcing-order control.

## Limitations

Six historical transfer combinations in 2023, 2024 and 2026 across the earlier May–July and August–November forecasts. Forecast starts and all outcomes were reviewed in prior studies. Test a mechanism without claiming new verification dates. No satellite values, future discharge, date-specific switches, held-back windows or fitted station offsets enter a predictor. These experiments will not change production.

These launch periods have appeared in previous studies. Sensor delivery times, temperature at withdrawal and heat fluxes are not resolved. No operating change.

## Reproduction

Use python -B verify_final.py public to verify the evidence and follow reproduce.md to restore the seasonal archives and exact-copy replay.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-cycle-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-turnover-cycle-20261229.json)
