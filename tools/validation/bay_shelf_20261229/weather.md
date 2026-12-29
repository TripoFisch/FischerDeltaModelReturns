# Does weather help two weeks ahead?

**Yes in these 2021 replays.** The original weighted pressure response reduced the 14-day error of the annual local tide by 10.5% in the Bay panel and by 11.2% in the separate coastal panel. All ten individual gauges improved. The first forecast week benefited the most. Week two improved by 4.9% and 5.1% respectively. The hardest comparison is the final day, with gains of just 2.6% and 2.7%.

Each forecast uses a historical gauge record and dated atmospheric fields. It is a station-level research forecast. A tide that has been given a weather forecast does not establish a current direction or the amount of salt moving upstream.

We retained 14 independent forecast windows spaced three weeks apart. They do not overlap. Similar conditions can still persist across dates and sites. Each row compares predictions on the very same readings. The average is the mean of station RMSEs. Day 14 uses only the final 24 forecast hours. Calculations use the [registered criteria](shelf-barometer-plan.md) and [measurement checks](methods.md).

## Point Reyes and six Bay sites

Errors are in centimetres over the whole forecast. **Dated weather** applies the previously chosen seven-day weight. **Full** keeps the same pressure response through day 14 without reducing its weight.

| Station | Starts | Hours | 15 terms | 56 terms | Dated weather | Full | Hold |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 14 | 4673 | 8.04 | 7.06 | 6.28 | 5.99 | 75.65 |
| San Francisco | 14 | 4697 | 7.60 | 6.42 | 5.63 | 5.19 | 78.97 |
| Alameda | 14 | 4704 | 8.31 | 6.71 | 5.94 | 5.51 | 89.77 |
| Richmond | 13 | 4329 | 8.07 | 6.84 | 6.00 | 5.51 | 80.59 |
| Redwood City | 14 | 4697 | 10.07 | 7.33 | 6.71 | 6.32 | 109.94 |
| Martinez | 14 | 4697 | 8.94 | 7.30 | 6.56 | 6.16 | 67.65 |
| Port Chicago | 14 | 4637 | 9.79 | 7.94 | 7.28 | 6.94 | 62.19 |

| Mean station RMSE, cm | First 48 h | Days 3–7 | Week 2 | Day 14 | 14 days |
| --- | ---: | ---: | ---: | ---: | ---: |
| 56 terms | 7.05 | 7.73 | 6.60 | 7.05 | 7.08 |
| Dated weather | 5.94 | 6.59 | 6.27 | 6.86 | 6.34 |
| Linear taper | 5.87 | 6.37 | 6.27 | 7.00 | 6.25 |
| Full | 5.79 | 6.05 | 5.91 | 6.71 | 5.94 |
| Instantaneous | 5.39 | 6.30 | 6.08 | 7.05 | 6.07 |
| Forecast pressure alone | 6.43 | 7.04 | 6.29 | 7.01 | 6.59 |
| Published tide | 9.41 | 9.43 | 7.38 | 7.18 | 8.47 |
| Published + recent offset | 7.00 | 7.74 | 6.95 | 7.56 | 7.25 |
| Published + offset + weather | 5.96 | 6.79 | 6.65 | 7.37 | 6.61 |

[Original scores](bay-primary.json) · [Earlier cutoff](bay-delay5.json) · [All finite targets](bay-finite.json) · [Decision checks](bay-decision.json)

## Three coastal sites outside the Bay study

Errors are in centimetres over the whole forecast. **Dated weather** applies the previously chosen seven-day weight. **Full** keeps the same pressure response through day 14 without reducing its weight.

| Station | Starts | Hours | 15 terms | 56 terms | Dated weather | Full | Hold |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Arena Cove | 14 | 4697 | 9.01 | 8.18 | 7.16 | 6.53 | 77.69 |
| Monterey | 14 | 4703 | 6.86 | 5.86 | 5.16 | 4.82 | 70.38 |
| Port San Luis | 14 | 4697 | 6.96 | 5.94 | 5.42 | 5.16 | 68.56 |

