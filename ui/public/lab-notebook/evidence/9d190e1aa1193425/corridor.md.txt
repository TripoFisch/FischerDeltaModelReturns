# Does the Gate improvement reach Port Chicago?

A smaller tide error at San Francisco gets some way inland. The larger improvement comes from separating the current over shallow banks from the deeper flow in **San Pablo Bay**. The model still loses more than a quarter of the observed semidiurnal amplitude at Port Chicago. This is a mechanism worth testing on measured geometry.

## How water is routed

The [registered hydraulic experiment](strait-corridor-plan.md) uses the repository’s native Saint-Venant solver and the eight reaches in [the C100C study](../v170_additive_review_and_red_attacks_20261210/run_c100_baydelta_tidal_signal_and_red1.py). The central path starts at the Gate and travels through Central Bay, San Pablo Bay, Carquinez Strait, Benicia, Port Chicago, and Chipps Island. The two remaining arms supply the Sacramento and San Joaquin inputs. Each launch uses a 96-hour warm-up and the forecast tide at San Francisco with the Point Reyes anomaly from earlier readings. The hydraulic simulation never reads recent levels at Port Chicago. It has no wind correction, export schedule, Delta storage operations or forecast changes in river discharge.

Tide elevations are referred to San Francisco mean sea level, 0.969 m above NAVD88. Local mean lower low water is 0.018 m above NAVD88 at San Francisco and 0.335 m above it at Port Chicago. A relative tide predicted for San Francisco must therefore be lowered by 0.951 m on input, and the predicted inland level raised by 0.634 m on output. These constants come from the [gauge metadata](receipts.json).

The [shallow-bank test](strait-flats-plan.md) partitions the stage-dependent width above the original −1.6 m break. At any common water level the two parts have the same total top width, integrated area and wetted perimeter as the original section. Each part has its own momentum and velocity once the run starts. The parallel calculation first separates the banks near Grizzly and Honker bays. A second version divides each bank into two arms of half the length, closing their far ends. The third uses continuous parallel paths and also partitions San Pablo Bay. These are effective representations, with no claim of measured new canals.

## Two sources of river flow

