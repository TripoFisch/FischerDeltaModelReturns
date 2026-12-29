# How well did the astronomical tide transfer?

The 2022 record fits amplitudes and phase. Future forcing consists of the astronomical arguments and the stage deviation over the preceding three days. The 2023 runs compared mechanisms. The earlier [transfer plan](strait-transfer-plan.md) fixed the primary and secondary arms before the 2024 observations were opened. The [lock](locked.sha256) records 12 scripts, 15 plans and 14 development outputs.

The [Bay extension](../../../python/fdmr_plugins/fvcom/extend.py) supplies the 15-term control. We use the historical gauge as the training series and omit wind and river predictors in every arm. This is a comparison of the tide calculation in isolation. The coupled production forecast has other inputs and first uses the external Bay forecast.

The primary candidate fits **56** independent tidal constituents using UTide’s astronomical arguments, including the two slow terms Mf and MSf already present in the control. The 54-line alternative omits both. The secondary adds group-specific phase and amplitude estimates from the preceding 59 days, then a decaying estimate of the latest weather pulse. See [the full set of variations](methods.md).

**Read across a row in centimetres.** Each model is paired to the same observed hourly level in local mean lower low water. Error means root mean squared error, or RMSE. The station mean gives each gauge one vote. A signed bias above zero means a level too high. Range error means predicted maximum minus minimum, less the observed span, on the same hours of each run. A gauge contributes a run when it has at least 90% of measurements for that period. Repeated forecasts of one hour are distinct decisions. Their errors are correlated.

The raw NOAA tide is the published astronomical series available at retrieval. It has no fresh weather or river forecast. To test how much comes from simply knowing the recent mean water level we also give that tide its **own** 72-hour measured offset. This adjusted tide is a diagnostic constructed here. Only [the SFBOFS comparison](archive.md) uses actual dated forecast files.

## 2023 development

| Station | Windows | Hours | 15 terms | 56 terms | Secondary | NOAA | Adjusted NOAA | 56-term bias | 56-term range error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 66 | 22165 | 8.54 | 7.52 | 7.39 | 12.93 | 7.63 | -1.03 | -2.00 |
| San Francisco | 66 | 22168 | 7.93 | 6.64 | 6.47 | 13.26 | 6.81 | -0.74 | -0.65 |
| Alameda | 66 | 22173 | 8.33 | 6.69 | 6.60 | 12.08 | 6.85 | -0.71 | -4.04 |
| Richmond | 63 | 21030 | 7.75 | 6.46 | 6.37 | 14.75 | 7.90 | -0.71 | -4.20 |
| Redwood City | 66 | 21756 | 9.95 | 7.46 | 7.15 | 14.25 | 7.85 | -0.67 | -7.95 |
| Martinez | 66 | 22171 | 8.94 | 7.87 | 7.45 | 16.73 | 7.73 | -0.55 | -10.62 |
| Port Chicago | 66 | 22176 | 9.45 | 8.16 | 7.92 | 15.21 | 8.90 | -0.64 | -4.75 |

The 56-term level fit beats the control at 7 of 7 gauges. The raw NOAA comparison is 7 of 7. Giving NOAA its recent mean offset reduces the record to 6 of 7. On the runs with sufficient measurements for all seven gauges, the candidate improves the station mean in 63 of 63 launches.

| Forecast period | 15 terms | 56 terms | Secondary | NOAA | Adjusted NOAA | Hold last | 56-term mean absolute error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All 14 days | 8.70 | 7.26 | 7.05 | 14.17 | 7.67 | 82.63 | 5.72 |
| First 48 h | 7.71 | 6.08 | 5.37 | 13.89 | 6.40 | 83.86 | 4.78 |
| Days 3–7 | 8.57 | 7.13 | 6.92 | 14.14 | 7.65 | 82.90 | 5.65 |
| Week 2 | 9.05 | 7.65 | 7.55 | 14.27 | 8.00 | 81.91 | 6.06 |
| Day 14 | 9.10 | 7.71 | 7.62 | 14.41 | 7.98 | 83.21 | 6.11 |

### Did we match the shape of the tide?

Here we remove each series’ mean separately within each launch. This deliberately ignores constant offsets and cannot establish absolute water-level skill. A good mean forecast can still miss high and low tide.

