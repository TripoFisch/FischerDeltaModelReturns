# Do the thermal changes withstand timing, data gaps and station deletion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-resilience-20261229.html) · Pulse and source heat · 2026-12-29 · completed

The selected pulse treatment shows opposite results in 2024 and 2026 after every individual station and launch-block deletion.

## Question

Can a broad gain survive removing the most helpful station or verification dates?

## Method

Compute aggregate sensitivity to deleting each thermometer, deleting contiguous blocks of seven launch days, equal target-date weighting and unflagged targets only. Retain earlier predictions where additional observations are lacking. Repeat the correction with zero and two reporting days withheld. Mask the latest withheld observations and all later inputs. Preserve distinct support.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

Equal-date error increases from 0.645 to 0.684°C in 2024. It decreases from 0.649 to 0.621°C in 2026. Unflagged targets and both calendar blocks agree on each year's direction.

In 2024 the half pulse loses after all nine station and seven block omissions. In 2026 it wins every deletion. A two-day reporting delay also changes the preferred earlier correction.

## Physics

The geographical split cannot be attributed to a single anomalous station. It remains compatible with changed forcing or persistent release water.

## Prediction

Calendar transfer remains sensitive even with earlier forecast and observed-temperature cutoffs enforced.

## Decision

Preserve the adverse year and require different seasons for the next test.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival. This study follows adverse results when earlier errors were added directly. Inverting a correction after failure is a new hypothesis on known examples. Keep both signs visible. Calibrate only on the prior 2021–22 thermometer history and select on 2023.

The calibration years are 2021 and 2022 with overlapping days. Earlier studies used all three later calendars. The operating model receives no changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-resilience-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-memory-resilience-20261229.json)
