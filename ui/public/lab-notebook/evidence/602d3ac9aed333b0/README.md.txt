# The autumn cooling rule should not become a year-round temperature step

The [earlier transfer](../bay_riffle_downstream_20261229/README.md) suggested that a change at the inlet reaches the lower Feather River through both a direct channel and Thermalito Afterbay. We held the transport rule fixed and tested the warming objectives in the [same historical operating plan](design.md). **The rule gave worse forecasts in 2024 and 2026.** Many summer readings did not move toward the published centre on schedule.

## Temperature at three lower-river gauges

The two numbers in each cell show the root mean square error in °C for the whole forecast and for day 14 alone. Each year has 39 overlapping starts. No external issued temperature forecast covered the same tests.

| Starts | Earlier model | Scheduled change on both paths | Seven-day limited change on both paths |
| --- | ---: | ---: | ---: |
| [May–July 2023](scores-2023.json) | 1.421 / 1.489 | 1.390 / 1.380 | 1.360 / 1.367 |
| [May–July 2024](scores-2024.json) | 0.809 / 0.800 | 0.866 / 0.902 | 0.837 / 0.854 |
| [May–July 2026](scores-2026.json) | 0.782 / 0.993 | 0.918 / 1.232 | 0.819 / 1.081 |

The 1°F change at June 1 helped in the later years. The larger June 16 change hurt much more. On launches spanning June 16 the error at FTA increased from [0.676 to 1.066°C in 2024](pulse-2024.json) and from [0.783 to 1.336°C in 2026](pulse-2026.json). The upper riffle cooled by 0.38 and 0.66°C respectively between three-day averages. The assumed inlet increase was 2.22°C. The hatchery itself warmed by just [0.32°C in 2024](source-2024.json). Its six-day window in 2026 was incomplete.

## Heat warnings

Missed confirmed weeks above the 20°C screen fell from [70 to 45 in 2024](alerts-2024.json) and [60 to 50 in 2026](alerts-2026.json). The prior [2023 record](alerts-2023.json) contained no confirmed warm weeks. Three confirmed false calls appeared there. Intervals with missing observations further limited the comparison.

Hold the existing warming forecast. A seasonal objective alone cannot establish how operators obtain water at that temperature. The response to cooling still merits independent testing.

[Methods](methods.md) · [All decisions](results.json) · [Offline reproduction](reproduce.md)
