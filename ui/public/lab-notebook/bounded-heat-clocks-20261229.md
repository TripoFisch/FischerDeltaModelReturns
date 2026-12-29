# How much of the warm evidence survives calibration and timing stress?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-clocks-20261229.html) · Temperature evidence with missing readings · 2026-12-29 · completed

Removing the single hottest reading each day left all 70 and 60 definite median-forecast misses in place.

## Question

Could missing data, summer clocks or an isolated high explain the verified warm weeks?

## Method

Hold all forecasts fixed. Drop the highest sample on every day, separately remove flagged readings, require 90 valid quarter hours each day before declaring warmth, shift only the target clock by an hour, and apply ±0.3°C uniform observation stress. Check prior-input masking and report support with and without complete recent history.

## Measured

These are counterfactual evidence checks, not assigned measurement errors. No assumption that adjacent sensors are independent.

## Results

Excluding flagged targets or moving the target clock by an hour left the miss count unchanged in both years. Removing future data preserved the predictor inputs at all 117 starts.

A uniform 0.3°C downward shift reduced the count to 52 and 22. Requiring 90 valid readings a day left 70 and twelve.

## Physics

A single spurious high cannot explain this entire finding. A systematic offset or outage could still change the measured scope.

## Prediction

The direction persists with the tested handling choices, but the size of the problem has substantial uncertainty.

## Decision

Keep all measurement sensitivities visible and avoid attributing individual misses to an instrument without evidence.

## Limitations

Historical research replays on late-May to July 2023, 2024 and 2026 Feather River water observations and already archived initialized meteorology. No 2025, new downloads, threshold tuning or calibration. Forecasts are tested against sampled water at individual thermometers. Missing reports remain unknown. The index does not establish fish exposure or survival. Publication times of the original water observations are unavailable.

All case counts are overlapping historical forecast comparisons. Missing values remain unknown. The lower limit relies on the recorded temperatures being credible. A gauge measures water, without establishing exposure or survival for fish.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-clocks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bounded-heat-clocks-20261229.json)
