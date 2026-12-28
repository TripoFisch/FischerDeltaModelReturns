# Can a slower change in background salt keep the tidal swings?

Registered December 27, 2026 UTC before this local test. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379`.

Where a recent reading is available, does reducing drift in the predicted background improve salt forecasts without flattening the tide?

Use the archived thirtyfirst comparison from hours 6–119. Keep every hourly anomaly, halve the difference between the model window mean and the captured last reading. No fit, no new gauge offsets. Test against unmodified promoted estimates, DSM2 and holding still.

Per station and start group compare paired RMSE in native units, mean bias, paired counts, floor hits and individual harms. Separate conductivity from salinity.

Frozen inputs are matched.csv.gz verified against inventory.json from scorecard_20261225/thirtyfirst. One test using the selected model field promoted. Partition simulated leads into 6–23, 24–47, 48–71, 72–95 and 96–119. To avoid selection on available observations require complete hourly forecast blocks, one finite captured last value, one receipt before all targets. Shift the entire block by half the gap to that last value, never below zero. No target measurements enter the prediction. These data contain only previously matched hours. This is a retrospective diagnostic on the matched subset, not an operational algorithm or an untouched validation. Report all four substantial start families separately and partial recent data separately if supported. Candidate is worth prospective testing only if more stations improve than deteriorate, no site regresses more than five percent overall and gains span all four substantial groups. Do not change physics or issue forecasts from this trial.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
