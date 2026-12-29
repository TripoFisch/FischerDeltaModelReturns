# How much warming is definitely missing from the model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-deficit-20261229.html) · Temperature evidence with missing readings · 2026-12-29 · completed

Fifty missed predictions were more than 1°C below the observed lower limit, even with no missing value filled.

## Question

Does a confirmed missed warning imply a large temperature error, or simply a near-threshold classification?

## Method

For every definite warm miss, compare the observed lower limit to predicted weekly high and to the 20°C index. Report the minimum deficit, quantiles and counts exceeding 0.3°C and 1°C. Break the shortfall into mean and peak-excess terms on fully measured days only. Preserve inconclusive cases where disappearance of one missing sample could alter the diagnosis.

## Measured

An observed lower limit can prove that a temperature is underpredicted. It cannot justify replacing a missing hourly value or assigning that error to one physical mechanism.

## Results

Among the 70 confirmed 2024 misses, minimum temperature shortfalls averaged 1.115°C. Among 60 in 2026, they averaged 0.977°C. The two years contributed 28 and 22 misses larger than 1°C.

On eight completely observed missed predictions in 2024, the daily mean term accounted for 1.107°C of the 1.209°C average deficit. On twelve in 2026 it accounted for 0.621°C of 0.854°C.

## Physics

The fully observed subset suggests too little heat in the predicted daily means. A shift in the clock hour of the high cannot resolve that component.

## Prediction

The decomposition is conditional on complete measurements and the chosen forecast. It cannot identify a particular reservoir process by itself.

## Decision

Prioritize the heat content of incoming water and release timing. Keep the current forecasts unchanged.

## Limitations

Historical research replays on late-May to July 2023, 2024 and 2026 Feather River water observations and already archived initialized meteorology. No 2025, new downloads, threshold tuning or calibration. Forecasts are tested against sampled water at individual thermometers. Missing reports remain unknown. The index does not establish fish exposure or survival. Publication times of the original water observations are unavailable.

All case counts are overlapping historical forecast comparisons. Missing values remain unknown. The lower limit relies on the recorded temperatures being credible. A gauge measures water, without establishing exposure or survival for fish.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-deficit-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bounded-heat-deficit-20261229.json)
