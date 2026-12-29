# Does a shared release pattern differ from a local temperature pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-departure-20261229.html) · Pulse and source heat · 2026-12-29 · completed

Subtracting common heat helps isolate local deviations in one season but cannot transfer across both.

## Question

Does the heat departure that is left after subtracting a common upstream signal leave sooner than that upstream signal?

## Method

Separate the reach-wide median from its local difference on each observed day. Past reported locations define the Sacramento and lower Feather sequences. Keep FRA a separate channel. Compare attenuating just local departures, propagating a delayed common upstream contribution and fitting a bounded station response on earlier summers. Omit the target from one common estimate. Reject implied flux or hydraulic claims without direct source temperatures.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

Local departures raise 2024 daily error to 0.664°C and lower 2026 error to 0.611°C. Removing the target from the common signal yields 0.665 and 0.607°C.

Changing the upstream arrival timing gives 0.669 and 0.609°C. It improves just four stations in 2024 and five in 2026.

## Physics

The chain-wide average is an imperfect indicator of shared water. A junction may combine two dissimilar sources.

## Prediction

None of the local residual or delayed transport variants meets the registered criteria.

## Decision

Keep actual branch temperatures and timing as unresolved inputs.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival. This study follows adverse results when earlier errors were added directly. Inverting a correction after failure is a new hypothesis on known examples. Keep both signs visible. Calibrate only on the prior 2021–22 thermometer history and select on 2023.

The calibration years are 2021 and 2022 with overlapping days. Earlier studies used all three later calendars. The operating model receives no changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-departure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-memory-departure-20261229.json)
