# When a missing hour hides a week

One absent measurement can remove seven overlapping weekly averages. It can also rule out the preceding week used to start the forecast. Near Thermalito, relaxing those restrictions revealed a serious warm-water miss.

We kept the [complete-reading comparison](../bay_thermal_weeks_20261229/README.md). Separately we asked whether the daily high was still identifiable when one hour was absent. We estimated the largest hourly change observed at each thermometer in 2021. We accepted a day in this sensitivity test only when that change limit and the remaining observations constrained the high within 0.1°C. This is a historical assumption. The rule can fail during an unusual pulse.

## Below Thermalito Afterbay

The test asks whether the average of seven daily highs exceeds 68°F. We used the [Feather River adult immigration index](../bay_thermal_weeks_20261229/design.md) only during the May–June windows. Measurements were taken after the forecast time.

| 2024 evidence | Predictions | Distinct target dates | Above the index | Missed | False alarms |
|---|---:|---:|---:|---:|---:|
| Complete history and target | 7 | 1 | 7 | 5 | 0 |
| Complete history, narrow target gaps allowed | 64 | 22 | 57 | 43 | 0 |
| Narrow gaps allowed on both sides | 176 | 29 | 137 | 68 | 15 |

The last row includes 22 starts with all eight forecast leads. The model provided too few warm endpoints by up to eight days and too many by up to six. In 2026 this same rule recovered 63 comparisons on 14 target dates. The forecast missed 17 of 27 warm cases, with no false alarms. The seven complete forecasts had missed none. These are overlapping water-temperature comparisons. We have no evidence on fish occupancy or outcomes.

## Across all nine sites

The seven-day median heating adjustment ranked first in 2023. With narrow gaps allowed, equal-gauge error improved against the original hourly blend from 0.641°C to 0.634°C in 2024 and 0.603°C to 0.577°C in 2026. Simply repeating last week's mean high still did better in 2026, at 0.504°C. At day 14 the adjusted forecast lost narrowly to the original blend in 2026. No candidate passed the full test.

[2024 comparison](weeks-2024.json) · [2026 comparison](weeks-2026.json) · [Methods and measurement limits](methods.md) · [Initial design](design.md) · [Replay](reproduce.md)

## Decision

Use the additional weeks to investigate the missed heating. Keep primary scores restricted to measured data. Test the subhourly station reports for direct evidence of missed highs and investigate the 14 hours absent simultaneously at all nine thermometers in 2026. No operational or public forecast changes.
