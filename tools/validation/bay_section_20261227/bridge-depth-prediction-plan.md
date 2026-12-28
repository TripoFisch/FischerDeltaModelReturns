# Can we predict the salt difference between the two bridge depths?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

Can the previous week predict the changing lower-minus-upper conductivity at the bridge itself?

Use USGS 11455780 simultaneous readings. Compare the M2 and K1 fit in the layered inlet test at its own sensor pair with the previous seven-day contrast mean and holding the last paired difference. Fit the intercept and tides once, bounded by the training range.

Measure prediction error in µS/cm and compare each lead group with the weekly mean. Do not interpret a positive result as validation of water transport.

Use the historical November 19 2026 12 UTC issue ending December 3 08 UTC (332 hours). The read-only nov19-frozen/gauges.sqlite SHA must match the November storm control. Use only raw readings strictly after issue minus seven days and through issue to fit. Keep the following readings for scoring only. Require the last pre-issue point within two hours and at least 90% of prior and later 15-minute ticks, no duplicate timestamps. Only evaluate on observed pairs. Compare RMS, bias and mean absolute error and show days 1–2, 3–5, 6–10, 11–14 (partial last day). Beat both baselines in both full-period absolute and RMS error and avoid more than 5% deterioration in lead-group absolute error against the control to merit wider testing. No independent competing forecast identified here. Only a revised conditional hindcast on one event. These are estimates of inputs or differences, not downstream, habitat or fish forecasts. No operational change.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
