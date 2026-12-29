# Do tidal-slough temperature improvements transfer to exposed Bay piers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-transfer-20261229.html) · Water temperature from tidal creek to coastal inlet · 2026-12-29 · completed

The slough winner transferred well at Alameda but worsened San Francisco and spring forecasts.

## Question

Can any of the existing station-only, weather or physical-temperature choices improve independent pier forecasts without tuning from the pier temperatures?

## Method

Freeze all methods, sensitivity tests and equations before opening either NOAA water archive. Develop only at the two Alviso sites. First rank the predefined controls by overall development RMSE, and separately the physical alternatives by that same measure. Retain all methods and identify both development winners before opening either pier. Compare against those locked winners, every original control and the best pooled pier control identified only after scoring.

Recompute the same issue clocks and horizons using each station’s own 14-day lookback and the exact retrospective weather member at the pier location. At least 80% of lookback, preceding day and target observations are required, including at least one prelaunch measurement in the last hour. Each thermometer has its own history. Compare the NOAA and USGS families independently, also retaining combined summaries. No number of aligned six-minute readings can produce more than four independent issue dates.

Report temperature RMSE, signed bias, mean absolute error, week two, final day, low and high observations, hot and cold degree-hours relative to training deciles and leave-one-launch-out diagnostics. Verify all predictions after removing every target water reading, and compare the sampling schedules, common six-hour air, nearest cell, 45-minute stale input and flag policy.

## Measured

A transferable candidate must improve over the development control winner and observed strongest pooled pier control, at both sites and in both seasons. Keep the 0.1°C individual and late-lead guard, exposure and stress checks. Treat an apparent winner found only after opening the pier data as exploratory.

## Results

Across 10,593 pier temperatures, the preselected exchange method reduced error from 1.106 to 0.990°C. It improved five of eight launches. Alameda fell from 1.275 to 0.753°C. San Francisco rose from 0.900 to 1.185°C.

March error rose from 1.099 to 1.186°C. The March 29 San Francisco issue rose from 0.776 to 2.011°C. Omitting November 15 reversed the pooled advantage.

An equal mixture found after inspecting the pier results reached 0.896°C. Its spring loss remained. Across 3,200 tested traces, masking the future water temperatures changed no prediction.

## Physics

The heat calculation may need a different source temperature near an ocean inlet. That explanation has not been measured.

## Prediction

The preselected transfer failed the per-site, spring and individual issue criteria. These reconstructed experiments do not measure actually issued forecast accuracy.

## Decision

Keep all measured losses visible. Investigate exposure to offshore water before choosing a different replacement model.

## Limitations

The pier test separates locations and instruments. It shares weather and dates. The same two historical reforecasts per season were generated retrospectively. There is no contemporary agency water-temperature model here.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep all measured losses visible. Investigate exposure to offshore water before choosing a different replacement model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreheat-transfer-20261229.json)