| Station | 15 terms | 56 terms | Secondary | NOAA |
| --- | ---: | ---: | ---: | ---: |
| Point Reyes | 6.49 | 5.05 | 4.93 | 5.16 |
| San Francisco | 6.43 | 4.73 | 4.55 | 4.88 |
| Alameda | 7.02 | 4.94 | 4.85 | 5.10 |
| Richmond | 6.39 | 4.72 | 4.63 | 5.78 |
| Redwood City | 8.99 | 6.08 | 5.75 | 6.62 |
| Martinez | 7.65 | 6.36 | 5.87 | 6.16 |
| Port Chicago | 7.99 | 6.41 | 6.17 | 7.25 |

The primary method’s shape RMSE averaged 5.47 cm against NOAA’s 5.85 cm. Martinez is the exception. Adjusting a prediction by a constant cannot change this score.

### Daily forecast errors

| Day | 15 terms | 56 terms | Secondary | NOAA | Adjusted NOAA |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 7.33 | 5.60 | 4.66 | 13.78 | 5.90 |
| 2 | 8.07 | 6.52 | 5.98 | 13.94 | 6.86 |
| 3 | 8.28 | 6.76 | 6.40 | 14.12 | 7.22 |
| 4 | 8.32 | 6.85 | 6.64 | 14.00 | 7.39 |
| 5 | 8.71 | 7.30 | 7.11 | 14.04 | 7.81 |
| 6 | 8.77 | 7.34 | 7.17 | 14.38 | 7.90 |
| 7 | 8.76 | 7.35 | 7.23 | 14.23 | 7.89 |
| 8 | 9.11 | 7.76 | 7.63 | 14.24 | 8.20 |
| 9 | 8.97 | 7.56 | 7.43 | 14.31 | 8.00 |
| 10 | 8.94 | 7.52 | 7.43 | 14.17 | 7.92 |
| 11 | 9.24 | 7.85 | 7.74 | 14.26 | 8.13 |
| 12 | 9.07 | 7.63 | 7.54 | 14.34 | 7.91 |
| 13 | 8.96 | 7.55 | 7.48 | 14.26 | 7.84 |
| 14 | 9.10 | 7.71 | 7.62 | 14.41 | 7.98 |

The 56-term full-record change relative to the 15-term fit is -16.6%. Five-hour input delay gives -16.6%, the scheduled 15-day subset -15.7%, and all finite target readings -16.5%. [Full errors](orbit-develop-scores.json), [each day](orbit-develop-daily.json), [decision checks](develop-water-gates.json), [spaced deletions](develop-deletions.json).

## 2024 transfer

| Station | Windows | Hours | 15 terms | 56 terms | Secondary | NOAA | Adjusted NOAA | 56-term bias | 56-term range error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 27 | 9072 | 9.28 | 6.56 | 6.50 | 7.09 | 6.50 | -0.33 | -6.92 |
| San Francisco | 27 | 9072 | 8.87 | 6.22 | 6.20 | 6.86 | 6.40 | -0.13 | -5.84 |
| Alameda | 27 | 9065 | 9.52 | 6.43 | 6.43 | 6.64 | 6.58 | 0.13 | -9.48 |
| Richmond | 27 | 8923 | 9.14 | 6.74 | 6.76 | 7.68 | 7.54 | -0.01 | -8.26 |
| Redwood City | 27 | 9068 | 11.04 | 7.12 | 7.15 | 7.81 | 7.40 | 0.32 | -11.51 |
| Martinez | 27 | 9068 | 9.71 | 7.84 | 7.80 | 8.53 | 7.37 | 0.10 | -10.91 |
| Port Chicago | 23 | 7678 | 10.20 | 8.36 | 8.34 | 9.20 | 8.27 | 0.63 | -8.63 |

The 56-term level fit beats the control at 7 of 7 gauges. The raw NOAA comparison is 7 of 7. Giving NOAA its recent mean offset reduces the record to 4 of 7. On the runs with sufficient measurements for all seven gauges, the candidate improves the station mean in 23 of 23 launches.

