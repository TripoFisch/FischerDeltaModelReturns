# Can drag supply the missing part of tidal shear while preserving the fitted tide?

Registered December 29, 2026 UTC before evaluation.

Both types of lagged drag lost accuracy when they replaced the tidal shear. Is there still useful motion at other frequencies?

Start with the seven-frequency layer fit. Calculate the half-hour, two-hour, distance and split-direction stress signals on the fitted mean during training and prediction. Remove their fitted constant and seven tidal frequencies using only earlier data. Fit the remaining shear on the remaining stress, retaining all the original frequencies. Compare time pair, distance alone, split direction alone and all together. Check orthogonality and leave the unobserved future means out of the features.

Retain paired metrics by site and issue, day 14, opposition hits, false alarms, missed turns, 90-minute penalized timing both ways and held last readings where available. Check the mean to 1e-12 m/s, causal input and earlier controls. Require lower root mean square error across both archives, better detection without more false alarms, no worse penalized timing either way, no site regression above 5% and independent confirmation before promotion. Use issue month blocks within USGS. Treat the sparse NOAA dates as descriptive only.

Add the same 27 eligible 2021–22 USGS site-months as the previous seven-frequency forecast study to the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All 31 target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.
