# Can an earlier summer identify a transferable pulse model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-freeze-20261229.html) · Pulse and source heat · 2026-12-29 · completed

The 2023 choice did not carry to both later summers.

## Question

Which correction survives a frozen 2023 choice and the two later calendar tests?

## Method

Lock fitted 2021–22 coefficients, choice code, clock handling and all candidate settings before computing 2024 or 2026 outcomes. Select the lower mean of full-fortnight and lead-14 equal-station error ratios on 2023, retaining no change on ties. Evaluate every candidate separately on the later years and include the first day, day seven, week two, day fourteen and both persistence comparisons.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

The selection compares 22 corrections and no change. The preferred half pulse reduces daily error from 0.994 to 0.964°C in 2023, with a small reduction on day 14.

In 2024 its daily error of 0.700°C beats last-reading persistence at 0.861°C yet loses to the prior forecast at 0.662°C. In 2026 it beats both comparisons.

## Physics

A short-lived pulse is one interpretation of cooling after a recent departure. Regulated supply changes can produce a different outcome.

## Prediction

No correction passes both the broad temperature and the lower Feather weekly checks after settings were frozen.

## Decision

Keep the current research baseline without changing the forecast path.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival. This study follows adverse results when earlier errors were added directly. Inverting a correction after failure is a new hypothesis on known examples. Keep both signs visible. Calibrate only on the prior 2021–22 thermometer history and select on 2023.

The calibration years are 2021 and 2022 with overlapping days. Earlier studies used all three later calendars. The operating model receives no changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-memory-freeze-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-memory-freeze-20261229.json)
