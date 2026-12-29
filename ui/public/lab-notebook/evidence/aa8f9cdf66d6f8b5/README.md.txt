# A heat pulse fades. Should the forecast follow it?

The weather-conditioned correction lowered daily and day-14 temperature error in all six late-summer and autumn comparisons. It helped 23 of 24 station-year combinations over the full fortnight. The thermal warnings and uncertainty ranges still fail the full test. **Keep the correction as a research candidate.**

The forecast starts with measured water. If a recent hot pulse coincides with air expected to cool, the test allows some of that pulse to pass. It does the reverse for a cold pulse and warming air. The [spring comparison](../bay_heat_memory_20261229/README.md) suggested this mechanism. We froze the rule and moved the launches to August through November, using the existing seasonal model as the benchmark. These are different dates for this hypothesis. Other studies have already used the same autumn observations.

## How close to the thermometers?

Root mean square temperature errors are in °C. Smaller is better. Each station has the same weight in its river. The two final columns isolate day 14. Last reading holds the most recent temperature unchanged for all 14 days.

| River and year | Last reading | Previous model | Pulse | Previous day 14 | Pulse day 14 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sacramento 2023 | 0.734 | 0.605 | 0.579 | 0.745 | 0.722 |
| Sacramento 2024 | 0.533 | 0.384 | 0.378 | 0.521 | 0.513 |
| Sacramento 2026 | 0.682 | 0.478 | 0.459 | 0.547 | 0.528 |
| Feather 2023 | 1.214 | 1.040 | 1.033 | 1.291 | 1.276 |
| Feather 2024 | 1.003 | 0.803 | 0.791 | 0.873 | 0.872 |
| Feather 2026 | 1.156 | 0.962 | 0.945 | 1.043 | 1.017 |

There were 35,534 matched daily predictions, including 2,518 on the final day. The exception was Keswick in 2024, where the daily error rose from 0.196 to 0.200°C. Changing reporting delays or removing one station at a time preserves the direction of each river's average gain. The uncertainty in several gains still spans zero. A matching externally issued water-temperature forecast was unavailable. No comparison to another forecasting organization follows.

[2023](scores-2023.json) · [2024](scores-2024.json) · [2026](scores-2026.json) · [How we tested the signal](methods.md) · [Replay](reproduce.md)

## The remaining ecological problem

For daily means outside the existing 11.9–21.9°C screen, Feather misses fell from 108 to 91 in 2026 but false calls rose from 59 to 69. On the Sacramento, misses rose from 121 to 123 and false calls fell from 150 to 138. Only four different measurement dates fell outside the broader 9–24°C screen across both rivers and all years. Both persistence controls, the seasonal baseline and the pulse missed those cases. The windows are temperature indicators. Fish location and survival were unobserved.

For the pulse forecast, intervals intended to cover 80% of day-14 temperatures covered 79.9% and 80.3% on the Sacramento in 2024 and 2026. They covered 90.5% and 100% on the Feather. These checks require 20 earlier verified results per station. Early forecasts lack that history. The Feather ranges are too wide on the matched later dates.

[2024 thermal checks](windows-2024.json) · [2026 thermal checks](windows-2026.json) · [2024 intervals](limits-2024.json) · [2026 intervals](limits-2026.json)

No model parameters, operational warnings or public results changed.