| Mean station RMSE, cm | First 48 h | Days 3–7 | Week 2 | Day 14 | 14 days |
| --- | ---: | ---: | ---: | ---: | ---: |
| 56 terms | 6.08 | 7.01 | 6.52 | 7.05 | 6.66 |
| Dated weather | 4.95 | 5.83 | 6.19 | 6.85 | 5.91 |
| Linear taper | 4.89 | 5.60 | 6.19 | 7.00 | 5.82 |
| Full | 4.83 | 5.28 | 5.82 | 6.61 | 5.50 |
| Instantaneous | 4.53 | 5.32 | 6.00 | 6.95 | 5.58 |
| Forecast pressure alone | 5.49 | 6.27 | 6.23 | 7.00 | 6.16 |
| Common Bay forcing | 4.99 | 5.90 | 6.19 | 6.85 | 5.95 |
| Published tide | 8.51 | 8.63 | 6.27 | 6.65 | 7.53 |
| Published + recent offset | 5.88 | 6.62 | 6.35 | 7.19 | 6.41 |
| Published + offset + weather | 4.76 | 5.51 | 6.06 | 7.02 | 5.71 |

[Original scores](coast-primary.json) · [Earlier cutoff](coast-delay5.json) · [All finite targets](coast-finite.json) · [Decision checks](coast-decision.json)

## Why keep the tapered response?

The original method beat the annual tide in 11 of the 13 launches with usable 14-day scores at every Bay station. At the three other coastal stations it won 12 of 14. We still see a lower overall error after excluding any one launch. The worst such exclusions leave at least 0.63 cm of improvement in the Bay and 0.67 cm at the other stations. The main result passes both the principal and strictly simultaneous station checks in each region. Five hours of delay or keeping every finite target preserves the direction of the result.

Although full pressure gave a smaller average error in 2021, it misses a registered check. Day 14 at Arena Cove worsened by 5.10%. Point Reyes worsened by 6.42% on the simultaneous Bay hours. The [previous late-season comparison](../bay_strait_20261229/weather.md) had already shown a similar issue at Richmond. Retain the original weight for research. There is no general case for switching to full pressure from these results.

## How the gain changes by day

| Day | Bay tide | Bay weather | Bay published | Other coast tide | Other coast weather | Other coast published |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 6.39 | 5.70 | 9.11 | 5.24 | 4.40 | 7.76 |
| 2 | 7.64 | 6.16 | 9.68 | 6.80 | 5.44 | 9.20 |
| 3 | 8.36 | 6.59 | 9.63 | 7.64 | 6.03 | 9.43 |
| 4 | 6.95 | 5.89 | 8.98 | 5.80 | 4.84 | 7.82 |
| 5 | 7.12 | 6.20 | 9.23 | 6.72 | 5.68 | 8.33 |
| 6 | 8.02 | 6.96 | 9.66 | 7.71 | 6.49 | 9.10 |
| 7 | 7.69 | 6.86 | 9.23 | 6.97 | 5.92 | 8.26 |
| 8 | 6.25 | 5.64 | 7.72 | 6.35 | 5.69 | 6.89 |
| 9 | 5.67 | 5.31 | 7.31 | 5.96 | 5.58 | 5.87 |
| 10 | 7.19 | 6.87 | 7.29 | 6.61 | 6.32 | 5.91 |
| 11 | 7.01 | 6.70 | 7.25 | 6.61 | 6.32 | 5.72 |
| 12 | 6.45 | 6.18 | 7.22 | 6.40 | 6.09 | 6.01 |
| 13 | 6.49 | 6.20 | 7.38 | 6.68 | 6.37 | 6.62 |
| 14 | 7.05 | 6.86 | 7.18 | 7.05 | 6.85 | 6.65 |

The comparison with NOAA changes when the reference gets the same information. See [matched tides and the archived Bay model](comparison.md), [geographic alternatives](shore.md) and [extremes and instrument sensitivity](high-water.md).
