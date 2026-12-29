# The afterbay was already releasing warm water before it entered the Feather River

USGS station 11406920 measured the outlet channel 955 feet below the dam. This differs from [the reservoir location](../bay_afterbay_station_20261229/README.md) and from the downstream river station in [the spring temperature study](../bay_bounded_heat_20261229/README.md). See the [original station references](design.md).

All 1,096 days in 1987–89 have approved daily high and low temperatures and mean discharge. No daily mean temperature was returned. The [annual comparison](reports.json) reproduces the published water-year extremes, including 25.5°C on June 14, 1988 and 24.5°C on June 23–25, 1989. Those two published peaks were visible before analysis. These dates are historical checks, unsuitable for validating modern operations.

## What the thermometer recorded

| Year | Average half of the daily temperature swing, May–July | Warm weeks ending in May–June | Longest run of warm endpoints |
| --- | ---: | ---: | ---: |
| [1987](thermal-1987.json) | 0.93°C | 46 of 55 | 31 days |
| [1988](thermal-1988.json) | 0.81°C | 34 of 55 | 24 days |
| [1989](thermal-1989.json) | 0.93°C | 29 of 55 | 29 days |

Each May–June comparison averages the preceding seven daily highs including the endpoint. All seven days must fall in those two months. The screen is strictly above 20°C. Neighboring weeks share six days. The screen describes water temperatures in an outlet and cannot determine fish exposure or survival.

## Can a release change forecast the heat?

The [1987 fit](training.json) was frozen with the methods before later comparisons. Each year has 79 overlapping 14-day estimates starting May 1 through July 18. Both checks below use only data dated before the first target day. The table reports root mean squared error in degrees Celsius for the average daily high on days 8–14 and separately for day 14. Smaller is better.

| Method | 1988 last week | 1988 day 14 | 1989 last week | 1989 day 14 |
| --- | ---: | ---: | ---: | ---: |
| Hold the latest high | 2.415 | 2.775 | 2.804 | 3.134 |
| Hold the last seven highs' average | 2.365 | 2.770 | 2.627 | 3.050 |
| Repeat the seven highs | 2.365 | 2.775 | 2.627 | 3.134 |
| Damped trend | 3.208 | 3.563 | 3.827 | 4.079 |
| Prior discharge change | 2.408 | 2.767 | 2.802 | 3.128 |
| Separate rising and falling discharge | 2.420 | 2.783 | 2.798 | 3.130 |

The prior discharge change narrowly beats holding yesterday in both years. With an extra reporting day it still does, by as little as 0.001°C for the last week. The simpler seven-day average does better on both last weeks and three of four day-14 checks. In 1989 the flow estimate reduces last-week misses above 20°C from 15 to 14 but raises false alarms from 16 to 18. The seven-day average has 14 misses and 16 false alarms. Overlapping forecasts give little independent support for a difference this small.

Keep the weekly average as a historical benchmark. The outlet history supports seeking modern boundary temperatures and offers little reason to infer them solely from discharge. See the [methods](methods.md), [1987 development](skill-1987.json), [1988 comparison](skill-1988.json), [1989 comparison](skill-1989.json) and [replay](reproduce.md).
