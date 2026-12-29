# Two-year daily forecast comparisons

Figures use daily water temperatures at matched issues in 2024 and 2026. Smaller root mean squared errors are better. The warm screen is a daily mean above 17.5°C. An alert for a run requires at least three consecutive days in a complete 14-day window. Triples count hits, misses and false alarms in that order. Zero hits with zero misses means there were no measured events of that kind.

## Pooled

| Forecast | Pairs | All °C | Week 2 °C | Day 14 °C | Daily warm | Warm run | Degree-day MAE |
|---|---:|---:|---:|---:|---|---|---:|
| hold | 9464 | 0.853 | 0.945 | 0.983 | 2346 / 536 / 227 | 153 / 57 / 7 | 2.660 |
| mean | 9464 | 0.764 | 0.860 | 0.915 | 2478 / 404 / 230 | 169 / 41 / 2 | 2.478 |
| seasonal | 9464 | 1.053 | 1.249 | 1.363 | 2650 / 232 / 241 | 192 / 18 / 0 | 2.067 |
| prior | 9464 | 0.678 | 0.754 | 0.780 | 2557 / 325 / 208 | 179 / 31 / 1 | 2.178 |
| process | 9464 | 0.634 | 0.700 | 0.733 | 2699 / 183 / 261 | 195 / 15 / 3 | 1.988 |
| season_blend | 9464 | 0.774 | 0.886 | 0.949 | 2613 / 269 / 218 | 187 / 23 / 1 | 2.105 |
| branch_blend | 9464 | 0.640 | 0.705 | 0.731 | 2668 / 214 / 242 | 190 / 20 / 1 | 2.012 |
| variable_blend | 9464 | 0.931 | 1.096 | 1.186 | 2651 / 231 / 241 | 192 / 18 / 0 | 2.065 |
| memory_1 | 9464 | 0.730 | 0.830 | 0.878 | 2627 / 255 / 283 | 187 / 23 / 8 | 2.446 |
| memory_3 | 9464 | 0.767 | 0.882 | 0.944 | 2616 / 266 / 290 | 185 / 25 / 10 | 2.414 |
| memory_7 | 9464 | 0.743 | 0.850 | 0.922 | 2636 / 246 / 320 | 187 / 23 / 12 | 2.476 |
| root_response | 9464 | 0.728 | 0.826 | 0.874 | 2625 / 257 / 286 | 187 / 23 / 9 | 2.426 |
| range_response | 9464 | 0.731 | 0.829 | 0.878 | 2615 / 267 / 288 | 185 / 25 / 9 | 2.415 |
| weather_range | 9464 | 0.716 | 0.811 | 0.856 | 2630 / 252 / 286 | 185 / 25 / 10 | 2.337 |
| carry_heat | 9464 | 0.752 | 0.859 | 0.911 | 2508 / 374 / 261 | 172 / 38 / 8 | 2.416 |
| half_heat | 9464 | 0.734 | 0.836 | 0.887 | 2579 / 303 / 285 | 181 / 29 / 8 | 2.350 |
| reinforced | 9464 | 0.733 | 0.834 | 0.885 | 2648 / 234 / 315 | 187 / 23 / 12 | 2.425 |

## Six riverside

| Forecast | Pairs | All °C | Week 2 °C | Day 14 °C | Daily warm | Warm run | Degree-day MAE |
|---|---:|---:|---:|---:|---|---|---:|
| hold | 6217 | 0.853 | 0.944 | 0.983 | 1589 / 229 / 75 | 105 / 22 / 0 | 2.516 |
| mean | 6217 | 0.742 | 0.839 | 0.893 | 1687 / 131 / 108 | 114 / 13 / 0 | 2.405 |
| seasonal | 6217 | 1.207 | 1.448 | 1.592 | 1784 / 34 / 147 | 127 / 0 / 0 | 1.961 |
| prior | 6217 | 0.672 | 0.752 | 0.784 | 1735 / 83 / 127 | 120 / 7 / 0 | 2.101 |
| process | 6217 | 0.629 | 0.704 | 0.743 | 1789 / 29 / 143 | 127 / 0 / 0 | 1.926 |
| branch_blend | 6217 | 0.635 | 0.705 | 0.737 | 1772 / 46 / 131 | 123 / 4 / 0 | 1.946 |

## Sacramento

