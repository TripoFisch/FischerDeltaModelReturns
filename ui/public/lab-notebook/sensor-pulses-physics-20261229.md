# Can a model recover warm pulses that occur between hourly samples?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-physics-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

A rising-heating rule beat weekly persistence on the full comparison, but one Gridley prediction reversed the 2026 result.

## Question

Does quarter-hour heating history or the route from upstream water better predict daily high temperatures?

## Method

Using the same daily mean forecasts, compare the hourly blend, matched weekly persistence and earlier median adjustment against three new approaches. Use the prior week median of quarter-hour maxima above the daily mean, extrapolate subhourly peak curvature from hourly history, and add a bounded decaying term for irregular short pulses based on the recent high-frequency departure from the smooth daily cycle. Include an alternative that keeps the upper tail of the previous seven heating amplitudes when local heating increased. Select by equal-station error in 2023 against complete quarter-hour weekly targets. Retain only available gauges and report changing support in 2024 and 2026.

## Measured

Require stronger results than persistence and earlier release-aware methods overall and on day 14 in both years, adequate gauge support and no broad losses or worse false alarms. Keep candidates unpromoted on overlapping prior dates.

## Results

Equal-site error improved against the original model from 0.636°C to 0.619°C in 2024 and 0.730°C to 0.628°C in 2026. Repeating last week gave 1.173°C and 0.650°C.

Without Gridley, the 2026 error was 0.699°C versus 0.689°C for persistence. At day 14 the earlier median adjustment beat the new rule in 2026, 0.516°C versus 0.537°C.

## Physics

An increase in within-day warming could precede warmer afternoons. It can also coincide with a new release pattern that reverses the trend.

## Prediction

The selected estimate does not transfer reliably enough across sites or the final-week benchmark.

## Decision

Keep the approach experimental. Reject promotion on these data.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-physics-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-physics-20261229.json)
