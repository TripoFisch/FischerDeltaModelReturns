# Forty-eight hours against actual archived Bay forecasts

The rival is the National Ocean Service [San Francisco Bay Operational Forecast System](https://tidesandcurrents.noaa.gov/ofs/sfbofs/sfbofs.html), SFBOFS. Its station products contain forecasts for a particular 09 UTC cycle. The standalone gauge runs are **historical reconstructions** with an observation cutoff before the same cycle. This is a fairer short-horizon comparison than comparing a 14-day station fit to a rolling series of analyses.

The October 2024 archive probes returned no station forecasts. [The follow-up calendar](cycles.json) retained 16 forecast files from the 45 requested November 1–December 15 cycles. Ten also had a usable common initialization for the gauge model, between December 3 and 15. Nine of those ten had enough actual target measurements for all seven gauges. The other had insufficient readings at Port Chicago. [The matched record](cycles-matched.json) contains every cycle used and its timing.

The archive stores the water surface relative to a geoid, while gauge heights are measured relative to local mean lower low water. We compare **tide shape in centimetres** after subtracting each series’ own mean at each site, separately on the common times within a cycle. This alone cannot validate an absolute flood level. No target mean enters an issued prediction.

## Did the station tide follow the observed signal?

| Gauge | Cycles | Hours | 15 terms | 56 terms | Secondary | NOAA harmonic | SFBOFS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 10 | 480 | 10.28 | 5.77 | 5.68 | 5.57 | 7.80 |
| San Francisco | 10 | 480 | 9.89 | 6.10 | 6.23 | 6.20 | 6.58 |
| Alameda | 10 | 480 | 10.36 | 6.63 | 6.86 | 6.87 | 8.78 |
| Richmond | 10 | 480 | 9.84 | 6.87 | 7.00 | 7.28 | 6.78 |
| Redwood City | 10 | 480 | 11.85 | 7.48 | 7.77 | 8.12 | 18.44 |
| Martinez | 10 | 480 | 10.24 | 7.91 | 7.90 | 7.58 | 7.34 |
| Port Chicago | 9 | 432 | 11.14 | 8.51 | 8.79 | 8.90 | 8.03 |

The 56-term method beats SFBOFS at **four of seven** gauges. SFBOFS is closer at Richmond, Martinez and Port Chicago. Redwood City accounts for much of the difference. Without Alameda, whose model point lies across a [partly dry mapped segment](shore.md), the count is three of six. The result deserves another season.

| Launches | Horizon | Won cycles | 15 terms | 56 terms | NOAA tide | SFBOFS | 56 wet | SFBOFS wet |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Every cycle | Hours 1–24 | 8 / 9 | 9.82 | 5.92 | 6.10 | 8.34 | 5.96 | 8.37 |
| Every cycle | Hours 1–48 | 7 / 9 | 10.51 | 7.04 | 7.22 | 9.11 | 7.11 | 9.16 |
| Every cycle | After archive posting | 7 / 9 | 10.47 | 7.01 | 7.18 | 9.13 | 7.07 | 9.18 |
| 48 hours apart | Hours 1–24 | 5 / 5 | 8.25 | 5.08 | 5.11 | 7.94 | 5.15 | 7.98 |
| 48 hours apart | Hours 1–48 | 4 / 5 | 9.81 | 6.41 | 6.61 | 8.93 | 6.49 | 9.00 |
| 48 hours apart | After archive posting | 4 / 5 | 9.80 | 6.38 | 6.60 | 8.93 | 6.45 | 8.99 |

A won cycle means a lower equal-gauge shape error with all seven gauges eligible. The station averages retain the additional partial cycle wherever supported. Posted files appeared about 87–96 minutes after the 09 UTC cycle. The after-posting panel drops targets at or before the archived file timestamp. That timestamp does not prove when an end user could first access the forecast.

The [cycle protocol](strait-cycle-plan.md) requires ten cycles at three stations. Six sites reached ten, with nine complete at all seven. Only six starts remain at least 48 hours apart. An in-period mean is a diagnostic for tide shape and cannot supply a datum correction for future launches. The 09 UTC cycle identifies initialization. Public posting came later.

## When the other forecast ends

The [handoff study](strait-handoff-plan.md) tests only subsequent hours. Subtract hour zero from each model’s own 48-hour trajectory to eliminate the datum. Carry the mean of their last 25 hourly change differences into the 56-term extension, or relax it over 36 hours. A third alternative differences the first and last 12-hour mean changes and relaxes the adjustment. No later observation or newer cycle enters this calculation.

| Stations | Forecast period | 15 terms | 56 terms | Carry | Relax | First and last |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All named | Hours 49–336 | 12.53 | 10.09 | 13.97 | 10.52 | 9.72 |
| All named | Hours 49–168 | 14.57 | 12.32 | 15.79 | 13.15 | 11.60 |
| All named | Week 2 | 10.82 | 8.11 | 12.48 | 8.11 | 8.10 |
| All named | Day 14 | 10.92 | 7.95 | 12.80 | 7.95 | 7.94 |
| Wet segment | Hours 49–336 | 12.64 | 10.24 | 14.07 | 10.66 | 9.88 |
| Wet segment | Hours 49–168 | 14.71 | 12.49 | 15.94 | 13.31 | 11.79 |
| Wet segment | Week 2 | 10.92 | 8.23 | 12.53 | 8.24 | 8.22 |
| Wet segment | Day 14 | 11.02 | 8.07 | 12.84 | 8.07 | 8.06 |

These are absolute level errors after hour 48. The lasting offset is harmful. The first-and-last adjustment lowers the extension error in this sample, but its 15-day spacing test has only a single launch. It provides too little independent evidence for adoption. [All results](handoff.json), [archived forecast excerpts](forecasts.npz) and [forecast reader](cycle.py).

Current observations follow different clocks and depths. We do not substitute an interpolated SFBOFS velocity at a guessed layer for an exact meter pair. The [current comparisons](currents.md) use NOAA’s published current harmonics on matched native clocks.
