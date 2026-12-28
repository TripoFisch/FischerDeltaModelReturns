# Can a thermometer leak into its own withheld test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-heat-exclusion-20261227.html) · Forecast verification · 2026-12-27 · completed

Withheld RMS now matches the separate omission at 8.05 °C in the extreme test. Supplying a forbidden later reading has zero effect.

## Question

Does a station used for initial conditions influence its own leave-one-out thermal check, and is the correction robust to a caller supplying future readings?

## Method

Inject a known departure only at the first sample and exclude that thermometer from the station information supplied to a repeat of the calculation. Compare reported leave-one-out error to the independently initialized replay. Also insert a large observation after issue, retaining all known prior temperatures, upstream boundary and weather. Require pre-issue and forecast predictions to be invariant to that forbidden observation.

## Measured

Measure left-out RMS and bias against independent omission, future-value sensitivity, and cost of recalculating the historical portion only when initialization differs. Verify unchanged predictions on already truncated inputs and existing river publication tests.

## Results

Withheld RMS now matches the separate omission at 8.05 °C in the extreme test. Supplying a forbidden later reading has zero effect.

The earlier withheld RMS was 11.65. Historical replay when initial conditions change increased one small timing example from 35 to 74 ms.

## Physics

The omitted thermometer can no longer seed the initial profile. Release and tributary inputs remain prescribed.

## Prediction

This repairs a diagnostic and hardens the cutoff. The publisher already restricted correction readings.

## Decision

Retain the independent initialization check and cutoff locally.

## Limitations

The check depends on the same release boundary even when a release thermometer is among the corrections. Bench timings use three repetitions.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the independent initialization check and cutoff locally.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-heat-exclusion-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-heat-exclusion-20261227.json)