| Forecast | Pairs | All °C | Week 2 °C | Day 14 °C | Daily warm | Warm run | Degree-day MAE |
|---|---:|---:|---:|---:|---|---|---:|
| hold | 5325 | 0.674 | 0.724 | 0.750 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |
| mean | 5325 | 0.535 | 0.587 | 0.625 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |
| seasonal | 5325 | 1.212 | 1.469 | 1.634 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |
| prior | 5325 | 0.504 | 0.559 | 0.608 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |
| weekly | 5325 | 0.513 | 0.571 | 0.622 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |
| servo | 5325 | 0.546 | 0.599 | 0.638 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |
| integral | 5325 | 0.557 | 0.606 | 0.640 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |
| process | 5325 | 0.513 | 0.571 | 0.622 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |
| branch_blend | 5325 | 0.495 | 0.545 | 0.593 | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 |

## Feather

| Forecast | Pairs | All °C | Week 2 °C | Day 14 °C | Daily warm | Warm run | Degree-day MAE |
|---|---:|---:|---:|---:|---|---|---:|
| hold | 3062 | 1.049 | 1.196 | 1.240 | 2324 / 437 / 103 | 153 / 45 / 0 | 7.987 |
| mean | 3062 | 0.997 | 1.154 | 1.221 | 2471 / 290 / 171 | 168 / 30 / 0 | 7.498 |
| seasonal | 3062 | 0.816 | 0.910 | 0.926 | 2648 / 113 / 238 | 192 / 6 / 0 | 6.254 |
| prior | 3062 | 0.877 | 0.989 | 0.993 | 2555 / 206 / 201 | 179 / 19 / 0 | 6.598 |
| contrast | 3062 | 0.924 | 1.064 | 1.137 | 2494 / 267 / 162 | 176 / 22 / 0 | 7.624 |
| climate | 3062 | 0.756 | 0.853 | 0.860 | 2692 / 69 / 242 | 195 / 3 / 0 | 6.007 |
| minimum | 3062 | 0.919 | 1.057 | 1.133 | 2495 / 266 / 161 | 177 / 21 / 0 | 7.559 |
| twice_minimum | 3062 | 0.916 | 1.051 | 1.134 | 2497 / 264 / 161 | 177 / 21 / 0 | 7.635 |
| process | 3062 | 0.756 | 0.853 | 0.860 | 2692 / 69 / 242 | 195 / 3 / 0 | 6.007 |
| branch_blend | 3062 | 0.796 | 0.892 | 0.892 | 2664 / 97 / 232 | 190 / 8 / 0 | 6.083 |

## Riffle

| Forecast | Pairs | All °C | Week 2 °C | Day 14 °C | Daily warm | Warm run | Degree-day MAE |
|---|---:|---:|---:|---:|---|---|---:|
| hold | 1077 | 1.007 | 1.096 | 1.156 | 22 / 99 / 124 | 0 / 12 / 7 | 0.662 |
| mean | 1077 | 0.945 | 1.013 | 1.086 | 7 / 114 / 59 | 1 / 11 / 2 | 0.455 |
| seasonal | 1077 | 0.762 | 0.810 | 0.831 | 2 / 119 / 3 | 0 / 12 / 0 | 0.376 |
| prior | 1077 | 0.771 | 0.818 | 0.841 | 2 / 119 / 7 | 0 / 12 / 1 | 0.382 |
| air_departure | 1077 | 0.945 | 1.034 | 1.153 | 17 / 104 / 137 | 1 / 11 / 11 | 0.675 |
| recurrent | 1077 | 0.732 | 0.764 | 0.813 | 4 / 117 / 5 | 0 / 12 / 1 | 0.380 |
| relax | 1077 | 0.777 | 0.795 | 0.838 | 7 / 114 / 19 | 0 / 12 / 3 | 0.394 |
| process | 1077 | 0.777 | 0.795 | 0.838 | 7 / 114 / 19 | 0 / 12 / 3 | 0.394 |
| branch_blend | 1077 | 0.768 | 0.799 | 0.832 | 4 / 117 / 10 | 0 / 12 / 1 | 0.389 |

## Every thermometer

Each entry gives the full-period and day fourteen RMSE in degrees Celsius. The new station, FRA, is a separate transfer.

