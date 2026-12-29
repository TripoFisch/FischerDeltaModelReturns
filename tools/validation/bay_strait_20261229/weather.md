# Does weather explain the residual tide error?

A **single dated atmospheric forecast** can improve the 14-day level estimate. The most reliable version in these tests lets its influence decay gradually. Its biggest effect is in the first two days. This result needs a new period. We examined these years when designing the pressure tests.

## What entered each forecast?

The [initial plan](strait-weather-plan.md) selected six 09 UTC launches in each year. The atmospheric forecast is the 00 UTC control member of [NOAA GEFS](https://registry.opendata.aws/noaa-gefs/) on the same date. We checked the original weather cycle and valid time in each GRIB message and the archive’s last-modified times for both the field and its index against the 09 UTC cutoff. Pressure in pascals and east and north 10 m winds in m/s were sampled at hours 0, 12, …, 348. Hourly model values are interpolated forecasts. Earlier observed pressure at San Francisco comes from a separate CO-OPS barometer, ending at 08 UTC.

The [additional calendar](strait-pressure-repeat-plan.md) shifted the launches 18 days forward, adding November 22, 2024. It uses the same pressure data rules, without wind. No target hour overlaps the first set. All 25 launches had their weather inputs. Actual first retrieval times for historical observed values are unknown. These are replays using dated weather, without proof of timely availability of the earlier observations.

A lower atmospheric pressure can raise coastal water level by about a centimetre per hectopascal under equilibrium. The [California storminess study](https://journals.ametsoc.org/view/journals/clim/16/6/1520-0442_2003_016_0982_svatcc_2.0.co_2.xml) discusses this response and its limits. We use the pressure difference from the preceding 72-hour mean measured at San Francisco. A 24-hour exponential response with the last measured pressure as its initial value avoids demanding an instantaneous rise or fall. The first forecast hour is the first update. Divide minus the pressure change by 1,025 kg/m³ times 9.80665 m/s². The resulting height adds to the [56-line tide plus its three-day measured residual](levels.md).

## How many dates were usable?

Eligibility depends on earlier water-level history, the [San Francisco outage mask](boundary.md) and weather availability. A station contributes to a particular score only if at least 90% of its target hours are present. The table counts starts with eligible input histories at all seven stations, at the other six together, and the number of complete 14-day tests separately by station.

| Set | Seven together | Six together | Point Reyes | SF | Alameda | Richmond | Redwood City | Martinez | Port Chicago |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 2023 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 |
| Original 2024 | 1 | 4 | 6 | 1 | 6 | 4 | 6 | 6 | 5 |
| Shifted 2023 | 6 | 6 | 6 | 6 | 6 | 5 | 6 | 6 | 6 |
| Shifted 2024 | 2 | 6 | 7 | 2 | 7 | 5 | 7 | 7 | 6 |
| Combined 2023 | 12 | 12 | 12 | 12 | 12 | 11 | 12 | 12 | 12 |
| Combined 2024 | 3 | 10 | 13 | 3 | 13 | 9 | 13 | 13 | 11 |

The first seven-station 2024 pressure test has **one** qualifying input calendar date, September 29. It cannot support a forecast comparison. The separate [site-calendar plan](strait-weather-support-plan.md) prevents failures at Richmond or Port Chicago from suppressing other available tests. The latest follow-up requires at least four valid launches per band. The seven-gauge test in 2024 still lacks sufficient evidence, even after both calendars are combined.

## First pressure and wind checks

Here and below the unit is **centimetres of station-mean RMSE** over each station’s own matched observations. The same data mask is used across each row. Smaller means closer agreement. The original six-gauge overlap excludes San Francisco in both years. The independent calendar includes all eligible stations, including San Francisco in 2023. Each pressure or wind method uses the same measured targets.

| Calendar | Tide alone | Instant pressure | 24-hour pressure | Pressure and Bay wind | NOAA tide |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original 2023 · six | 8.41 | 7.28 | 7.16 | 7.50 | 13.22 |
| Original 2023 · site | 8.33 | 7.24 | 7.11 | 7.46 | 13.03 |
| Original 2024 · six | 7.86 | 6.60 | 6.52 | 6.62 | 8.44 |
| Original 2024 · site | 7.79 | 6.55 | 6.37 | 6.55 | 9.19 |

For 2024 on six simultaneous sites, excluding the April 2 start changes the advantage from a 1.34 cm reduction to a 0.18 cm increase. The first weather panel is also short of four complete windows at every site and lead. Even on the separate station calendar the full 24-hour response makes Richmond’s final day worse, from 3.75 to 4.68 cm. The 12-hour local wind response uses the change in stress along each gauge’s displacement from Point Reyes, with a nominal 10 m depth. Although it improved on the no-weather tide, it scored worse than the pressure response alone.

On the shifted site calendars, using the same full 24-hour response reduces 7.60 to 6.32 cm in 2023 and 6.67 to 6.33 cm in 2024. In the latter period it still raises Richmond’s day-14 error from 7.11 to 7.62 cm. Removing any one shifted launch preserves the aggregate benefit. Two further checks replace the pressure anchor by the weather model’s own initial pressure or include a pressure gradient from the shelf to the interior. In 2024 they give 6.36 and 6.38 cm. Neither removes the station-level concern.

[Original 2023](develop-weather.json) · [Original 2024](transfer-weather.json) · [Shifted 2023](repeat-2023.json) · [Shifted 2024](repeat-2024.json) · [Both calendars 2023](combined-2023.json) · [Both calendars 2024](combined-2024.json). The shifted reports also retain coincident pressure offsets and 00–08 UTC tendency errors at the two weather grid points.

## Reducing dependence on distant weather

[NOAA’s discussion of GEFS uncertainty](https://www.emc.ncep.noaa.gov/emc/pages/numerical_forecast_systems/gefs/faq.php) explains how predictability can differ from one weather event to the next. This study has only the control member. Fixed horizon weights provide a testable approximation. The [weighting experiment](strait-pressure-reliability-plan.md) compares these methods.

* **Tide** uses the earlier astronomical and observed offset prediction. **NOAA** is the published harmonic without measured offset. It is available out to 14 days but lacks proof of historical issue vintage.
* **Full** applies the 24-hour pressure response without any additional damping. **7 days** multiplies that height change by exp(−lead in days / 7). **Linear** uses the fraction of the 14 days remaining.
* **Seasonal** lets the pressure forecast relax toward a smooth annual fit to [2022 monthly air pressures](pressure-prior.json). A single year supplies a weak prior.

### 2023 combined calendar

| Range | Tide | NOAA | Full | 7 days | Linear | Seasonal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 14 days | 7.98 | 14.10 | 6.73 | 7.35 | 7.32 | 7.15 |
| Hours 1–48 | 5.57 | 13.93 | 4.66 | 4.70 | 4.68 | 4.75 |
| Days 3–7 | 7.47 | 14.46 | 6.26 | 6.65 | 6.49 | 6.56 |
| Week two | 8.86 | 13.94 | 7.51 | 8.38 | 8.40 | 8.07 |
| Day 14 | 9.41 | 13.82 | 7.60 | 9.02 | 9.32 | 8.63 |

| Station | Windows | Hours | Tide | Full | 7 days | 7-day MAE | 7-day bias | Linear | NOAA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 12 | 4030 | 8.30 | 7.14 | 7.70 | 6.02 | 0.21 | 7.66 | 12.79 |
| San Francisco | 12 | 4031 | 7.72 | 6.47 | 7.10 | 5.52 | -0.32 | 7.06 | 13.30 |
| Alameda | 12 | 4031 | 7.53 | 6.12 | 6.84 | 5.32 | -0.49 | 6.80 | 12.11 |
| Richmond | 11 | 3688 | 7.47 | 6.04 | 6.75 | 5.25 | -0.35 | 6.71 | 14.21 |
| Redwood City | 12 | 3955 | 8.05 | 6.78 | 7.43 | 5.80 | -0.83 | 7.39 | 14.31 |
| Martinez | 12 | 4031 | 8.33 | 7.23 | 7.76 | 6.00 | -0.03 | 7.72 | 16.70 |
| Port Chicago | 12 | 4032 | 8.45 | 7.36 | 7.89 | 6.11 | -0.12 | 7.86 | 15.26 |

The seven-day weight improves the full period by 7.84% and week two by 5.43%. With any one launch removed the gain remains at least 0.53 cm. The [daily and per-station record](weight-total-2023.json) includes all methods, error signs and masked launches. The [original dates](weight-primary-2023.json) and [shifted dates](weight-shift-2023.json) remain separate.

### 2024 combined calendar

| Range | Tide | NOAA | Full | 7 days | Linear | Seasonal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 14 days | 7.23 | 8.27 | 6.36 | 6.57 | 6.52 | 6.43 |
| Hours 1–48 | 6.55 | 7.67 | 4.84 | 4.88 | 4.85 | 4.87 |
| Days 3–7 | 7.29 | 8.03 | 6.07 | 6.45 | 6.29 | 5.95 |
| Week two | 7.43 | 8.65 | 6.95 | 7.09 | 7.10 | 7.15 |
| Day 14 | 7.88 | 7.78 | 7.29 | 7.65 | 7.82 | 7.41 |

| Station | Windows | Hours | Tide | Full | 7 days | 7-day MAE | 7-day bias | Linear | NOAA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 13 | 4368 | 7.69 | 6.18 | 6.80 | 4.87 | 0.74 | 6.69 | 7.90 |
| Alameda | 13 | 4368 | 6.82 | 5.78 | 6.03 | 4.48 | 0.77 | 5.97 | 6.62 |
| Richmond | 9 | 2978 | 6.25 | 5.32 | 5.46 | 3.99 | 1.01 | 5.38 | 7.43 |
| Redwood City | 13 | 4340 | 7.49 | 6.71 | 6.84 | 5.27 | 0.34 | 6.80 | 8.59 |
| Martinez | 13 | 4367 | 7.75 | 7.08 | 7.20 | 5.59 | 0.78 | 7.17 | 9.79 |
| Port Chicago | 11 | 3689 | 7.40 | 7.10 | 7.12 | 5.69 | 0.59 | 7.12 | 9.26 |

The seven-day weight improves the full period by 9.12% and week two by 4.64%. With any one launch removed the gain remains at least 0.37 cm. The [daily and per-station record](weight-total-2024.json) includes all methods, error signs and masked launches. The [original dates](weight-primary-2024.json) and [shifted dates](weight-shift-2024.json) remain separate.

Both seven-day and linear weighting meet the combined requirements on the independent calendars and on the simultaneous six-site subset. Only the seven-day weight also clears both shifted independent calendars. The first 2024 sample alone remains too small. The full pressure response has the best combined average in 2024 but increases final-day error at Richmond by 9.97%. The seasonal prior also exceeds the 5% guardrail. These comparisons support **a new validation of the seven-day weighting**, with the unchanged tide, unchanged full pressure and linear weight retained as references.

## A shelf-wave hypothesis

The [California coastal meteorology review](https://www.nationalacademies.org/read/1991/chapter/8) reports poleward propagation of some sea level responses to winds to the south. The [shelf experiment](strait-shelf-wave-plan.md) uses only the original twelve wind archives. At 35°N 121°W, 36°N 122°W, 37°N 122.5°W and 38°N 123°W we calculate wind stress from hourly velocity, air density 1.225 kg/m³ and drag 0.0013. Sum the change in alongshore stress times each segment’s length divided by water density, gravity and a nominal 100 m depth. For a 3 m/s poleward propagation speed, the three segments contribute after 28.8, 16.6 and 5.5 hours. A 12-hour relaxation smooths the sum. A comparison uses zero travel time and another uses the northern wind alone. All variants add to the full 24-hour pressure estimate.

| Station calendars | Pressure alone | Lagged shelf | Instant shelf | Point Reyes only | Local Bay wind |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023 | 7.11 | 6.01 | 5.95 | 6.31 | 7.46 |
| 2024 | 6.37 | 6.51 | 6.75 | 6.75 | 6.55 |

The lagged shelf term clears the [2023 checks](shelf-2023.json). In [2024](shelf-2024.json) it makes the second week 11.34% worse than pressure alone. The instantaneous and point-only variants also lose in 2024. Keep the physical hypothesis open and reject these assumptions for prediction. A calculation with four wind grid cells and a nominal shelf depth cannot establish a measured wave speed.
