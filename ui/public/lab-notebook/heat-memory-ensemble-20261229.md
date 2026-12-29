# Do older forecasts retain useful heat information?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-ensemble-20261229.html) · Pulse and source heat · 2026-12-29 · completed

Blending identical target dates across recent launches changes sign between the two later years.

## Question

Would a lagged ensemble attenuate a short pulse more reliably than an inferred residence time?

## Method

Average predictions for the same date issued one to three days earlier only where they overlap the new forecast and compare to the current trajectory. Test an issue-by-issue median and a version extrapolating only the discrepancy between older and current forecasts over the remaining lead, fading it with a three-day time scale. Use no future observations, compare the no-overlap final day and preserve campaign starts.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

A mean of overlapping forecasts raises 2024 daily error to 0.697°C and lowers 2026 error to 0.601°C. Every station is worse in 2024 and every station is better in 2026.

The median gives 0.700 and 0.600°C. The unextended alternatives leave day 14 unchanged. Fading the last available disagreement forward helps day 14 in 2026 but harms 2024.

## Physics

Older forecasts smooth changing launch conditions but can also preserve earlier forcing errors or exclude recent operations.

## Prediction

Neither older-forecast blending nor extrapolation meets the paired-year forecast criteria.

## Decision

Reject lagged averaging across both regulated systems.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival. This study follows adverse results when earlier errors were added directly. Inverting a correction after failure is a new hypothesis on known examples. Keep both signs visible. Calibrate only on the prior 2021–22 thermometer history and select on 2023.

The calibration years are 2021 and 2022 with overlapping days. Earlier studies used all three later calendars. The operating model receives no changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-ensemble-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-memory-ensemble-20261229.json)
