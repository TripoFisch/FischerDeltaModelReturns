# How well do we know the water temperature entering the Delta?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

How close are the six configured temperature inputs to later measurements over the same historical forecast?

Take all six temperature.water entries in the local Bay dsm2.toml. Compare the runner's carried_on 25-hour mean and last measurement with a bounded M2 plus solar cycle on each observed station. Fit an intercept, linear trend and these two cycles over the previous 168 hours, retain only the cycles on top of the existing 25-hour hold. Freeze inputs at issue.

Report coverage, station-level °C errors and signed bias on actual clocks. Summarize MAE and RMS with equal weight per site. Compare lead days 1–2, 3–5, 6–10, 11–14. Never count interpolated readings as later truth.

Use nov19-frozen/gauges.sqlite at 19 November 2026 12 UTC. Verify SHA against storm control. Only consider observations from the previous seven days and the subsequent 332 hours, through December 3 08 UTC. Keep missing data visible. Require unique finite temperatures, at least 75% of clock hours represented on either side of issue, last reading at most two hours old. Before supporting a wider test require lower errors than control and persistence on both mean site MAE and root mean site MSE, no station or lead group MAE more than 5% higher than control, and at least four stations. No other matched forecasts available for these measurements. These benchmark individual boundary assumptions in the configured study. They do not establish that historical forecasts were issued with these parameters or verify interior temperatures. No operational promotion from one revised historical window.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
