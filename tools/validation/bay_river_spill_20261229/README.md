# Does averaging before routing hide flood risk?

A forecast ensemble contains many possible hydrographs. When some send water over a weir and others do not, routing the average can give a different answer from averaging the routed flows. We tested both with NOAA's archived Bend Bridge guidance. The [previous pulse trial](../bay_river_pulse_20261229/README.md) supplied the two reach models. A separate experiment followed the three forecast weir exports explicitly starting at Butte City.

## How close did the forecasts get?

All figures are hourly root mean square error in m³/s for the same readings at Colusa and below Wilkins Slough. Smaller values are better. We selected the individual-trace approach among 12 alternatives using only the two previously studied 2024 windows. The earlier 2023 result followed the selection lock.

Fourteen-day period | Issues | Hold | Direct NOAA | Route the mean | Route each trace | Explicit weirs
---|---:|---:|---:|---:|---:|---:
Winter 2024 | 4 | 265.8 | 91.0 | 98.5 | 92.7 | 142.5
Fall 2024 | 8 | 499.0 | 294.7 | 250.6 | 253.0 | 281.9
Winter 2023 | 8 | 317.0 | 164.9 | 131.8 | 130.9 | 162.4

On the 2023 check, most of the reduction came from routing the Bend forecast at all. Routing each trace then improved Wilkins from 110.2 to 94.0 m³/s but worsened Colusa from 150.3 to 159.5. In the nine-day deterministic test there is only one forecast to route. The earlier winter comparison was effectively level at 100.5 versus 100.4 for direct NOAA.

## The range was too narrow

On day 14 the individual-trace approach covered only 20% of the winter 2024 observations in a nominal 80% range. Direct NOAA covered 58%. The figures improved to 50% versus 47% in fall and 65% versus 58% in the earlier winter. These ranges are unreliable for warnings.

The earlier winter's high-water false alarms fell from 625 combined hours to 168 for the two-gauge mean prediction. Missed high hours rose from zero to eleven. Three qualifying Colusa peaks arrived an average of 14.7 hours away from the observed hour, compared with 9.3 for NOAA. Wilkins had no peaks satisfying all prominence and data support criteria. Those timings remain unverified.

**Decision** — no promotion. Keep separate member routing as a research option. Test whether forecast arrival-time uncertainty and a wider range of plausible watershed inputs explain the missed high-flow windows. This comparison uses shared NOAA forecasts and overlapping storms. It cannot establish an independent weather forecasting advantage.

[Each period, lead day and issue](comparison.md) · [Methods](methods.md) · [Frozen design](design.md) · [Reproduction](reproduce.md) · [Receipts](receipts.json)

