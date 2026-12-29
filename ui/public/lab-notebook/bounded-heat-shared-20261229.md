# How should repeated forecasts of the same week count when readings are missing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-shared-20261229.html) · Temperature evidence with missing readings · 2026-12-29 · completed

Accounting for the same unresolved temperature across forecasts preserves some model differences and leaves others open.

## Question

Can sharing a single unknown outcome across repeated estimates narrow the possible difference between models?

## Method

Group equal target dates within a site and threshold. Compute the least and greatest paired difference in total errors, misses and false alarms when all forecasts for one uncertain week share one binary status. Compare independent row bounds and equal-date scoring. Check sign and order symmetries, complete observations and a small enumeration. Also report distinct target counts.

## Measured

Bounds must cover every admissible assignment and count unknowns explicitly. Adjacent rolling weeks still overlap and are not independent. The possible endpoint labels may be more permissive than physically realizable trajectories.

## Results

The rising-heating rule could make 20 fewer to two more errors than repeating last week in 2024. In 2026 it made 33 fewer in every assignment of uncertain dates.

Against the original hourly model it made 8–18 fewer errors and 17–35 fewer. The arithmetic matched exhaustive enumeration of 81 small cases, with signs and ordering checked.

## Physics

One measured weekly endpoint can have only one outcome at a given cutoff. Adjacent endpoints still share temperature history.

## Prediction

The paired bounds support a relative gain against the earlier forecast. They do not establish a two-year advantage over the better persistence control.

## Decision

Keep paired error ranges and explicit unresolved cases. Do not infer a win whenever the range includes zero.

## Limitations

Historical research replays on late-May to July 2023, 2024 and 2026 Feather River water observations and already archived initialized meteorology. No 2025, new downloads, threshold tuning or calibration. Forecasts are tested against sampled water at individual thermometers. Missing reports remain unknown. The index does not establish fish exposure or survival. Publication times of the original water observations are unavailable.

All case counts are overlapping historical forecast comparisons. Missing values remain unknown. The lower limit relies on the recorded temperatures being credible. A gauge measures water, without establishing exposure or survival for fish.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-shared-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bounded-heat-shared-20261229.json)