| CDEC | Pairs | Hold | Last day | Seasonal | Prior | Processes | Blend |
|---|---:|---|---|---|---|---|---|
| KWK25 | 1085 | 0.236 / 0.299 | 0.224 / 0.296 | 0.246 / 0.326 | 0.227 / 0.305 | 0.263 / 0.328 | 0.212 / 0.268 |
| CCR25 | 1085 | 0.580 / 0.616 | 0.292 / 0.360 | 0.685 / 0.950 | 0.281 / 0.364 | 0.287 / 0.353 | 0.257 / 0.318 |
| BSF25 | 1085 | 0.574 / 0.650 | 0.457 / 0.545 | 1.450 / 1.861 | 0.434 / 0.547 | 0.438 / 0.547 | 0.420 / 0.522 |
| BND25 | 985 | 0.987 / 1.108 | 0.674 / 0.771 | 1.627 / 2.192 | 0.624 / 0.736 | 0.633 / 0.758 | 0.617 / 0.729 |
| RDB25 | 1085 | 0.790 / 0.860 | 0.804 / 0.926 | 1.477 / 2.053 | 0.759 / 0.892 | 0.766 / 0.917 | 0.754 / 0.889 |
| FTA25 | 1085 | 1.054 / 1.217 | 1.002 / 1.215 | 0.828 / 0.918 | 0.884 / 0.992 | 0.753 / 0.848 | 0.798 / 0.887 |
| FOW25 | 1085 | 1.087 / 1.278 | 0.986 / 1.200 | 0.793 / 0.899 | 0.859 / 0.968 | 0.744 / 0.839 | 0.782 / 0.869 |
| GRL25 | 892 | 0.994 / 1.221 | 1.005 / 1.250 | 0.828 / 0.967 | 0.890 / 1.021 | 0.773 / 0.897 | 0.811 / 0.923 |
| FRA25 | 1077 | 1.007 / 1.156 | 0.945 / 1.086 | 0.762 / 0.831 | 0.771 / 0.841 | 0.777 / 0.838 | 0.768 / 0.832 |

## Hourly conditions

Only complete days enter this table. Exposed hours are those above 17.5°C. A six-hour alert concerns the total for one day. Three hours refers to an uninterrupted spell. Columns list hits, misses and false alarms.

| Model | Full days | Hourly RMSE °C | Final day °C | Hours MAE | Degree-hours MAE | Six hours | Three hours |
|---|---:|---:|---:|---:|---:|---|---|
| raw | 9034 | 1.105 | 1.194 | 2.479 | 5.856 | 2333 / 1173 / 64 | 2353 / 1278 / 44 |
| daily | 9034 | 1.038 | 1.137 | 2.259 | 5.614 | 2447 / 1059 / 75 | 2487 / 1144 / 35 |
| flat | 9034 | 0.979 | 1.041 | 2.068 | 5.087 | 2506 / 1000 / 61 | 2553 / 1078 / 14 |
| yesterday | 9034 | 0.750 | 0.828 | 1.427 | 4.836 | 3242 / 264 / 257 | 3490 / 141 / 194 |
| three | 9034 | 0.727 | 0.816 | 1.383 | 4.858 | 3206 / 300 / 256 | 3478 / 153 / 191 |
| harmonic | 9034 | 0.722 | 0.811 | 1.366 | 4.864 | 3218 / 288 / 258 | 3488 / 143 / 180 |
| sky | 9034 | 0.723 | 0.814 | 1.381 | 4.828 | 3249 / 257 / 257 | 3498 / 133 / 182 |
| moving | 9034 | 0.722 | 0.811 | 1.358 | 4.873 | 3219 / 287 / 259 | 3492 / 139 / 180 |
| cycle_process | 9034 | 0.682 | 0.773 | 1.279 | 4.538 | 3318 / 188 / 275 | 3518 / 113 / 190 |
| cycle_branch_blend | 9034 | 0.687 | 0.768 | 1.271 | 4.651 | 3301 / 205 / 272 | 3510 / 121 / 181 |
| cycle_memory_1 | 9034 | 0.769 | 0.904 | 1.435 | 5.189 | 3204 / 302 / 236 | 3415 / 216 / 176 |
| cycle_weather_range | 9034 | 0.755 | 0.883 | 1.386 | 5.109 | 3216 / 290 / 238 | 3418 / 213 / 170 |
| cycle_half_heat | 9034 | 0.772 | 0.910 | 1.445 | 5.105 | 3191 / 315 / 235 | 3407 / 224 / 177 |

## Probability checks

The central target is 80%. Width is in degrees Celsius. Lower interval scores and lower squared probability errors are better. Counts and averages weight gauge observations equally. Consecutive forecasts share verification days.

| Forecast | Error series | Day 14 pairs | Coverage | Width | Interval score | Daily Brier | Run Brier | Warm runs |
|---|---|---:|---:|---:|---:|---:|---:|---|
| prior | scramble | 676 | 68.9% | 2.141 | 3.512 | 0.051 | 0.039 | 208 / 2 / 37 |
| prior | intact | 676 | 68.9% | 2.141 | 3.512 | 0.051 | 0.044 | 210 / 0 / 46 |
| prior | condition | 676 | 66.7% | 2.436 | 3.919 | 0.054 | 0.048 | 208 / 2 / 52 |
| process | scramble | 676 | 58.1% | 1.650 | 3.185 | 0.044 | 0.027 | 199 / 11 / 17 |
| process | intact | 676 | 58.1% | 1.650 | 3.185 | 0.044 | 0.030 | 207 / 3 / 31 |
| process | condition | 676 | 64.6% | 2.159 | 3.281 | 0.046 | 0.033 | 208 / 2 / 31 |
| branch_blend | scramble | 676 | 59.8% | 1.548 | 3.363 | 0.048 | 0.032 | 202 / 8 / 30 |
| branch_blend | intact | 676 | 59.8% | 1.548 | 3.363 | 0.048 | 0.036 | 209 / 1 / 39 |
| branch_blend | condition | 676 | 68.6% | 2.166 | 3.308 | 0.050 | 0.037 | 209 / 1 / 40 |

