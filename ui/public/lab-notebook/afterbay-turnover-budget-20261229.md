# Do the new heat pathways survive numerical and physical tests?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-budget-20261229.html) · Temperature and turnover in two Feather seasons · 2026-12-29 · completed

The mixing step conserves heat without creating warmer or colder extremes.

## Question

Is vertical mixing exactly internal and do the stationary controls recover the expected release?

## Method

Use synthetic stable and unstable layers, cold and warm air perturbations, an invariant constant state and the resolved air controls. Keep explicit heat and sign assertions, verify all projected paths retain starting support and identical daily forcing integrals. Check the step-size effect on all primary score comparisons.

## Measured

Require heat conservation in the mixing update to 1e-9°C per unit volume, no step outside forcing extrema, no alteration of the original model on unsupported inputs and matching reference results.

## Results

A synthetic unstable column reduced the layer difference by the specified fraction while stable or sub-4°C pairs retained their original values. Zero release and constant air retained the starting predictions.

The largest reported heat residual was below 10⁻¹⁴°C per nominal storage volume across all six periods. Computing the main effect with 12 instead of eight daily steps moved lower Feather day-14 error by less than 0.00012°C.

## Physics

Equal-and-opposite heat changes must be weighted by the respective volumes. The numerical check distinguishes physical closure from unknown exchange rates.

## Prediction

Good arithmetic alone cannot establish that a reservoir follows these pathways.

## Decision

Preserve the synthetic invariants, forcing controls and resolution check.

## Limitations

Six historical transfer combinations in 2023, 2024 and 2026 across the earlier May–July and August–November forecasts. Forecast starts and all outcomes were reviewed in prior studies. Test a mechanism without claiming new verification dates. No satellite values, future discharge, date-specific switches, held-back windows or fitted station offsets enter a predictor. These experiments will not change production.

These launch periods have appeared in previous studies. Sensor delivery times, temperature at withdrawal and heat fluxes are not resolved. No operating change.

## Reproduction

Use python -B verify_final.py public to verify the evidence and follow reproduce.md to restore the seasonal archives and exact-copy replay.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-budget-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-turnover-budget-20261229.json)
