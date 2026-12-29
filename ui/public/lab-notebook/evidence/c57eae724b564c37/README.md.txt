# How much warning does weather give about Delta water temperature?

For 426 starts in July through November, using three successive forecasts of the same air change brought average temperature error down by **7.15%**. The result held across the six year and area comparisons in those months. Both spring groups in 2023 still failed. Retain the existing model and keep these alternatives experimental.

[All point forecasts and failures](contrasts.md) · [Uncertainty and temperature exposure](limits.md) · [Offline reconstruction](reproduce.md)

## What would have been useful on the water?

These figures measure the daily mean at a gauge. They describe earlier forecasts reconstructed from archived inputs. The unit is °C. The error statistic is the square root of mean squared differences, so large errors count more. Results are weighted by observed station-days.

Period | Station-days | Hold last | Seasonal | Weather to day 5 | Weather to day 14 | Three-cycle median
---|---:|---:|---:|---:|---:|---:
July–November | 66,672 | 1.308 | 0.968 | 0.912 | 0.890 | 0.826
Week 2 of those starts | 33,236 | 1.610 | 1.133 | 1.090 | 1.057 | 0.975
Day 14 of those starts | 4,738 | 1.851 | 1.192 | 1.162 | 1.142 | 1.079
May–June | 10,154 | 1.383 | 1.110 | 1.060 | 1.042 | 0.997

The method trims the effect of incoming weather when previous cycles predicted different changes. It compares temperatures relative to a local seasonal curve and subtracts an estimate of the heating already implicit in the starting water. It applies the extra response only where three issued air forecasts and a valid water model exist. The weather added to the prior extended forecast therefore vanishes on the last two days, but the water remembers earlier heat. This is a control forecast from GEFS used several days in a row. These are correlated forecasts.

At **day 14**, we had enough earlier errors for an uncertainty estimate in 3,482 cases. On this subset, the three-cycle method covered 79.61% of observations in its nominal 80% band, averaging 2.640°C across. The comparable error was 1.065°C, versus 1.140°C with the extended method and 1.966°C holding the latest reading. Results differ slightly from the table because of the shorter history and the use of a full predicted day. The range covered only 45.16% across eligible leads in one late-July and early-August 2026 interior block. Weather cannot yet be relied on to warn of these episodes.

For the green indicator's summer temperature window, the three-cycle method reduced missed excursions from 3,393 to 2,952 and false alarms from 3,029 to 3,013. The weekly error in time outside the window fell from 0.666 to 0.611 days. Improvements did not hold in every test. The thresholds are project indicators only. Fish locations, catch and feeding outcomes were not measured.

## Why these forecasts are different

The existing method mixes a seasonal forecast with a forecast of locally retained heat and atmospheric heating. The weather weight starts at one half and falls with age using the station's daily retention. Applying that decay to the entire forecast can reduce the influence of a new weather front along with that of water present on the first day.

Forty-three alternatives separately tested the age of each heat pulse, the air change already represented in the water, surface and longer-lived water stores, common signals across gauges, incoming thermal anomalies, weather drift, forecast disagreement and the motion of a front. The three-cycle method takes the median of the estimated air changes in independently issued cycles for one target date. The residual-correlation method instead projects the last day's unexplained heat change forward using an earlier coefficient. Direct tests appear in the [method table](contrasts.md). Two alternatives helped at different times.

* Using the residual correlation lowered July–November error by 7.19% but increased spring 2023 error in both areas.
* Using past errors of the air forecast cut interior error during the 2026 cooling from 0.954 to 0.814°C. The same rule lost most of the gain during the 2024 warming.

The [air substitution diagnostic](hindcast-air.json) asks how much a later weather estimate would have changed the answer. It still leaves 0.857°C error during the cooling and 1.181°C during the warming. These later weather estimates are unavailable at launch and are excluded from every candidate.

## What has to be true before a change?

We compare the same 12 stations at 08 UTC daily, May 26 to June 16 and July 1 to November 19 of 2023, 2024 and 2026. The older [study](../bay_hybrid_20261228/long-weather.md) supplies the forecasts and observations. Only earlier data through 2022 were used for the fixed fits. The dates evaluated here have been studied repeatedly. None provides independent confirmation. Historical water receipt times are unknown. No competing issued forecast matched these water temperature cases. Holding last is a baseline. The weather product used to drive the forecasts does not make water predictions.

Each temperature model must beat seasonal, five-day and extended forecasts in average absolute error and root mean squared error, over all days and in week two. Neither day-14 RMSE nor the overall 90th percentile absolute error can rise, and no gauge RMSE may worsen by more than 5%. Require all of this in both groups and each year, including the additional 362 summer starts. Each gauge-day needs at least 18 paired hours. The same hot and cold spells can affect many nearby sites and successive starts. No selection by gauge, event or year.

The [control reconstruction](archive.json) retained 76,826 of 82,656 possible gauge-days, including 11,188 with fewer than 24 readings. FPT and BDL always use the existing fallback. The [sensor sensitivity checks](sensor.json) include incomplete hours and possible starting offsets. No reading was excluded because its error looked large.

The laboratory notebook contains the frozen questions and the decision on each experiment. No live inputs, production model, warnings or public results changed.

