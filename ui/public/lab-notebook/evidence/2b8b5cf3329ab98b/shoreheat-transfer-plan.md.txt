# Do tidal-slough temperature improvements transfer to exposed Bay piers?

Can any of the existing station-only, weather or physical-temperature choices improve independent pier forecasts without tuning from the pier temperatures?

## Design

Freeze all methods, sensitivity tests and equations before opening either NOAA water archive. Develop only at the two Alviso sites. First rank the predefined controls by overall development RMSE, and separately the physical alternatives by that same measure. Retain all methods and identify both development winners before opening either pier. Compare against those locked winners, every original control and the best pooled pier control identified only after scoring.

Recompute the same issue clocks and horizons using each station’s own 14-day lookback and the exact retrospective weather member at the pier location. At least 80% of lookback, preceding day and target observations are required, including at least one prelaunch measurement in the last hour. Each thermometer has its own history. Compare the NOAA and USGS families independently, also retaining combined summaries. No number of aligned six-minute readings can produce more than four independent issue dates.

Report temperature RMSE, signed bias, mean absolute error, week two, final day, low and high observations, hot and cold degree-hours relative to training deciles and leave-one-launch-out diagnostics. Verify all predictions after removing every target water reading, and compare the sampling schedules, common six-hour air, nearest cell, 45-minute stale input and flag policy.

## Evidence and decision

A transferable candidate must improve over the development control winner and observed strongest pooled pier control, at both sites and in both seasons. Keep the 0.1°C individual and late-lead guard, exposure and stress checks. Treat an apparent winner found only after opening the pier data as exploratory.

## Calendar and protection

Research-only extension using Sturgeon 2.1.3 and one CPU with a 3 GiB limit on the local Proxmox guest. Use 1 November to 13 December 2016 and 1 March to 12 April 2017, no 2025 or protected field dates, no C97, model or release writes. The Alviso and GEFS records were previously examined. Keep the first trial there separate from Alameda and San Francisco, where thermal observations remain unseen until a method file and decision are frozen. This is a reconstruction using a retrospective weather model. It cannot establish an issued forecast win.

## Limits

The pier test separates locations and instruments. It shares weather and dates. The same two historical reforecasts per season were generated retrospectively. There is no contemporary agency water-temperature model here.
