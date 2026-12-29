# Does daily heating alter the peak more than the mean?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-extrema-20261229.html) · Feather heat · 2026-12-29 · completed

The fitted heating and cooling extremes could not consistently improve on the recent daily cycle.

## Question

Do surface heating and thermal storage predict daily extremes better when modeled independently of the daily average?

## Method

Separate low and high temperature departures from the same mean. Fit an asymmetric daily cycle on the earlier training years, driven by forecast afternoon temperature, air range and delayed cooling. Compare a short and a long evening-memory component, a direct extreme regression and preservation of the recent profile. Score daily minima, maxima, sustained duration, false alarms and warm degree-hours on complete days. Choose the lowest combined minimum and maximum RMSE in 2023. Retain the 0.3°C sensitivity around each reporting screen. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Require better extrema RMSE at both ends and no loss in measured sustained exposure, false alarms, persistent warm days or day-fourteen error. Treat a lagged response as a hypothesis. No inference of riverbed temperature without a direct bed observation.

## Results

The local cycle gave 1.269°C combined minimum and maximum RMSE in development. The direct, short-memory and longer-memory alternatives gave 1.275, 1.298 and 1.274°C.

In 2024 the harmonic gave 0.948°C against 0.949°C with longer memory. In 2026 longer memory gave 1.049°C against 1.058°C with the harmonic.

## Physics

Separate peak and minimum responses preserve the mean in the reconstruction. Substrate heat was unmeasured.

## Prediction

The small ranking change did not establish a reliable improvement in both extrema or exposure duration.

## Decision

Keep the local cycle and decline an extra temperature-extrema fit.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-extrema-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-extrema-20261229.json)
