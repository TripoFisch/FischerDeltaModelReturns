# The water already in transit mattered more than the next planned release

**Using the older water that could still be arriving improved the next day's temperature at Robinson Riffle in four of five summers.** Applying the same delay to future release objectives added error in the 2024 and 2026 fortnight tests. Measured and scheduled changes need separate treatment.

We used one [earlier association between gauges](../bay_intake_wave_20261229/README.md) in summer 2024. Eleven hours at the median estimated 24.70 m³/s gives an [effective volume](choice.json) of 978,235 m³. Spread over the previously assumed 350,000 m² area, that would imply 2.79 m mean active depth. This is a timing hypothesis. It cannot establish actual depth or travel time. Median test delays were 11.8 hours in autumn 2024 and 13.6 in autumn 2026.

## How close were the estimates?

Root mean square error in °C across 96 starts per year, where measurements were available. Each cell gives day one, the entire forecast, then day 14. The first two years assume steady air. The last three include archived air forecasts. These trials used no independent issued water-temperature forecast.

| Year | Earlier response | Delay measured and scheduled changes | Delay measured change only |
| --- | ---: | ---: | ---: |
| [2021](errors-2021.json) | 0.297 / 0.811 / 1.119 | 0.318 / 0.814 / 1.125 | 0.318 / 0.814 / 1.125 |
| [2022](errors-2022.json) | 0.382 / 0.881 / 1.115 | 0.283 / 0.871 / 1.110 | 0.300 / 0.878 / 1.117 |
| [2023](errors-2023.json) | 0.830 / 1.499 / 1.327 | 0.683 / 1.455 / 1.291 | 0.689 / 1.457 / 1.294 |
| [2024](errors-2024.json) | 0.523 / 0.928 / 0.833 | 0.364 / 0.904 / 0.823 | 0.360 / 0.897 / 0.819 |
| [2026](errors-2026.json) | 0.632 / 1.207 / 1.464 | 0.615 / 1.214 / 1.478 | 0.612 / 1.196 / 1.461 |

The test of measured changes alone is useful for follow-up. It leaves the projected calendar response in place, on the assumption that the planned response already includes timing adjustments. Both scenarios are evaluated on the same observations. The [2021 record](support-2021.json) had usable support for only 64 starts. The earlier forecast remained in place at the others.

## Why hold back?

The primary trial reduced six-hour misses from 89 to 88 and increased false alarms from 37 to 46 in [2024](alerts-2024.json). In [2026](alerts-2026.json) misses fell from 124 to 113 and false alarms rose from 125 to 141. The 2026 primary forecast also lost on day 14. Preserve both failures. The forecast and warnings remain unchanged.

[Design](design.md) · [Calculations](methods.md) · [2024 support](support-2024.json) · [2026 support](support-2026.json) · [Reproduction](reproduce.md)
