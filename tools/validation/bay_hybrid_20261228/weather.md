# Weather and Delta temperature

Can we improve a two-week water forecast with the air forecast that was available before it began? We looked at twelve stations. The reference already allows for sunlight, recent water temperatures and season. The experiment adds the first five days of weather and lets its effect fade as water turns over. River and interior Delta readings are scored separately.

The weather source is the [NOAA GEFS archive](https://registry.opendata.aws/noaa-gefs/). We used the control member from 12 UTC on the preceding day, twenty hours before the water forecast. At 38.05° N, 121.60° W, three air temperatures per day were interpolated from a half-degree grid. The average is a proxy for a day, with no overnight minimum. Forecast hours 6, 12 and 18 give the starting proxy. We use those same phases on subsequent days. Our clock check requires the archived index and message to have been posted by issue. Actual receipt and later changes to the water records are unknown. The exercise reconstructs conditions by observation time.

We paired 335 of 337 days in 2021 and 337 of 337 in 2022 with complete air inputs for fitting, subject to each thermometer's coverage. At ten stations we could fit water response. Two stations, FPT and BDL, retain the earlier prediction. A flagged or sparse reading also keeps the guarded estimate. The weather test adds no competitor forecast for water temperature. The simple hold keeps the last water reading unchanged.

## Which changes held up?

Each check covers one season and one group of stations. Success requires smaller root mean squared error (RMSE) and mean absolute error over all fourteen days and again in week two, no increase in day 14 RMSE or the whole-period 90th percentile miss, and no station losing more than 5% in overall RMSE. All figures compare daily water means in °C on the same paired hours, at least eighteen per day.

First we scored eleven weather forecasts per season, every fourteen days starting July 1. The mean change gives equal weight to the six season and group combinations. Lower is better. We chose a method by the [fixed comparison](air-choice.json) before using the ten interleaved starts per season. These starts have different forecasts but many of the same verification days. September 26, 2024 was a separate diagnostic throughout.

Method | Weather days | Checks passed | Mean RMSE change
---|---:|---:|---:
Change from the first air day | 5 | 4/6 | -6.15%
Change from the first air day | 14 | 1/6 | +0.65%
Three-day reference | 5 | 4/6 | -9.68%
Three-day reference | 14 | 2/6 | -7.59%
Seven-day reference | 5 | 4/6 | -9.89%
Seven-day reference | 14 | 1/6 | -10.38%
Air forcing alone | 5 | 3/6 | -4.01%
Air forcing alone | 14 | 0/6 | +4.66%
Replace seasonal evolution | 5 | 3/6 | -10.46%
Replace seasonal evolution | 14 | 3/6 | -5.22%
Average the two forecasts | 5 | 6/6 | -9.27%
Average the two forecasts | 14 | 4/6 | -11.37%

## A second set of dates exposed two problems

Only the five-day average of the original and weather-driven prediction passed the first six checks. On the other calendar the 2026 river day 14 RMSE rose from 1.218 to 1.233°C. At Old River at Highway 4, overall RMSE on those starts rose from 0.792 to 0.872°C. August 5 was the largest contributor there. Omitting that start still leaves a 0.009°C increase. [Every start is included](queue-audit.json). We have no evidence that the Old River readings were faulty.

We tested a lagged air proxy for arriving water, a fit without the delay on identical training days, a pulse without changing the water background, and two ways of losing the initial weather effect. The lag is an assumed range of travel times. We did not measure the temperature or source of each arriving parcel.

Alternative | Original checks | Other checks | Mean RMSE change across both
---|---:|---:|---:
Original five-day blend | 6/6 | 4/6 | -8.94%
Matched training days without delay | 6/6 | 4/6 | -8.95%
Previous three days as a transport proxy | 6/6 | 4/6 | -8.96%
Half pulse only | 3/6 | 2/6 | -3.70%
Fade with water memory from the start | 6/6 | 6/6 | -5.44%
Start fading after day five | 6/6 | 5/6 | -7.41%

We [fixed the method](weather-choice.json) after these checks. The weather adjustment is half the difference between a heat balance and the seasonal answer, multiplied by the historical daily heat retention raised to the forecast lead in days. The heat balance uses recent water temperature, the seasonal trend, hourly cycles and air departures from the seasonal air curve. Only the first five days supply new heat. The stored effect decays through day fourteen.

On the September 26, 2024 warm episode the interior error was 1.993°C with the seasonal reference, 1.631°C with the original blend and 1.824°C with the modified one. This event was identified in advance from a previous miss. It was kept out of selection.

## All scheduled mornings

We scored the additional forecast vintages separately before combining them with earlier dates. All 142 possible daily starts per season begin at 08 UTC, July 1 through November 19. Starts overlap. A single warm spell can affect several forecasts. The additional origins share observations with the development dates. No independent season is claimed. [Download the numerical checks](weather-daily.json).

Calendar | Year and group | Available starts | Station-days | Hold | Solar | Seasonal | Weather | Week 2 change | Day 14 change | Largest site change | Pass
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---
New | 2023-rivers | 121/121 | 9,709 | 1.359 | 1.162 | 1.065 | 1.012 | -0.0346 | -0.0163 | FPT +0.00% | Yes
New | 2023-interior | 121/121 | 9,463 | 1.226 | 0.981 | 0.900 | 0.845 | -0.0428 | -0.0285 | BDL +0.00% | Yes
New | 2024-rivers | 120/120 | 9,577 | 1.451 | 1.226 | 1.065 | 0.991 | -0.0598 | -0.0478 | FPT +0.00% | Yes
New | 2024-interior | 120/120 | 9,365 | 1.274 | 1.101 | 0.988 | 0.920 | -0.0614 | -0.0442 | BDL +0.00% | Yes
New | 2026-rivers | 121/121 | 9,113 | 1.297 | 1.099 | 0.945 | 0.905 | -0.0275 | -0.0194 | VER +0.91% | Yes
New | 2026-interior | 121/121 | 9,367 | 1.084 | 0.907 | 0.789 | 0.743 | -0.0314 | -0.0162 | BDL +0.00% | Yes
All | 2023-rivers | 142/142 | 11,393 | 1.353 | 1.151 | 1.056 | 1.005 | -0.0326 | -0.0163 | FPT +0.00% | Yes
All | 2023-interior | 142/142 | 11,095 | 1.229 | 0.979 | 0.899 | 0.846 | -0.0413 | -0.0284 | BDL +0.00% | Yes
All | 2024-rivers | 142/142 | 11,367 | 1.455 | 1.231 | 1.074 | 0.998 | -0.0613 | -0.0488 | FPT +0.00% | Yes
All | 2024-interior | 142/142 | 11,104 | 1.282 | 1.119 | 1.007 | 0.936 | -0.0640 | -0.0465 | BDL +0.00% | Yes
All | 2026-rivers | 142/142 | 10,711 | 1.403 | 1.097 | 0.944 | 0.904 | -0.0271 | -0.0175 | VER +0.53% | Yes
All | 2026-interior | 142/142 | 11,002 | 1.087 | 0.909 | 0.793 | 0.748 | -0.0310 | -0.0157 | BDL +0.00% | Yes

### Rivers · All three seasons

Lead | Station-days | Hold RMSE | Solar RMSE | Seasonal RMSE | Weather RMSE | Weather mean absolute error | Weather bias | 90th percentile miss
---|---:|---:|---:|---:|---:|---:|---:|---:
All | 33,471 | 1.404 | 1.162 | 1.028 | 0.971 | 0.695 | +0.097 | 1.589
1 | 2,414 | 0.527 | 0.414 | 0.411 | 0.398 | 0.219 | +0.068 | 0.427
2 | 2,405 | 0.718 | 0.614 | 0.600 | 0.546 | 0.351 | +0.072 | 0.733
3 | 2,401 | 0.877 | 0.784 | 0.753 | 0.672 | 0.459 | +0.078 | 0.977
4 | 2,396 | 1.019 | 0.922 | 0.873 | 0.775 | 0.543 | +0.083 | 1.185
5 | 2,394 | 1.140 | 1.030 | 0.962 | 0.853 | 0.606 | +0.091 | 1.317
6 | 2,393 | 1.244 | 1.111 | 1.023 | 0.922 | 0.669 | +0.095 | 1.425
7 | 2,393 | 1.341 | 1.179 | 1.071 | 0.992 | 0.737 | +0.097 | 1.554
8 | 2,388 | 1.434 | 1.238 | 1.108 | 1.046 | 0.791 | +0.100 | 1.663
9 | 2,384 | 1.532 | 1.299 | 1.148 | 1.097 | 0.837 | +0.103 | 1.776
10 | 2,383 | 1.625 | 1.350 | 1.180 | 1.135 | 0.872 | +0.105 | 1.824
11 | 2,382 | 1.708 | 1.386 | 1.195 | 1.156 | 0.891 | +0.107 | 1.871
12 | 2,383 | 1.788 | 1.415 | 1.206 | 1.171 | 0.905 | +0.113 | 1.879
13 | 2,379 | 1.867 | 1.447 | 1.220 | 1.189 | 0.922 | +0.120 | 1.933
14 | 2,376 | 1.946 | 1.480 | 1.236 | 1.208 | 0.938 | +0.125 | 1.947

### Interior · All three seasons

Lead | Station-days | Hold RMSE | Solar RMSE | Seasonal RMSE | Weather RMSE | Weather mean absolute error | Weather bias | 90th percentile miss
---|---:|---:|---:|---:|---:|---:|---:|---:
All | 33,201 | 1.202 | 1.006 | 0.904 | 0.847 | 0.621 | +0.092 | 1.412
1 | 2,390 | 0.212 | 0.207 | 0.204 | 0.190 | 0.141 | +0.042 | 0.305
2 | 2,381 | 0.423 | 0.413 | 0.403 | 0.354 | 0.260 | +0.052 | 0.582
3 | 2,378 | 0.614 | 0.591 | 0.570 | 0.497 | 0.365 | +0.065 | 0.804
4 | 2,374 | 0.776 | 0.734 | 0.700 | 0.610 | 0.454 | +0.079 | 0.972
5 | 2,375 | 0.914 | 0.850 | 0.802 | 0.699 | 0.526 | +0.088 | 1.119
6 | 2,372 | 1.034 | 0.943 | 0.880 | 0.780 | 0.598 | +0.096 | 1.264
7 | 2,370 | 1.142 | 1.021 | 0.942 | 0.857 | 0.665 | +0.101 | 1.401
8 | 2,368 | 1.237 | 1.085 | 0.989 | 0.919 | 0.719 | +0.103 | 1.503
9 | 2,366 | 1.327 | 1.140 | 1.028 | 0.969 | 0.761 | +0.103 | 1.578
10 | 2,366 | 1.415 | 1.187 | 1.060 | 1.009 | 0.796 | +0.105 | 1.656
11 | 2,367 | 1.499 | 1.228 | 1.085 | 1.040 | 0.823 | +0.104 | 1.702
12 | 2,368 | 1.582 | 1.263 | 1.106 | 1.066 | 0.846 | +0.109 | 1.737
13 | 2,364 | 1.661 | 1.296 | 1.125 | 1.091 | 0.865 | +0.114 | 1.734
14 | 2,362 | 1.751 | 1.333 | 1.145 | 1.114 | 0.883 | +0.124 | 1.755

## Where the fish temperature tests changed

Each entry shows the two counts for seasonal and weather forecasts. Misses are measured days inside the temperature range that we called outside. False inclusions are the reverse. The two ranges are project indicators only. This does not predict the presence, behavior or catch of a fish. The last two columns repeat the comparison with days within half a degree of either edge excluded. We keep those readings in overall scores.

Season and group | Period | Indicator | Misses | False inclusions | Misses away from edge | False inclusions away from edge
---|---|---|---:|---:|---:|---:
2023-rivers | All | White 9.0–24.0°C | 466 → 463 | 197 → 168 | 304 → 289 | 127 → 106
2023-rivers | All | Green 11.9–21.9°C | 574 → 535 | 564 → 565 | 338 → 310 | 259 → 249
2023-rivers | Week 1 | White 9.0–24.0°C | 215 → 202 | 116 → 100 | 124 → 104 | 71 → 59
2023-rivers | Week 1 | Green 11.9–21.9°C | 223 → 197 | 204 → 201 | 91 → 76 | 90 → 82
2023-rivers | Week 2 | White 9.0–24.0°C | 251 → 261 | 81 → 68 | 180 → 185 | 56 → 47
2023-rivers | Week 2 | Green 11.9–21.9°C | 351 → 338 | 360 → 364 | 247 → 234 | 169 → 167
2023-rivers | Day 14 | White 9.0–24.0°C | 35 → 37 | 10 → 7 | 27 → 29 | 8 → 5
2023-rivers | Day 14 | Green 11.9–21.9°C | 56 → 55 | 52 → 52 | 45 → 44 | 24 → 24
2023-interior | All | White 9.0–24.0°C | 370 → 333 | 151 → 150 | 205 → 182 | 61 → 61
2023-interior | All | Green 11.9–21.9°C | 516 → 464 | 380 → 337 | 190 → 165 | 225 → 189
2023-interior | Week 1 | White 9.0–24.0°C | 156 → 140 | 58 → 57 | 86 → 78 | 19 → 19
2023-interior | Week 1 | Green 11.9–21.9°C | 203 → 172 | 141 → 127 | 58 → 49 | 62 → 53
2023-interior | Week 2 | White 9.0–24.0°C | 214 → 193 | 93 → 93 | 119 → 104 | 42 → 42
2023-interior | Week 2 | Green 11.9–21.9°C | 313 → 292 | 239 → 210 | 132 → 116 | 163 → 136
2023-interior | Day 14 | White 9.0–24.0°C | 30 → 27 | 12 → 12 | 16 → 14 | 6 → 6
2023-interior | Day 14 | Green 11.9–21.9°C | 50 → 47 | 43 → 38 | 21 → 19 | 28 → 24
2024-rivers | All | White 9.0–24.0°C | 378 → 356 | 402 → 377 | 188 → 166 | 163 → 156
2024-rivers | All | Green 11.9–21.9°C | 581 → 570 | 621 → 554 | 365 → 336 | 312 → 267
2024-rivers | Week 1 | White 9.0–24.0°C | 143 → 135 | 180 → 147 | 60 → 49 | 61 → 48
2024-rivers | Week 1 | Green 11.9–21.9°C | 205 → 208 | 274 → 210 | 115 → 98 | 116 → 76
2024-rivers | Week 2 | White 9.0–24.0°C | 235 → 221 | 222 → 230 | 128 → 117 | 102 → 108
2024-rivers | Week 2 | Green 11.9–21.9°C | 376 → 362 | 347 → 344 | 250 → 238 | 196 → 191
2024-rivers | Day 14 | White 9.0–24.0°C | 34 → 32 | 29 → 30 | 19 → 17 | 14 → 15
2024-rivers | Day 14 | Green 11.9–21.9°C | 58 → 55 | 54 → 51 | 41 → 38 | 34 → 31
2024-interior | All | White 9.0–24.0°C | 562 → 522 | 139 → 145 | 341 → 304 | 36 → 37
2024-interior | All | Green 11.9–21.9°C | 659 → 618 | 978 → 901 | 104 → 90 | 492 → 430
2024-interior | Week 1 | White 9.0–24.0°C | 195 → 180 | 75 → 82 | 95 → 78 | 26 → 28
2024-interior | Week 1 | Green 11.9–21.9°C | 261 → 238 | 337 → 280 | 63 → 54 | 135 → 91
2024-interior | Week 2 | White 9.0–24.0°C | 367 → 342 | 64 → 63 | 246 → 226 | 10 → 9
2024-interior | Week 2 | Green 11.9–21.9°C | 398 → 380 | 641 → 621 | 41 → 36 | 357 → 339
2024-interior | Day 14 | White 9.0–24.0°C | 58 → 55 | 7 → 7 | 40 → 37 | 0 → 0
2024-interior | Day 14 | Green 11.9–21.9°C | 62 → 61 | 97 → 97 | 10 → 9 | 55 → 55
2026-rivers | All | White 9.0–24.0°C | 200 → 178 | 125 → 129 | 55 → 49 | 50 → 55
2026-rivers | All | Green 11.9–21.9°C | 411 → 406 | 490 → 462 | 228 → 219 | 215 → 199
2026-rivers | Week 1 | White 9.0–24.0°C | 78 → 70 | 47 → 44 | 19 → 13 | 14 → 14
2026-rivers | Week 1 | Green 11.9–21.9°C | 183 → 181 | 166 → 146 | 79 → 79 | 64 → 52
2026-rivers | Week 2 | White 9.0–24.0°C | 122 → 108 | 78 → 85 | 36 → 36 | 36 → 41
2026-rivers | Week 2 | Green 11.9–21.9°C | 228 → 225 | 324 → 316 | 149 → 140 | 151 → 147
2026-rivers | Day 14 | White 9.0–24.0°C | 18 → 16 | 11 → 13 | 5 → 5 | 5 → 6
2026-rivers | Day 14 | Green 11.9–21.9°C | 34 → 29 | 50 → 50 | 23 → 18 | 24 → 24
2026-interior | All | White 9.0–24.0°C | 326 → 345 | 119 → 83 | 97 → 91 | 31 → 21
2026-interior | All | Green 11.9–21.9°C | 516 → 501 | 756 → 692 | 176 → 167 | 195 → 176
2026-interior | Week 1 | White 9.0–24.0°C | 149 → 152 | 79 → 49 | 42 → 29 | 10 → 3
2026-interior | Week 1 | Green 11.9–21.9°C | 242 → 212 | 276 → 241 | 63 → 48 | 61 → 45
2026-interior | Week 2 | White 9.0–24.0°C | 177 → 193 | 40 → 34 | 55 → 62 | 21 → 18
2026-interior | Week 2 | Green 11.9–21.9°C | 274 → 289 | 480 → 451 | 113 → 119 | 134 → 131
2026-interior | Day 14 | White 9.0–24.0°C | 27 → 29 | 1 → 1 | 7 → 8 | 1 → 1
2026-interior | Day 14 | Green 11.9–21.9°C | 36 → 38 | 66 → 62 | 17 → 17 | 19 → 19

[Seasonal baseline](thermal.md) · [Limits of the historical intervals](ranges.md) · [Reproduction](reproduce.md)
