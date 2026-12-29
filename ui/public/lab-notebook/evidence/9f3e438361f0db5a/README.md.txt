# What drives the warm days at Robinson Riffle?

A simple correction for the changing amount of sunlight improved the 14-day water temperature error in both years. It lost to the earlier model on the first four 2024 episodes and created extra heat warnings in 2026. **Keep all forecast and warning methods unchanged.**

The riffle lies upstream of the Thermalito Afterbay return. We used the flow at the fish barrier and hatchery to estimate how long moving water was exposed to heat. An alternative allowed the incoming water to warm or cool with the recent hatchery trend. That often made matters worse.

## How close were we?

We tested 96 starts from August 3 through November 6 in each later year. Each cell gives the root mean square error in °C over all days, followed by day 14 alone. The 1,344 forecast opportunities per year cover 109 distinct dates. There was no independent issued water-temperature forecast with these dates and leads.

| Forecast | [2024](temperature-2024.json) | [2026](temperature-2026.json) |
| --- | ---: | ---: |
| Last hourly reading | 1.207 / 1.047 | 1.442 / 1.664 |
| Last daily mean | 1.175 / 1.031 | 1.423 / 1.696 |
| Air and flow | 1.155 / 0.979 | 1.389 / 1.680 |
| Add seasonal sunlight | 1.144 / 0.938 | 1.374 / 1.644 |
| Continue hatchery trend with air | 1.639 / 1.547 | 1.829 / 2.102 |
| [Model selected on 2023](forecast.json) | 1.140 / 0.969 | 1.414 / 1.701 |

The earlier historical analogue achieved 1.035°C on the first 56 days in 2024 and 1.620°C in 2026 with four disjoint starts. Adding seasonal sunlight gave 1.215°C and 1.583°C on exactly those starts. The earlier controls reproduced within a billionth of a degree. Their tight numerical agreement checks data alignment. Gauge accuracy remains uncertain.

## Heat and uncertainty

For the six-hour screen above 17.5°C, [2024](exposure-2024.json) had ten separate warm dates and [2026](exposure-2026.json) had 21. The sunlight adjustment retained the 84 misses and 114 false warnings from holding yesterday's daily cycle in 2024. In 2026 it reduced misses from 120 to 118 but increased false warnings from 175 to 180. These counts include several forecasts for the same day. Using complete observed days left seven dates with warm daily means in the earlier four windows. Daily scoring with 18 or more measurements had allowed eight.

The [2023 choice](development.json) was unreliable across years. Its day-14 band intended to cover 80% of observations covered [85.4% in 2024](bands-2024.json) and [54.2% in 2026](bands-2026.json). Check whether the source water shifts abruptly, and test its timing independently of the atmospheric response.

[Design](design.md) · [Heat and observation methods](methods.md) · [Every transfer decision](results.json) · [Reproduction](reproduce.md)