## Heat and low flow together

The temperature must exceed 17.5°C and the same site's daily flow must be below its historical lower quartile. The thresholds are local scenarios. The control names apply to both temperature and discharge. The final blend uses the prior discharge forecast.

| Site | Flow m³/s | Year | Method | Pairs | Hits / missed / false |
|---|---:|---:|---|---:|---|
| BND25 | 133.749 | 2024 | hold | 546 | 0 / 0 / 0 |
| BND25 | 133.749 | 2024 | mean | 546 | 0 / 0 / 0 |
| BND25 | 133.749 | 2024 | seasonal | 546 | 0 / 0 / 0 |
| BND25 | 133.749 | 2024 | prior | 546 | 0 / 0 / 0 |
| BND25 | 133.749 | 2024 | branch_blend | 546 | 0 / 0 / 0 |
| GRL25 | 81.175 | 2024 | hold | 546 | 10 / 5 / 60 |
| GRL25 | 81.175 | 2024 | mean | 546 | 10 / 5 / 60 |
| GRL25 | 81.175 | 2024 | seasonal | 546 | 12 / 3 / 56 |
| GRL25 | 81.175 | 2024 | prior | 546 | 10 / 5 / 49 |
| GRL25 | 81.175 | 2024 | branch_blend | 546 | 11 / 4 / 56 |
| BND25 | 133.749 | 2026 | hold | 431 | 0 / 0 / 0 |
| BND25 | 133.749 | 2026 | mean | 431 | 0 / 0 / 0 |
| BND25 | 133.749 | 2026 | seasonal | 431 | 0 / 0 / 0 |
| BND25 | 133.749 | 2026 | prior | 431 | 0 / 0 / 0 |
| BND25 | 133.749 | 2026 | branch_blend | 431 | 0 / 0 / 0 |
| GRL25 | 81.175 | 2026 | hold | 346 | 3 / 0 / 10 |
| GRL25 | 81.175 | 2026 | mean | 346 | 3 / 0 / 15 |
| GRL25 | 81.175 | 2026 | seasonal | 346 | 3 / 0 / 15 |
| GRL25 | 81.175 | 2026 | prior | 346 | 3 / 0 / 15 |
| GRL25 | 81.175 | 2026 | branch_blend | 346 | 3 / 0 / 15 |

## Local weather in six separate fortnights

The source air fields match the earlier regional proxy byte for byte. All stations use the same six start times. These numbers compare water forecasts with observations. NOAA provided the air fields only.

| Forecast | 2024 all °C | 2024 day 14 | 2026 all °C | 2026 day 14 |
|---|---:|---:|---:|---:|
| hold | 1.230 | 1.265 | 0.926 | 0.940 |
| mean | 1.210 | 1.236 | 0.793 | 0.817 |
| seasonal | 1.258 | 1.321 | 1.074 | 1.616 |
| prior | 1.099 | 1.038 | 0.712 | 0.864 |
| process | 0.854 | 0.763 | 0.698 | 0.881 |
| air_level | 1.083 | 1.015 | 0.660 | 0.834 |
| air_shift | 1.084 | 1.019 | 0.655 | 0.812 |
| air_half | 1.090 | 1.028 | 0.682 | 0.837 |
| air_reach | 1.082 | 1.018 | 0.650 | 0.807 |
| process_air_level | 0.838 | 0.762 | 0.696 | 1.007 |
| process_air_shift | 0.841 | 0.762 | 0.670 | 0.907 |
| process_air_half | 0.847 | 0.760 | 0.682 | 0.892 |
| process_air_reach | 0.839 | 0.760 | 0.666 | 0.903 |

References in this table use labels from [the forecast code](predict_spawn.py), [thermal response code](memory_spawn.py) and [methods](methods.md). The [selection record](choice.json) fixes the development choices. Read the same metrics by year, site and phase before interpreting any gain. [2024](point-2024.json) · [2026](point-2026.json) · [2024 calendar](calendar-2024.json) · [2026 calendar](calendar-2026.json)
