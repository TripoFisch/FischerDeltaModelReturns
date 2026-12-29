# How long does an unusual river temperature persist?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-decay-20261229.html) · Pulse and source heat · 2026-12-29 · completed

Thermometer departures usually shrink by day 14 in both earlier summers. The amount differs by reach.

## Question

Can earlier summers show whether a recent surge in daily temperature usually fades, remains or grows?

## Method

On 2021–22 only, remove each thermometer's fitted seasonal cycle and compare a recent departure with subsequent measured changes through lead 14. Fit two contrasts, today's anomaly relative to the previous week, and a robust recent-minus-earlier three-day shift. Keep both unconstrained and bounded responses. Count distinct days, years and missingness. Exclude the other launch years from fitting.

## Measured

Report calibration stability at every site, opposite signs and sample sizes. A response to earlier temperature is observational and cannot by itself identify turnover, causality or a valid forecast adjustment.

## Results

Each station has 111–118 paired days per lead in 2021–22. After seasonal adjustment, the average bounded day-14 cooling slope relative to recent departures is 0.604.

Individual day-14 slopes range from 0.40 below Thermalito to 0.77 at the upstream riffle. The separate summer means are 0.588 and 0.636. Individual unconstrained slopes can be negative or exceed one.

## Physics

Both the predictor and measured change use the starting reading. Observation noise can inflate the apparent relaxation.

## Prediction

A regression toward typical conditions does not establish incremental skill over an existing forecast.

## Decision

Carry fixed and earlier-fitted cooling responses to separate forecasting tests.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival. This study follows adverse results when earlier errors were added directly. Inverting a correction after failure is a new hypothesis on known examples. Keep both signs visible. Calibrate only on the prior 2021–22 thermometer history and select on 2023.

The calibration years are 2021 and 2022 with overlapping days. Earlier studies used all three later calendars. The operating model receives no changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-decay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-memory-decay-20261229.json)
