# Which hours, places and forecast days improved?

## Does it help to keep using weather beyond day five?

Every method estimates 14 days of water temperature. The short method uses archived air through day five and lets the stored heat decay afterward. Alternatives supply later daily weather directly, smooth it over three days, or discount it using the air persistence measured in 2021 and 2022. Two others use the previous issue as a second opinion for the same future day. One keeps their common signed part. The other averages them. Those methods have no new input on day fourteen because the earlier forecast only reaches the previous day. The first start of each season keeps the short result for both.

The calendar contains the original 64 starts and 362 additional starts. All cases are historical reconstructions. Averages below give each year and water group equal weight. In the table, negative percentages mean less error than the five-day weather input. The check count includes the six full sets and the six corresponding sets with the development dates excluded. Those sets overlap.

Later input | Full window | Second week | Day fourteen | Checks passed
---|---:|---:|---:|---:
Direct | -2.331% | -2.873% | -1.710% | 12/12
Three-day mean | -2.466% | -3.032% | -1.766% | 12/12
Discounted | -1.341% | -1.591% | -0.754% | 12/12
Agreeing portion | -1.597% | -1.941% | -0.969% | 12/12
Two-issue average | -2.150% | -2.644% | -1.540% | 12/12

[Lead-by-lead checks, station outcomes and air persistence](weather-fortnight.json) · [Short weather calculations](weather.md)

## Where did the air input come from?

The original point is an interpolation of the four corners at 38° and 38.5° north by 122° and 121.5° west. Each corner includes the same forecast times. We tried fitting the relative exposure of each thermometer to those four air series, averaging north and south first, using their uniform average, and blending the four-corner fit with the original. The water memory and air gains were fitted only to earlier daily changes. These long and short weather inputs use the same weather archive.

The strongest corner agreed across 2021 and 2022 in eight of ten cases. A common grid point can describe many stations without being the origin of the water. None of these alternatives passed all six checks, so the original interpolation remains in the optional model.

[All geographic results](spatial-scores.json) · [Earlier fits](spatial-fits.json) · [Grid support](native-air.json)

## Complete days and partial days

Daily mean accuracy can conceal errors in the daily high or low. This comparison uses all 24 hourly readings on 57,246 station-days. Each pair goes from the seasonal forecast to the five-day weather method. These are RMSE in °C except for the last column, which shows median absolute timing error in hours. We use the mean time of tied highs.

Year | Group | Window | Days | Hourly | High | Low | Timing
---|---|---|---:|---:|---:|---:|---:
2023 | rivers | whole | 9,346 | 1.146 → 1.095 | 1.354 → 1.304 | 1.073 → 1.026 | 1.500 → 1.500
2023 | rivers | week2 | 4,663 | 1.270 → 1.238 | 1.452 → 1.420 | 1.223 → 1.194 | 1.000 → 1.000
2023 | rivers | last | 664 | 1.291 → 1.275 | 1.439 → 1.422 | 1.269 → 1.255 | 1.500 → 1.500
2023 | interior | whole | 8,648 | 0.921 → 0.870 | 0.918 → 0.868 | 0.944 → 0.893 | 2.000 → 2.000
2023 | interior | week2 | 4,313 | 1.088 → 1.045 | 1.079 → 1.040 | 1.110 → 1.067 | 2.000 → 2.000
2023 | interior | last | 615 | 1.134 → 1.106 | 1.129 → 1.101 | 1.154 → 1.125 | 2.000 → 2.000
2024 | rivers | whole | 9,795 | 1.194 → 1.115 | 1.352 → 1.265 | 1.165 → 1.098 | 1.500 → 1.500
2024 | rivers | week2 | 4,918 | 1.338 → 1.273 | 1.396 → 1.328 | 1.356 → 1.298 | 1.000 → 1.000
2024 | rivers | last | 700 | 1.406 → 1.354 | 1.458 → 1.401 | 1.434 → 1.386 | 1.500 → 1.500
2024 | interior | whole | 8,914 | 1.003 → 0.939 | 1.022 → 0.953 | 1.010 → 0.949 | 2.000 → 2.000
2024 | interior | week2 | 4,453 | 1.207 → 1.149 | 1.219 → 1.160 | 1.215 → 1.157 | 2.000 → 2.000
2024 | interior | last | 635 | 1.351 → 1.308 | 1.362 → 1.319 | 1.357 → 1.315 | 2.000 → 2.000
2026 | rivers | whole | 9,979 | 0.936 → 0.895 | 1.020 → 0.982 | 0.894 → 0.850 | 1.500 → 1.500
2026 | rivers | week2 | 4,936 | 1.101 → 1.073 | 1.170 → 1.146 | 1.067 → 1.037 | 1.000 → 1.000
2026 | rivers | last | 698 | 1.159 → 1.141 | 1.230 → 1.211 | 1.111 → 1.093 | 1.000 → 1.000
2026 | interior | whole | 10,564 | 0.809 → 0.765 | 0.835 → 0.785 | 0.801 → 0.757 | 2.000 → 2.000
2026 | interior | week2 | 5,260 | 0.954 → 0.923 | 0.972 → 0.938 | 0.942 → 0.911 | 2.000 → 2.000
2026 | interior | last | 749 | 0.967 → 0.951 | 0.987 → 0.968 | 0.958 → 0.945 | 2.000 → 2.000

Every panel improved hourly temperature and the magnitude of both extremes. Median timing did not change. In the separate 9,426 station-days with 18 to 23 readings, using the full issued daily mean versus matching observed hours led to the same sign of change in all 36 station-years. Neither method can tell us what the missing instruments would have reported.

For hours inside a temperature range we required no increase in false inclusions, misses or count error against seasonal, and no larger count error than applying the forecast daily mean to every hour. Only 6 of 18 white and 11 of 18 green indicator comparisons met all these checks.

[Hourly support, stations and temperature indicators](weather-hourly.json) · [Weeks in range](weeks.md)
