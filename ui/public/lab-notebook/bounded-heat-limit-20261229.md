# Can existing thermometer readings prove that a missed week was warm?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-limit-20261229.html) · Temperature evidence with missing readings · 2026-12-29 · completed

At least 70 warm forecasts were missed below Thermalito in 2024 and 60 in 2026 using measured temperatures alone.

## Question

What fraction of the apparent 68°F misses below Thermalito can be established without filling a single missing temperature?

## Method

For each forecast weekly endpoint, use daily maxima of available quarter-hour observations. A daily high cannot fall when omitted readings are restored. With at least one reading on each of seven days the average sampled maximum is a lower limit. Mark strictly warmer weeks as confirmed. Mark a cool week only with all 672 quarter-hour readings. All remaining outcomes are unknown. Preserve the original forecast start and same-week model definitions. Compare hourly-only lower limits and the earlier slope-based count.

## Measured

Use the same site, issue and weekly targets as the directly linked measurements. Report all unsupported cases, repeat dates and each outcome interval without assigning unknown outcomes. Require fewer verified misses than the previous release-aware model, no additional false alarms even under the paired unknown-date stress and agreement against persistence in both later summers before retaining a forecast hypothesis. No operational change on these previously studied dates.

## Results

For every weekly target ending seven to fourteen days ahead, missing readings can only raise the average of the sampled daily highs. Of 176 spring predictions, 140 had measured lower limits above 68°F in 2024 and 112 in 2026.

For the median heating forecast the definite misses become ranges of 70–92 and 60–91 after including uncertain outcomes. The warm predictions refer to 21 and 14 distinct target dates.

## Physics

A maximum cannot fall when more observations are included. This observation needs no interpolation or assumption about how rapidly a river heats.

## Prediction

The excessive number of misses survives removing the upper temperature assumption from the earlier gap study.

## Decision

Use direct observed lower limits alongside the complete benchmark, preserving every unknown.

## Limitations

Historical research replays on late-May to July 2023, 2024 and 2026 Feather River water observations and already archived initialized meteorology. No 2025, new downloads, threshold tuning or calibration. Forecasts are tested against sampled water at individual thermometers. Missing reports remain unknown. The index does not establish fish exposure or survival. Publication times of the original water observations are unavailable.

All case counts are overlapping historical forecast comparisons. Missing values remain unknown. The lower limit relies on the recorded temperatures being credible. A gauge measures water, without establishing exposure or survival for fish.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-limit-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bounded-heat-limit-20261229.json)