| Forecast period | 15 terms | 56 terms | Secondary | NOAA | Adjusted NOAA | Hold last | 56-term mean absolute error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All 14 days | 9.68 | 7.04 | 7.03 | 7.69 | 7.15 | 82.65 | 5.51 |
| First 48 h | 9.21 | 6.29 | 5.84 | 8.03 | 6.46 | 84.18 | 4.75 |
| Days 3–7 | 9.89 | 7.18 | 7.24 | 7.93 | 7.43 | 83.11 | 5.58 |
| Week 2 | 9.65 | 7.14 | 7.19 | 7.41 | 7.16 | 81.79 | 5.68 |
| Day 14 | 10.16 | 7.67 | 7.69 | 6.82 | 7.38 | 83.12 | 6.33 |

### Did we match the shape of the tide?

Here we remove each series’ mean separately within each launch. This deliberately ignores constant offsets and cannot establish absolute water-level skill. A good mean forecast can still miss high and low tide.

| Station | 15 terms | 56 terms | Secondary | NOAA |
| --- | ---: | ---: | ---: | ---: |
| Point Reyes | 8.14 | 4.87 | 4.78 | 4.89 |
| San Francisco | 7.99 | 4.93 | 4.89 | 5.17 |
| Alameda | 8.77 | 5.28 | 5.27 | 5.53 |
| Richmond | 8.23 | 5.47 | 5.45 | 5.95 |
| Redwood City | 10.43 | 6.15 | 6.22 | 6.63 |
| Martinez | 8.77 | 6.64 | 6.58 | 6.24 |
| Port Chicago | 9.21 | 7.11 | 7.09 | 7.47 |

The primary method’s shape RMSE averaged 5.78 cm against NOAA’s 5.98 cm. Martinez is the exception. Adjusting a prediction by a constant cannot change this score.

### Daily forecast errors

| Day | 15 terms | 56 terms | Secondary | NOAA | Adjusted NOAA |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 8.60 | 5.59 | 4.97 | 7.68 | 5.72 |
| 2 | 9.79 | 6.92 | 6.58 | 8.40 | 7.11 |
| 3 | 9.56 | 6.56 | 6.72 | 7.96 | 6.99 |
| 4 | 9.56 | 6.92 | 6.92 | 7.71 | 7.24 |
| 5 | 10.70 | 8.13 | 8.21 | 8.36 | 8.22 |
| 6 | 9.90 | 7.09 | 7.16 | 7.95 | 7.50 |
| 7 | 9.72 | 7.12 | 7.16 | 7.66 | 7.39 |
| 8 | 10.62 | 8.15 | 8.23 | 8.32 | 8.13 |
| 9 | 8.95 | 6.25 | 6.31 | 7.39 | 6.71 |
| 10 | 9.13 | 6.65 | 6.71 | 7.19 | 6.79 |
| 11 | 9.35 | 6.87 | 6.91 | 7.06 | 6.85 |
| 12 | 9.41 | 6.88 | 6.93 | 7.72 | 6.99 |
| 13 | 9.82 | 7.34 | 7.37 | 7.26 | 7.15 |
| 14 | 10.16 | 7.67 | 7.69 | 6.82 | 7.38 |

The 56-term full-record change relative to the 15-term fit is -27.3%. Five-hour input delay gives -27.2%, the scheduled 15-day subset -29.7%, and all finite target readings -27.2%. [Full errors](orbit-transfer-scores.json), [each day](orbit-transfer-daily.json), [decision checks](transfer-water-gates.json), [spaced deletions](transfer-deletions.json).

## Limits and decision

Advance the primary method to an independent **field** replay. The gain against the existing harmonic control holds across all seven sites. The smaller advantage against adjusted NOAA predictions is sensitive to measurement uncertainty. In 2024 the raw published tide won on **day 14**, even as the 56-term fit won on all 14 days combined. The 2024 range errors also show systematically underestimated total spans. Both ends of the tide deserve separate checks.

The secondary method brought the full error down a further 0.01 cm in 2024, while making the second week and final day slightly worse. Do not select it over the simpler method. Inspect [instrument sensitivity](uncertainty.md), [the January–July gap](boundary.md), [station positions](shore.md) and [currents](currents.md) before interpreting any marginal difference.
