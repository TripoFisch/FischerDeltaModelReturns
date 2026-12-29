# Does a missed hour explain the warm weeks below Thermalito?

The denser records confirmed all five missed predictions from the earlier complete-week test in 2024. Those predictions cover one target week below Thermalito Afterbay. We still cannot verify the hundreds of additional comparisons suggested by the [gap sensitivity](../bay_thermal_gaps_20261229/README.md).

## How much warmer did the river get between hours?

At four Feather River thermometers in 2024, taking 96 samples a day instead of 24 raised the average measured daily high by 0.014°C over 307 complete days. The largest increase was 0.278°C. The same comparison in 2026 averaged 0.014°C across 283 days. One extra 2024 week below Thermalito crossed the 68°F study index when we used the denser sequence. A weekly average can change classification on a small temperature difference.

## Did anticipating a stronger afternoon peak help?

When recent daily heating increased, we tried the 75th percentile of the previous week's temperature rises above the daily average. Otherwise we retained their median. That approach was selected in 2023 before computing later quarter-hour scores. The table gives root mean square errors with equal weight per supported thermometer.

| Forecast of seven daily highs, averaged | 2024 | 2026 | Week ending on day 14 in 2024 | Week ending on day 14 in 2026 |
|---|---:|---:|---:|---:|
| Repeat last week's mean high | 1.173°C | 0.650°C | 1.430°C | 0.698°C |
| Prior hourly model | 0.636°C | 0.730°C | 0.866°C | 0.541°C |
| Prior median heating | 0.621°C | 0.702°C | 0.827°C | 0.516°C |
| Increase the heating estimate on a rising trend | 0.619°C | 0.628°C | 0.815°C | 0.537°C |

**One Gridley prediction reverses the 2026 result against last week's temperature.** Without it the selected method scored 0.699°C and repeating the previous week scored 0.689°C. At day 14 the earlier median heating estimate was better in 2026. We also lost accuracy below Thermalito in 2024, from 0.692°C to 0.719°C. Keep these trials in research.

## What could we recover?

We found 25 directly measured top-of-hour temperatures at Robinson Riffle where the hourly series was missing. No such recovery was possible below Thermalito, at the wildlife area or at Gridley. Their original hourly values already came from the same event-mode records. No denser feed supplied the 14 missing hourly timestamps common to all nine stations in June 2026. The [source audit](methods.md) describes why those findings cannot identify a failed instrument.

[2023 choice](chosen.json) · [2024 forecasts](forecast-2024.json) · [2026 forecasts](forecast-2026.json) · [Methods](methods.md) · [Offline replay](reproduce.md)

This is a research comparison against thermometers. No alternate issued water forecast, fish response or operational alert was evaluated.