[USGS Freeport](https://waterdata.usgs.gov/monitoring-location/USGS-11447650/) and [USGS Vernalis](https://waterdata.usgs.gov/monitoring-location/USGS-11303500/) supplied sixteen hourly-window series between them, across 22 launch dates. Federal requests then encountered HTTP 429 rate limits. We kept the gaps. [The original run](river.json) therefore has both sources for all six 2023 launches, one in 2024 and none for the archived December cycles. At the sole 2024 launch Port Chicago supplied only 291 of 336 eligible targets, below 90%. The original test cannot support a later-year 14-day score.

With [separate registration](strait-river-support-plan.md), California’s [CDEC service](https://cdec.water.ca.gov/) supplied the two hourly flow series for all 22 launches. Station identifiers FPT and VNS follow [the regional forecast documentation](https://emp.baydeltalive.com/assets/cc482762f4b790e79e3ec6ed8527b447/application/pdf/Realtime_Forecast_Feb09_2012_RMA_34N.pdf#page=19). We checked sensor 20, hourly FLOW and CFS, equal nominal and observed clocks, flag status, missing markers and uniqueness. We required at least 20 of the preceding 25 hourly bins, ending at 08 UTC, and positive mean flow. The controls hold that mean until the end of the run.

The California archive is a separately scored proxy. At Freeport, eight overlapping windows have a median absolute mean discrepancy of 0.52%. At Vernalis it is 8.62%, with one as high as 12.16%. Both meet the registered 10% median threshold. Comparing exact clock values also shows that no single summer offset eliminates the discrepancy.

| Station | Clock | Paired hours | Hourly RMSE m³/s | Median difference | Largest difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Freeport | UTC−8 | 192 | 31.54 | 0.52% | 4.43% |
| Vernalis | UTC−8 | 183 | 44.71 | 8.62% | 12.16% |
| Freeport | UTC−7 summer | 184 | 36.58 | 0.88% | 4.40% |
| Vernalis | UTC−7 summer | 175 | 44.29 | 8.58% | 12.22% |

## How to read the scores

All level errors are centimetres, with a positive bias meaning too high. Shape removes a separate mean per launch. The amplitude ratio and signed phase lag come from a 12.420601-hour sinusoid fitted to the matched times on each launch. A ratio below 1 indicates a weak semidiurnal response. Positive lag means late. A short fit cannot isolate the lunar component from its nearby frequencies. The measured tide reference and published harmonic are additional comparisons. The former is the annual 56-line fit at Port Chicago using its own preceding 72-hour anomaly wherever at least 58 hourly observations are available.

### 2023 seasonal panel, 14 days

| Treatment | Starts | RMSE | MAE | Bias | Shape | Amplitude | Lag min | Week 2 | Day 14 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier tide | 6 | 17.59 | 14.34 | 3.80 | 15.42 | 0.71 | 3.1 | 17.87 | 17.69 |
| 56 terms | 6 | 17.15 | 13.98 | 4.15 | 14.88 | 0.70 | 1.6 | 17.34 | 17.09 |
| Narrow, 15 | 6 | 14.75 | 11.60 | -1.59 | 13.31 | 0.99 | -30.5 | 14.72 | 15.10 |
| Narrow, 56 | 6 | 14.76 | 11.76 | -1.39 | 13.39 | 0.98 | -32.2 | 14.58 | 15.07 |
| More sections | 6 | 17.13 | 13.97 | 4.14 | 14.86 | 0.70 | 1.4 | 17.32 | 17.07 |
| Two parallel banks | 6 | 16.41 | 13.51 | 2.03 | 14.79 | 0.69 | 9.5 | 16.62 | 16.28 |
| Closed arms | 6 | 16.42 | 13.53 | 2.04 | 14.78 | 0.69 | 8.3 | 16.63 | 16.28 |
| Include San Pablo | 6 | 14.07 | 11.55 | 0.27 | 12.54 | 0.74 | 2.0 | 14.29 | 13.98 |
| Port Chicago fit | 6 | 9.06 | 6.94 | 1.10 | 6.93 | 1.00 | 0.1 | 10.67 | 9.89 |
| NOAA tide | 6 | 13.82 | 11.41 | -10.58 | 7.65 | 1.01 | -1.9 | 13.75 | 12.95 |

[Fixed Pacific time](dwr-fixed-2023.json) · [Summer shift](dwr-daylight-2023.json) · [Federal observations only](corridor-2023.json)

### 2024 seasonal panel, 14 days

| Treatment | Starts | RMSE | MAE | Bias | Shape | Amplitude | Lag min | Week 2 | Day 14 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier tide | 5 | 16.36 | 14.27 | -3.79 | 15.04 | 0.70 | 1.8 | 17.58 | 16.55 |
| 56 terms | 5 | 15.47 | 13.57 | -3.40 | 14.15 | 0.70 | 2.7 | 16.84 | 16.00 |
| Narrow, 15 | 5 | 15.88 | 12.68 | -7.61 | 12.92 | 0.98 | -29.8 | 16.17 | 14.06 |
| Narrow, 56 | 5 | 15.53 | 12.48 | -7.41 | 12.55 | 0.96 | -29.2 | 15.83 | 14.37 |
| More sections | 5 | 15.46 | 13.55 | -3.41 | 14.14 | 0.70 | 2.4 | 16.83 | 15.98 |
| Two parallel banks | 5 | 15.99 | 13.85 | -4.77 | 14.27 | 0.69 | 10.5 | 17.04 | 15.92 |
| Closed arms | 5 | 15.97 | 13.86 | -4.82 | 14.24 | 0.68 | 9.5 | 17.02 | 15.91 |
| Include San Pablo | 5 | 14.60 | 12.26 | -5.99 | 12.18 | 0.73 | 2.8 | 15.41 | 14.08 |
| Port Chicago fit | 5 | 6.91 | 5.75 | -0.58 | 5.98 | 0.98 | 1.8 | 7.85 | 7.95 |
| NOAA tide | 5 | 9.87 | 7.81 | -5.61 | 6.78 | 0.99 | -0.0 | 11.05 | 7.86 |

[Fixed Pacific time](dwr-fixed-2024.json) · [Summer shift](dwr-daylight-2024.json) · [Federal observations only](corridor-2024.json)

### December 2024, matched 48 hours

| Treatment | Starts | RMSE | MAE | Bias | Shape | Amplitude | Lag min | Week 2 | Day 14 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier tide | 9 | 18.99 | 15.78 | 3.25 | 17.34 | 0.74 | 7.8 | — | — |
| 56 terms | 9 | 18.07 | 15.06 | 4.01 | 16.40 | 0.70 | 1.5 | — | — |
| Narrow, 15 | 9 | 15.70 | 12.07 | -0.22 | 13.77 | 1.01 | -25.7 | — | — |
| Narrow, 56 | 9 | 17.11 | 13.35 | 0.24 | 15.57 | 0.96 | -32.0 | — | — |
| More sections | 9 | 18.05 | 15.04 | 4.00 | 16.38 | 0.70 | 1.2 | — | — |
| Two parallel banks | 9 | 17.95 | 14.99 | 2.71 | 16.55 | 0.69 | 9.2 | — | — |
| Closed arms | 9 | 17.89 | 14.94 | 2.61 | 16.49 | 0.69 | 8.1 | — | — |
| Include San Pablo | 9 | 15.80 | 13.08 | 1.58 | 14.30 | 0.73 | 0.6 | — | — |
| Port Chicago fit | 9 | 13.53 | 10.80 | -3.78 | 8.51 | 0.97 | -0.5 | — | — |
| NOAA tide | 9 | 12.40 | 9.33 | -4.44 | 8.90 | 0.99 | -0.3 | — | — |
| SFBOFS | 9 | — | — | — | 8.03 | 0.98 | -0.1 | — | — |

[Fixed Pacific time](dwr-fixed-archive.json) · [Summer shift](dwr-daylight-archive.json) · [Federal observations only](corridor-archive.json)

The December 3 start had only 33 valid target readings in its first 48 hours. Nine archived cycles met the 40-hour rule. The [archive comparison](archive.md) uses only tide shape for SFBOFS because its absolute reference is a different surface. The extended split gives 14.30 cm of shape error against 8.03 cm for SFBOFS. A Port Chicago gauge reconstruction gives 8.51 cm. No rival win.

## What survives?

* **Boundary.** At otherwise unchanged hydraulic settings, the 56-term forcing improves seasonal agreement in both years on the California archive. A narrow alternative has a more realistic semidiurnal amplitude but is about half an hour too early. Doubling the number of intervals per reach barely moves the result.
* **Storage.** Separating only the two eastern banks fails. Closing their ends also fails. Including San Pablo improves the 2023 full-period RMSE by about 18% relative to the 56-term single-channel result. In 2024 the gain is about 6%. It survives every one-launch deletion and the 7.5-minute test. The 2023 federal-only pair gives 16.87 to 13.93 cm.
* **Continuity.** Every free-node imbalance is below 0.01 m³/s and the boundary follows the requested end-of-step clock. All 126 federal-input runs and 792 California runs retained water in the sections. The minimum depth in any new bank exceeded 0.15 m. [USGS checks](corridor-audit.json), [fixed-time checks](dwr-fixed-audit.json), [daylight checks](dwr-daylight-audit.json).
* **Limitation.** The extended split gives a slight high bias in 2023 and a larger low bias in 2024. The surviving phase and amplitude problems call for [mapped channel measurements](survey.md). None of the hydraulic variants matches the overall score of the simpler local tide fit.
