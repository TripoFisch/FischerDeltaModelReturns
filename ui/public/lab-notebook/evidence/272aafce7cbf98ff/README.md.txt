# Predicting six warm hours at Robinson Riffle

**The typical hourly pattern over the past week reduced temperature error in both summers.** It also produced extra false warnings in 2026. Keep the current alerts. The new calculation of a moving water parcel made the timing of heat less accurate under the assumed depth and sunlight.

We kept each day's average temperature equal to the [previous scenario with an earlier change at the hatchery](../bay_riffle_target_20261229/README.md). The comparison asks how much the hours above and below the average matter. We tested 96 overlapping forecasts each summer, with historical weather forecasts available at the time. There was no comparable independent water forecast for the same station.

## How close were the hourly temperatures?

Each pair is the hourly root mean square error in °C across all 14 days, followed by the error on day 14. The thermometer needs all 24 readings for a day to enter this test.

| Projection | [2024](hourly-2024.json) | [2026](hourly-2026.json) |
| --- | ---: | ---: |
| Repeat yesterday including its mean | 1.235 / 1.100 | 1.646 / 1.920 |
| Keep yesterday's pattern with new daily means | 0.998 / 0.910 | 1.454 / 1.708 |
| Median recent pattern | 0.963 / 0.894 | 1.414 / 1.677 |
| Subtract upstream variation first | 0.971 / 0.896 | 1.426 / 1.684 |
| Heat exchange along a moving parcel | 1.331 / 1.246 | 1.648 / 1.837 |
| Parcel with a cloudiness estimate | 1.233 / 1.150 | 1.546 / 1.752 |

## Which warm days did we miss?

There were 10 distinct complete days in 2024 and 21 in 2026 with at least six hours above 17.5°C. Several forecasts can refer to the same day. Counts below cover all forecast opportunities, with misses first and false alarms second.

| Forecast | 2024 | 2026 |
| --- | ---: | ---: |
| Repeat yesterday | 84 / 114 | 120 / 175 |
| Yesterday's pattern with new daily means | 89 / 37 | 124 / 125 |
| Median recent pattern | 89 / 34 | 114 / 147 |
| Parcel heat exchange | 101 / 33 | 71 / 182 |

The older forecast did better than the parcel in [week two of 2024](weeks-2024.json) and [week two of 2026](weeks-2026.json) on total warm hours. For a daily six-hour event the sixth-highest thermometer reading is decisive. The parcel's day-14 interval for that reading aimed for 80% coverage and achieved [80.9% in 2024](intervals-2024.json) but only [67.0% in 2026](intervals-2026.json). Its probability error improved in 2026 and worsened in 2024.

The upper river can have changes at its inlet, unequal sun exposure, mixed depths and exchanges with the bed. A constant-area transit calculation has no information about those changes. A weekly pattern can retain more of the observed cycle, especially if the last daily record was incomplete. The temperature thresholds do not establish a response in fish.

[Design](design.md) · [Methods](methods.md) · [2024 stress checks](stress-2024.json) · [2026 stress checks](stress-2026.json) · [Reproduction](reproduce.md)
