# Are hourly and event temperatures retransmissions of the same reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-link-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

Only Robinson Riffle had simultaneous measurements separately reported as hourly and event records.

## Question

Do gauge clocks, sensor numbers and reported values align at exact observed times?

## Method

Link only exact original summer stamps and compare the common 08 UTC day-end interpretation with a one-hour clock alternative. Score offsets from minus to plus two hours in quarter-hour steps. Retain multiple matches and differing values. Check variance and overlap before deciding whether event-only samples can be used as a diagnostic at an hourly timestamp.

## Measured

Require 500 paired observed hours at each site and year with 99.9% exact reported agreement, no conflicts after unit conversion, a unique exact-time minimum, and truly measured data at the missing timestamp. Preserve every mismatch. Matching feeds do not establish independent instrument validation.

## Results

The two Robinson Riffle files agreed on 1,859 values in 2023, 1,918 in 2024 and 1,882 in 2026. Zero shift minimized error against the 16 nonzero clock offsets.

The other three sites also matched at the top of the hour by construction. We allowed no altered or interpolated observation at a missing time.

## Physics

These tests support timestamp compatibility at the sampled gauges. They do not establish a universal California summer-time convention.

## Prediction

The exact overlap allows a separate sensitivity to restored historical support.

## Decision

Use the direct coincident values in a diagnostic copy and keep the earlier archive unchanged.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-link-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-link-20261229.json)
