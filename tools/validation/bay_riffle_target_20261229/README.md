# A scheduled temperature change explains part of the riffle error

California's older [Oroville plans](design.md) describe a 6°F drop in the fish hatchery's temperature objective from August 31 to September 1. Temperature observations can change earlier. If the water had already cooled, imposing the full drop again made the forecast too cold.

**The most promising alternative applied the change over three days and stopped once the measured hatchery temperature reached the objective.** This reduced the overall error and the day-14 error in both years. It missed additional warm events and lost to the earlier method on part of the 2024 summer. Keep it in research.

## Measured river temperatures

Values at Robinson Riffle are root mean square errors in °C for all 14 leads and day 14 alone. Each summer had 96 overlapping starts. The older documents were available before the forecasts. They describe objectives. We did not have a dated forecast of gate changes or a competing water temperature forecast with the same dates.

| Assumption | [2024](river-2024.json) | [2026](river-2026.json) |
| --- | ---: | ---: |
| Hold latest daily mean | 1.175 / 1.031 | 1.423 / 1.696 |
| Previous sunlight calculation | 1.144 / 0.938 | 1.374 / 1.644 |
| Apply entire scheduled step to measured inlet | 1.079 / 1.128 | 1.546 / 1.758 |
| Move directly to the objective, [2023 choice](choice.json) | 1.018 / 0.967 | 1.403 / 1.564 |
| Three-day change ending at deadline, limited by current inlet | 0.928 / 0.833 | 1.207 / 1.464 |
| Seven-day change with the same limit | 1.000 / 0.888 | 1.168 / 1.437 |

The three-day version also reduced the error at the [2024 hatchery gauge](source-2024.json) from 1.261 to 0.966°C over all leads. Its first four disjoint riffle forecasts averaged 1.215°C error against 1.035°C in the earlier analogue test. The six-hour miss counts were [89 versus 84](alerts-2024.json) and [124 versus 120](alerts-2026.json) compared to repeating the last water-temperature cycle. An alternative targeting the objective directly caught more warm events but greatly increased false daily calls in 2026.

## What do the readings show?

The strongest complete three-day change at the hatchery occurred [at the September change in 2023](timing-2023.json) and [two days earlier in 2024](timing-2024.json). The [2026 comparison](timing-2026.json) found a 4.10°C decline at the riffle three days early. Missing hours can eliminate whole six-day comparisons. These measurements alone do not show which gates moved or when.

[Methods](methods.md) · [All decisions](results.json) · [Reproduction](reproduce.md)
