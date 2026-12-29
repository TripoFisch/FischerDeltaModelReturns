# Did the empirical rate limits correctly identify recoverable highs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-envelope-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

Direct event readings checked only two missing hours in otherwise complete days. Neither was a narrow case.

## Question

Can independently archived values at the same clock slot corroborate the earlier single-gap temperature bounds?

## Method

Repeat the earlier maximum-slope screen with the locked 2021 rates. Compare the interval to newly recovered, exactly timed event samples on each single-gap day. Evaluate narrow and rejected cases, upper and lower misses, and biases of retained versus interpolated highs. Distinguish shared-sensor cross-checks from independent temperature measurements.

## Measured

Preserve every interval miss and absent verification. Require at least 20 matched days across sites and no more than 1% errors before considering more than a diagnostic.

## Results

The 2023 Robinson Riffle interval was 0.389°C wide. The 2026 interval was 0.444°C wide. Each covered the recovered high.

No other eligible daily high could be verified from a distinct reporting series. We fell far short of 20 matched cases.

## Physics

A reading taken at exactly the missing time can test an assumed rate limit. A different clock slot cannot provide that same check.

## Prediction

The two cases do not verify the 0.1°C conditional gap rule or justify replacing unsupported observations.

## Decision

Leave the earlier sensitivity provisional and preserve incomplete weeks.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-envelope-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-envelope-20261229.json)
