# What portion of a corrected forecast actually comes from surface overturn?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-decomposition-20261229.html) · Temperature and turnover in two Feather seasons · 2026-12-29 · completed

A pathway change and a convective adjustment have distinct effects in the release model.

## Question

Can a changed mixing process be separated from imposing a constant temperature offset or transporting water through two pools?

## Method

Separate a correction from changing vertical exchange or homogenizing an inversion from the full difference with a well mixed pool. Distinguish daily and subsampled air, changes in initial support, the duration of a modeled inversion and the change in the released temperature. Retain all sign-reversing and null results.

## Measured

No attribution to actual convective mixing without observed depths. The model must show an appreciable distinct response and pass the same temperature and alarm checks before supporting a new test.

## Results

Keeping fixed flow and all weather changes passed four of six temperature gates. Adding only a stronger exchange during cooling passed two. Isolated overturn, its half-strength version and the full stratified estimate passed none.

In early 2026 the daily overturn effect was zero. Three intervals created changes on two launch-days, with a maximum of 0.032°C. The extra exchange correction reached 0.214°C on that calendar.

## Physics

A change in atmospheric conductance or release timing can alter throughflow even without a simulated inversion. The calculations cannot identify actual layer depths.

## Prediction

The more complex branch is unsupported by the joint evidence.

## Decision

Keep the simpler model and retain the isolated heat diagnostics for further work.

## Limitations

Six historical transfer combinations in 2023, 2024 and 2026 across the earlier May–July and August–November forecasts. Forecast starts and all outcomes were reviewed in prior studies. Test a mechanism without claiming new verification dates. No satellite values, future discharge, date-specific switches, held-back windows or fitted station offsets enter a predictor. These experiments will not change production.

These launch periods have appeared in previous studies. Sensor delivery times, temperature at withdrawal and heat fluxes are not resolved. No operating change.

## Reproduction

Use python -B verify_final.py public to verify the evidence and follow reproduce.md to restore the seasonal archives and exact-copy replay.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-decomposition-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-turnover-decomposition-20261229.json)
