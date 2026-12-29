# Can prior hydrographs identify when floodwater should drain?

A permanently held boundary overstates part of a recession. Can a data-limited water store or a past-only comparison of drainage and persistence improve estimates across dry and wet years?

## Design

Repeat all 895 daily issues, targets, publication-delay assumptions and protections from the outlet issuance experiment. Reconstruct holding steady and the three earlier alternatives before scoring. Require exactly identical signed differences on the original support and the same cutoffs, gaps and analogue fallback count. No revised Dayflow or gauge input to the forecast. No fitting to dates or sites.

Use the lower quartile of the last 28 eligible signed daily DTO estimates as a local background. Treat discharge above that level as one freely draining reservoir. Estimate its daily retention from the one-day nonnegative excess series with least squares through the origin, constrained to [0,1]. A degenerate excess record means retention one. Extrapolate only when the last reading exceeds background, and preserve the measurement otherwise. This is a diagnostic for passive recession, without a rain forecast.

Fit a separate convex weight between the draining and held trajectories for each lead using only earlier DTO forecasts whose realized DTO is already eligible at launch. Minimize accumulated squared residuals over available preceding issues of the same delay, using zero weight until 14 complete past pairs exist. This estimates recurring inflow missing from free drainage. Contrast with a more adaptive convex combination of the original damped trend, median and analogue. Fit a separate one-dimensional fraction from hold toward each method and take their equal-weight mean with the reservoir response. No unrestricted extrapolation. Never let the forecast see trailing targets before the date cutoff.

Record every forecast coefficient, archive signed differences, and demonstrate that arbitrarily replacing withheld future input cannot change the drainage or blends. Test monotonicity and the exact geometric volume law of a passive recession. For disjoint launches retain the same selection as the original. Report separately over matching auxiliary targets.

## Evidence and decision

Record bias, mean absolute error, RMS, absolute-error wins, ties and losses, win and loss margins and sign changes on matched dates by lead and year. Report 14-day-average discharge errors, non-overlapping issue checks and a 28-day block resampling interval for paired squared-error changes. Block sampling is a dependence diagnostic only.

To warrant another experiment require lower Dayflow RMS and mean absolute error across all targets of the two-day lag run, lower Dayflow RMS on disjoint launches, no annual Dayflow RMS increase above two percent, no more than five percent RMS increase on either other reporting delay or on matched four-station windows when at least 28 launches exist. Include the day-fourteen score regardless. Do not promote any forecast without genuine release times and new forecast cases.

## Calendar and protection

Only the already archived public CDEC DTO files and DWR Dayflow accounts from calendar 2021, 2023 and January–September 2024. The four authorized public USGS gauges for the earlier sensitivity remain limited to 1 January through 16 September UTC, 2024. Use only those hashes and only as a retrospective target. No additional requests. No 2022 discharge gauge files, 2025, C97 or other protected campaigns. These familiar dates are development data. All numerical work remains on the local Proxmox research guest. No production change.

## Limits

Only the first approach represents a passive storage calculation, and even that process would require weather and withdrawal inputs for forecast validation. A calibrated mix can inherit old release revisions and season changes. The many overlapping test windows share forcing.
