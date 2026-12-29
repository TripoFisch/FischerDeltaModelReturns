# Is Sturgeon retaining passing thermal pulses too long?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-pulse-20261229.html) · Pulse and source heat · 2026-12-29 · completed

Allowing half a recent temperature pulse to pass improves 2026 error but harms 2024.

## Question

Can a bounded relaxation to earlier measured temperatures avoid a persistent error after a short pulse?

## Method

Use only available history to estimate recent pulse magnitude. Subtract an age-dependent amount learned from 2021–22. Compare fixed exponential decay, half-amplitude responses, a robust trend and a no-change baseline. Include downstream and upstream sites with a single common algorithm.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

In 2026 daily temperature error falls from 0.623 to 0.595°C and day-14 error from 0.740 to 0.700°C. Eight of nine stations improve.

In 2024 daily error rises from 0.662 to 0.700°C. All five Sacramento stations improve and every Feather station worsens by at least 9.6%. The fitted and slower response variants also lose overall in 2024.

## Physics

A starting anomaly may travel away or persist as changing incoming water. The distinction is unresolved by one recent temperature shift.

## Prediction

The rule learned on the earlier spring and summer fails the later cross-river challenge.

## Decision

Reject a shared half-pulse correction.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival. This study follows adverse results when earlier errors were added directly. Inverting a correction after failure is a new hypothesis on known examples. Keep both signs visible. Calibrate only on the prior 2021–22 thermometer history and select on 2023.

The calibration years are 2021 and 2022 with overlapping days. Earlier studies used all three later calendars. The operating model receives no changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-memory-pulse-20261229.json)
