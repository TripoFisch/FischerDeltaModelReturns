# Which errors from earlier starts are genuinely available today?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-clock-20261229.html) · Forecast heat pathways · 2026-12-29 · completed

A full reporting day still leaves seven earlier measured days for 23 of 39 launches each year.

## Question

Can an earlier forecast error inform a later start without seeing the later outcome?

## Method

For each launch build a ledger of earlier errors using at most seven preceding verifying days. Admit only forecasts that predate their measured day. Use a full reporting day of delay in the primary correction. Keep the first days of each campaign and launches without prior evidence as unchanged baselines. Mask later temperatures and later forecasts independently to test causality. Repeat retaining the last elapsed day and with two days withheld.

## Measured

Require exact agreement between truncation and untruncated calculations, preserve issue and target dates, count each measured day once and label the remaining historical limitations.

## Results

The first two starts in each campaign have no eligible earlier verification. Each annual ledger contains 1,127 eligible pairs of prior launch and target date before accounting for individual gauges.

Truncating later launches and withholding recent measurements gave exactly the same corrections under zero, one and two days of reporting delay for all 117 starts.

## Physics

The stationary temperature reading and previous prediction error describe different information. A single measured day can verify several earlier forecasts.

## Prediction

The numerical guard excludes future observations from the correction. The underlying archival forecast is held fixed.

## Decision

Keep the clock ledger and unchanged forecasts on launches with insufficient history.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival.

The correction sees earlier prediction errors under a stated reporting delay. It uses archived predictions whose publication-time limitations still apply. Adjacent launches and weekly thermal outcomes overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-traces-clock-20261229.json)
