# Can retained heat improve forecasts of repeated warm weeks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-forecasts-20261229.html) · Temperature evidence with missing readings · 2026-12-29 · completed

Raising afternoon heating reduced definite misses. Extra false alarms could still erase its advantage over repeating last week.

## Question

Can delayed heat and increasing afternoon highs reduce misses without replacing them with false alarms?

## Method

Compare the earlier release-aware hourly model, last week's sampled highs, the historical median excess, the previous rising-heating rule, a decaying continuation of recent three-day water warming and a weather-conditioned alternative. A higher-risk storage trial lets the excess above a seasonal daily forecast persist while the forecast air remains warm. Compute from prior observations only. Do not rank a winner from a year without confirmed warm cases. Preserve matched comparisons by year, all three seasons and day 14.

## Measured

Require favorable paired error bounds against the original forecast and weekly persistence on both later summers, fewer confirmed misses and no added false alarms. Keep exploratory alternatives visible when selection support is absent.

## Results

Original model misses on confirmed warm outcomes were 78 and 77 in the two years. The median estimate missed 70 and 60. The rising-heating trial missed 65 and 51.

Damped continuation missed 65 and 54. Weather conditioning missed 68 and 59. Rising heating could add five and nine false calls against the original model. Development year 2023 had no confirmed warm cases at this cutoff.

## Physics

A hot afternoon and a release of warmer water can produce different temperature histories. The trials test how long the prior warming persists.

## Prediction

No new candidate passed both years against persistence with no false-alarm cost. The initial year could not distinguish the alternatives at this threshold.

## Decision

Do not promote. Focus on estimating incoming mean water temperature.

## Limitations

Historical research replays on late-May to July 2023, 2024 and 2026 Feather River water observations and already archived initialized meteorology. No 2025, new downloads, threshold tuning or calibration. Forecasts are tested against sampled water at individual thermometers. Missing reports remain unknown. The index does not establish fish exposure or survival. Publication times of the original water observations are unavailable.

All case counts are overlapping historical forecast comparisons. Missing values remain unknown. The lower limit relies on the recorded temperatures being credible. A gauge measures water, without establishing exposure or survival for fish.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bounded-heat-forecasts-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bounded-heat-forecasts-20261229.json)
